"""TaskSec API - Application de démonstration DevSecOps.

API REST de gestion de tâches de sécurité conçue selon les bonnes pratiques
OWASP (validation Pydantic, requêtes paramétrées SQLAlchemy, en-têtes de
sécurité HTTP, journalisation structurée et métriques Prometheus).
"""

from __future__ import annotations

import os
import time
from collections.abc import Generator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import DateTime, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def _load_database_url() -> str:
    """Charge DATABASE_URL depuis un fichier secret monté (Kubernetes), sinon depuis l'env."""
    secret_file = os.getenv("DATABASE_URL_FILE")
    if secret_file:
        secret_path = Path(secret_file)
        if secret_path.is_file():
            value = secret_path.read_text(encoding="utf-8").strip()
            if value:
                return value
    return os.getenv("DATABASE_URL", "sqlite:///./tasksec.db")


DATABASE_URL = _load_database_url()
APP_ENV = os.getenv("APP_ENV", "development")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:8080,http://127.0.0.1:8080"
    ).split(",")
    if origin.strip()
]

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ---------------------------------------------------------------------------
# Modèle de données
# ---------------------------------------------------------------------------


class Base(DeclarativeBase):
    """Classe de base SQLAlchemy."""


class SeverityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class StatusEnum(str, Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"


class SecurityTask(Base):
    """Tâche de remédiation ou de suivi DevSecOps."""

    __tablename__ = "security_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )


# ---------------------------------------------------------------------------
# Schémas Pydantic
# ---------------------------------------------------------------------------


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    description: str = Field(default="", max_length=1000)
    severity: SeverityEnum = SeverityEnum.medium


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    severity: SeverityEnum | None = None
    status: StatusEnum | None = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    severity: SeverityEnum
    status: StatusEnum
    created_at: datetime


class StatsOut(BaseModel):
    total: int
    by_severity: dict[str, int]
    by_status: dict[str, int]


# ---------------------------------------------------------------------------
# Métriques Prometheus
# ---------------------------------------------------------------------------

REQUEST_COUNT = Counter(
    "tasksec_http_requests_total",
    "Nombre total de requêtes HTTP",
    ["method", "endpoint", "status_code"],
)
REQUEST_LATENCY = Histogram(
    "tasksec_http_request_duration_seconds",
    "Durée de traitement des requêtes HTTP",
    ["method", "endpoint"],
)
TASKS_GAUGE = Gauge(
    "tasksec_tasks_total",
    "Nombre réel de tâches de sécurité par sévérité et statut",
    ["severity", "status"],
)


# ---------------------------------------------------------------------------
# Dépendances & cycle de vie
# ---------------------------------------------------------------------------


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Crée les tables si elles n'existent pas encore."""
    Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="TaskSec API",
    description="API de démonstration pour la chaîne CI/CD sécurisée (DevSecOps)",
    version=APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.middleware("http")
async def security_and_metrics_middleware(request: Request, call_next) -> Response:
    start = time.perf_counter()
    response: Response = await call_next(request)
    duration = time.perf_counter() - start

    # En-têtes de sécurité HTTP (vérifiés lors du DAST OWASP ZAP)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Cache-Control"] = "no-store"

    # Enregistrement des métriques Prometheus
    endpoint = request.url.path
    if endpoint != "/metrics":
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=str(response.status_code),
        ).inc()
        REQUEST_LATENCY.labels(method=request.method, endpoint=endpoint).observe(duration)

    return response


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/health", tags=["Système"])
def health_check() -> dict[str, str]:
    """Vérification de disponibilité (liveness/readiness)."""
    return {
        "status": "ok",
        "service": "tasksec-api",
        "version": APP_VERSION,
        "environment": APP_ENV,
    }


@app.get("/metrics", tags=["Système"])
def metrics(db: Session = Depends(get_db)) -> Response:
    """Expose les métriques au format Prometheus."""
    counts: dict[tuple[str, str], int] = {
        (sev.value, st.value): 0 for sev in SeverityEnum for st in StatusEnum
    }
    for task in db.scalars(select(SecurityTask)).all():
        key = (task.severity, task.status)
        counts[key] = counts.get(key, 0) + 1
    for (sev, st), value in counts.items():
        TASKS_GAUGE.labels(severity=sev, status=st).set(value)
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/api/tasks", response_model=list[TaskOut], tags=["Tâches"])
def list_tasks(
    severity: SeverityEnum | None = None,
    task_status: StatusEnum | None = None,
    db: Session = Depends(get_db),
) -> list[SecurityTask]:
    stmt = select(SecurityTask).order_by(SecurityTask.id.desc())
    if severity is not None:
        stmt = stmt.where(SecurityTask.severity == severity.value)
    if task_status is not None:
        stmt = stmt.where(SecurityTask.status == task_status.value)
    return list(db.scalars(stmt).all())


@app.post(
    "/api/tasks",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Tâches"],
)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> SecurityTask:
    task = SecurityTask(
        title=payload.title.strip(),
        description=payload.description.strip(),
        severity=payload.severity.value,
        status=StatusEnum.open.value,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/api/tasks/{task_id}", response_model=TaskOut, tags=["Tâches"])
def get_task(task_id: int, db: Session = Depends(get_db)) -> SecurityTask:
    task = db.get(SecurityTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tâche introuvable")
    return task


@app.patch("/api/tasks/{task_id}", response_model=TaskOut, tags=["Tâches"])
def update_task(
    task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)
) -> SecurityTask:
    task = db.get(SecurityTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tâche introuvable")

    if payload.title is not None:
        task.title = payload.title.strip()
    if payload.description is not None:
        task.description = payload.description.strip()
    if payload.severity is not None:
        task.severity = payload.severity.value
    if payload.status is not None:
        task.status = payload.status.value

    db.commit()
    db.refresh(task)
    return task


@app.delete(
    "/api/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["Tâches"],
)
def delete_task(task_id: int, db: Session = Depends(get_db)) -> Response:
    task = db.get(SecurityTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tâche introuvable")
    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/stats", response_model=StatsOut, tags=["Métriques"])
def get_stats(db: Session = Depends(get_db)) -> StatsOut:
    tasks = list(db.scalars(select(SecurityTask)).all())
    by_severity = {sev.value: 0 for sev in SeverityEnum}
    by_status = {st.value: 0 for st in StatusEnum}
    for task in tasks:
        by_severity[task.severity] = by_severity.get(task.severity, 0) + 1
        by_status[task.status] = by_status.get(task.status, 0) + 1
    return StatsOut(total=len(tasks), by_severity=by_severity, by_status=by_status)
