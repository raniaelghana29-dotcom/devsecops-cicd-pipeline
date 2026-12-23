# Guide complet du projet — Chaîne CI/CD sécurisée (DevSecOps)

**Projet :** PFA - CIR — Année universitaire 2026-2027  
**Dépôt GitHub :** https://github.com/raniaelghana29-dotcom/devsecops-cicd-pipeline  
**Dossier local :** `C:\Users\ADMIN\.gemini\antigravity\scratch\devsecops-cicd-pipeline`

---

## Partie 1 : Tout ce qui a été réalisé

### 1. Application de démonstration **TaskSec**
- **Backend (API REST FastAPI)** — `backend/`
  - `backend/app/main.py` : API CRUD de gestion de tâches de sécurité (`/api/tasks`, `/api/stats`), endpoints système (`/health`, `/metrics` pour Prometheus), validation Pydantic, requêtes SQLAlchemy paramétrées, CORS restreint et en-têtes de sécurité HTTP (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cache-Control`).
  - `backend/tests/test_api.py` : 5 tests unitaires et d'intégration couvrant le healthcheck, les métriques, le cycle CRUD complet, la validation et les erreurs 404.
  - `backend/requirements.txt` et `backend/requirements-dev.txt` : dépendances versionnées (`fastapi`, `uvicorn`, `sqlalchemy`, `pydantic`, `psycopg2-binary`, `prometheus-client`, `pytest`, `httpx`, `ruff`, `bandit`, `pytest-cov`).
  - `backend/pyproject.toml` : configuration Ruff (lint) et pytest.
- **Frontend (Interface web)** — `frontend/`
  - `frontend/index.html`, `frontend/style.css`, `frontend/app.js` : interface TaskSec sombre et responsive, sans `innerHTML` (protection XSS via `textContent`).
  - `frontend/nginx.conf` : reverse proxy Nginx vers le backend avec `server_tokens off` et en-têtes de sécurité HTTP + Content-Security-Policy (CSP).

### 2. Conteneurisation durcie & Docker Compose
- `backend/Dockerfile` : build multi-stage sur `python:3.12-slim`, utilisateur non-root (`10001`), `HEALTHCHECK` intégré.
- `frontend/Dockerfile` : image `nginxinc/nginx-unprivileged:1.27-alpine`, utilisateur non-root (`101`), `HEALTHCHECK` intégré.
- `backend/.dockerignore` & `frontend/.dockerignore` : exclusion des fichiers inutiles/sensibles.
- `docker-compose.yml` : stack complète (`postgres:16-alpine` + `backend` + `frontend`), réseau interne isolé (`backend_net`), `read_only: true`, `cap_drop: ALL`, `no-new-privileges:true`.
- `docker-compose.monitoring.yml` : stack d'observabilité **Prometheus** + **Grafana**.

### 3. Pipeline CI/CD DevSecOps (GitHub Actions)
- `.github/workflows/devsecops.yml` : pipeline complet en 8 jobs :
  1. **Secrets Scan (Gitleaks)** — détection de secrets dans le dépôt.
  2. **Lint & Unit Tests** — Ruff + `pytest` avec seuil de couverture ≥ 80 %.
  3. **SAST (Bandit & Semgrep)** — analyse statique du code (règles OWASP Top 10).
  4. **SCA & Licenses (Trivy)** — analyse des dépendances et des licences (bloquant sur `CRITICAL`/`HIGH` avec correctif).
  5. **IaC & Dockerfile Scan** — Hadolint (Dockerfiles) + Checkov (Terraform, Kubernetes, Helm).
  6. **Build, Scan, SBOM & Sign** — build des images, scan Trivy, génération du **SBOM CycloneDX** (Syft), push GHCR et signature **Cosign (Sigstore)** via OIDC sur `main`.
  7. **Staging Deploy & DAST** — déploiement éphémère Docker Compose + scan dynamique **OWASP ZAP Baseline**.
  8. **Quality Gate** — job bloquant qui synthétise les résultats dans le résumé GitHub Actions.
- `.github/workflows/scorecard.yml` : analyse hebdomadaire **OpenSSF Scorecard**.
- `.github/CODEOWNERS` : revue obligatoire sur `main` par `@raniaelghana29-dotcom`.
- `.github/dependabot.yml` : mises à jour automatiques hebdomadaires (pip, docker, github-actions).
- `.pre-commit-config.yaml`, `.gitleaks.toml`, `.trivyignore`, `.env.example`, `.gitignore`.

### 4. Infrastructure as Code (IaC), Politiques & GitOps
- **Terraform** (`infra/terraform/`) : namespace Kubernetes en mode `restricted`, `ConfigMap`, et `NetworkPolicies` (default-deny + flux frontend → backend).
- **Kubernetes** (`infra/k8s/manifests.yaml`) : Deployments/Services durcis (`runAsNonRoot`, `readOnlyRootFilesystem`, `seccompProfile: RuntimeDefault`, probes, limites CPU/RAM).
- **Helm** (`infra/helm/tasksec/`) : chart Helm paramétrable.
- **Kyverno** (`infra/policies/kyverno-policies.yaml`) : politiques d'admission exigeant des images signées Cosign et interdisant le tag `:latest`.
- **Argo CD** (`infra/argocd/application.yaml`) : déploiement GitOps automatisé.

### 5. Supervision (Prometheus & Grafana)
- `monitoring/prometheus/prometheus.yml` : collecte automatique de `/metrics` sur le backend.
- `monitoring/grafana/provisioning/` : configuration automatique de la source Prometheus et du dossier dashboards.
- `monitoring/grafana/dashboards/tasksec-overview.json` : tableau de bord Grafana préconfiguré (requêtes HTTP totales, erreurs 4xx/5xx, débit par endpoint).

### 6. Documentation académique (livrables PFA)
- `README.md` : présentation générale et schéma d'architecture.
- `docs/01-cahier-des-charges-et-etat-de-lart.md` : contexte, problématique, état de l'art, référentiels (OWASP SAMM, NIST SSDF, SLSA), menaces supply chain, roadmap.
- `docs/02-politique-securite-pipeline.md` : seuils bloquants, SLA de remédiation, gestion des faux positifs.
- `docs/03-rapport-tests-avant-apres.md` : comparaison Avant / Après DevSecOps et résultats des tests.
- `docs/04-guide-developpeurs-et-soutenance.md` : bonnes pratiques développeurs et scénario de démo en direct.
- `docs/05-securisation-chaine-cicd.md` : couverture OWASP Top 10 CI/CD Security Risks + checklist GitHub.
- `scripts/verify_local.ps1` : script PowerShell pour lancer lint, tests et SAST en local.

### 7. Vérifications déjà validées
- **Ruff** (`ruff check app tests`) : **0 erreur** (`All checks passed!`).
- **pytest + couverture** : **5/5 tests réussis**, **96,64 %** de couverture (seuil : 80 %).
- **Bandit (SAST)** : **0 vulnérabilité** détectée.
- **Docker Compose** : `docker-compose.yml` et `docker-compose.monitoring.yml` **valides**.
- **Corrections appliquées** :
  - Imports Python modernisés (`collections.abc.Generator`, `datetime.UTC`).
  - Route `DELETE /api/tasks/{task_id}` corrigée pour retourner `Response(status_code=204)` (compatibilité FastAPI).
  - Script `verify_local.ps1` renforcé pour stopper immédiatement en cas d'échec.
- **GitHub Actions** : premier push validé ; Gitleaks, SAST, SCA et IaC/Dockerfile passés au vert ; Quality Gate bloque correctement lorsqu'un check échoue (ex : PR #12 de Dependabot).

---

## Partie 2 : Comment lancer le projet (étape par étape)

### Option A — Lancer l'application complète + Dashboard Grafana (avec Docker)

1. **Ouvrir Docker Desktop** et attendre qu'il soit prêt (icône baleine verte en bas).
2. **Ouvrir PowerShell** et copier-coller ces commandes une par une :

```powershell
# 1. Aller dans le dossier du projet
cd C:\Users\ADMIN\.gemini\antigravity\scratch\devsecops-cicd-pipeline

# 2. Créer le fichier .env (variables locales, jamais envoyé sur GitHub)
Copy-Item .env.example .env -ErrorAction SilentlyContinue

# 3. Démarrer la base PostgreSQL + l'API Backend + le Frontend Web
docker compose up -d --build

# 4. Démarrer la supervision Prometheus + Grafana
docker compose -f docker-compose.monitoring.yml up -d
```

3. **Ouvrir dans votre navigateur :**
   - **Application web TaskSec** : http://localhost:8080
   - **Documentation interactive de l'API (Swagger)** : http://localhost:8080/api/docs
   - **Test rapide API (Healthcheck)** : http://localhost:8080/health
   - **Dashboard Grafana** : http://localhost:3000  
     *(Identifiant : `admin` — Mot de passe : voir la ligne `GRAFANA_ADMIN_PASSWORD` dans votre fichier `.env`)*
   - **Prometheus** : http://localhost:9090

4. **Pour arrêter le projet proprement :**

```powershell
docker compose -f docker-compose.monitoring.yml down
docker compose down
```

---

### Option B — Lancer uniquement les tests & vérifications sécurité en local

```powershell
cd C:\Users\ADMIN\.gemini\antigravity\scratch\devsecops-cicd-pipeline
powershell -ExecutionPolicy Bypass -File .\scripts\verify_local.ps1
```

Ce script exécute automatiquement :
1. L'environnement virtuel Python et l'installation des dépendances.
2. **Ruff** (qualité du code).
3. **pytest** (tests unitaires + couverture ≥ 80 %).
4. **Bandit** (analyse de sécurité SAST).

---

### Option C — Voir le pipeline et le résumé sur GitHub

1. Ouvrez votre dépôt : https://github.com/raniaelghana29-dotcom/devsecops-cicd-pipeline
2. Cliquez sur l'onglet **Actions** → choisissez une exécution **DevSecOps CI/CD Pipeline**.
3. Cliquez sur **Summary** pour voir le tableau du **Quality Gate** et télécharger les artefacts (ex : `sbom-cyclonedx`, `coverage-report`, `bandit-sast-report`).
4. Cliquez sur l'onglet **Security** pour voir les alertes Dependabot et la sécurité du dépôt.
5. Cliquez sur **Settings → Branches** pour activer la protection de la branche `main` (recommandé pour la soutenance).

---

### Que faire de la Pull Request Dependabot (#12) ?
- Dependabot a automatiquement proposé de mettre à jour `ruff` de `0.8.4` vers `0.17.8`.
- Le check `Lint & Unit Tests` a bloqué la fusion (ce qui prouve que votre **Quality Gate fonctionne**).
- Pour l'instant, vous pouvez simplement **fermer la PR #12** (ou ouvrir le détail du job `Lint & Unit Tests` pour voir quelle nouvelle règle de Ruff demande une correction).
