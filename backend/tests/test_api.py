"""Tests unitaires et d'intégration pour TaskSec API."""

from __future__ import annotations

import os

os.environ["DATABASE_URL"] = "sqlite:///./test_tasksec.db"
os.environ["APP_ENV"] = "test"

import pytest
from fastapi.testclient import TestClient

from app.main import Base, app, engine


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_check(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["service"] == "tasksec-api"
    # Vérification des en-têtes de sécurité HTTP
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["X-Frame-Options"] == "DENY"
    assert "strict-origin-when-cross-origin" in res.headers["Referrer-Policy"]


def test_metrics_endpoint(client: TestClient):
    client.get("/health")
    client.post(
        "/api/tasks",
        json={"title": "Audit dépendance test", "description": "", "severity": "high"},
    )
    res = client.get("/metrics")
    assert res.status_code == 200
    assert "tasksec_http_requests_total" in res.text
    assert "tasksec_http_request_duration_seconds_bucket" in res.text
    assert 'tasksec_tasks_total{severity="high",status="open"} 1.0' in res.text


def test_crud_task_lifecycle(client: TestClient):
    # Création
    create_res = client.post(
        "/api/tasks",
        json={
            "title": "Corriger CVE critique dans dépendance",
            "description": "Mettre à jour la bibliothèque signalée par Trivy.",
            "severity": "critical",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    task_id = created["id"]
    assert created["status"] == "open"
    assert created["severity"] == "critical"

    # Lecture liste + filtre
    list_res = client.get("/api/tasks", params={"severity": "critical"})
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    # Mise à jour
    patch_res = client.patch(f"/api/tasks/{task_id}", json={"status": "resolved"})
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "resolved"

    # Stats
    stats_res = client.get("/api/stats")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total"] == 1
    assert stats["by_severity"]["critical"] == 1
    assert stats["by_status"]["resolved"] == 1

    # Suppression
    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 204
    assert client.get(f"/api/tasks/{task_id}").status_code == 404


def test_validation_rejects_short_title(client: TestClient):
    res = client.post("/api/tasks", json={"title": "ab", "severity": "low"})
    assert res.status_code == 422


def test_not_found_returns_404(client: TestClient):
    assert client.get("/api/tasks/9999").status_code == 404
    assert client.patch("/api/tasks/9999", json={"status": "open"}).status_code == 404
    assert client.delete("/api/tasks/9999").status_code == 404


def test_load_database_url_from_secret_file(tmp_path, monkeypatch):
    from app.main import _load_database_url

    secret = tmp_path / "database-url"
    secret.write_text("sqlite:///./from_secret.db\n", encoding="utf-8")
    monkeypatch.setenv("DATABASE_URL_FILE", str(secret))
    assert _load_database_url() == "sqlite:///./from_secret.db"
