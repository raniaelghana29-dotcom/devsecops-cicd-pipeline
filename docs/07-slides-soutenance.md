---
marp: true
title: "Mise en place d'une chaîne CI/CD sécurisée (DevSecOps)"
paginate: true
---

# Slide 1 — Page de garde

## Mise en place d’une chaîne CI/CD sécurisée (DevSecOps)

- **PFA - CIR — Année universitaire 2026-2027**
- **Présentée par :** Rania El Ghana
- **Dépôt GitHub :** `raniaelghana29-dotcom/devsecops-cicd-pipeline`

> **Notes orateur :** Présenter le sujet en 20 secondes : passer d’une CI classique à une chaîne DevSecOps automatisée et auto-protégée.

---

# Slide 2 — Contexte et problématique

- Les équipes livrent plusieurs fois par jour via CI/CD.
- La sécurité en fin de cycle coûte cher et laisse passer des vulnérabilités.
- La chaîne CI/CD est elle-même une cible (SolarWinds, Codecov, Log4Shell).

**Problématique :**  
*Comment détecter automatiquement les vulnérabilités, bloquer les livraisons non conformes et protéger la chaîne elle-même, sans ralentir les développeurs ?*

---

# Slide 3 — Objectifs du projet

1. Appliquer la culture **DevSecOps** et le principe du **Shift Left**.
2. Construire et conteneuriser une application de démonstration (**TaskSec**).
3. Intégrer **tous les contrôles** : secrets, SAST, SCA, conteneurs, IaC, DAST.
4. Définir des **Quality Gates** bloquants et une politique d’exceptions.
5. Sécuriser la chaîne elle-même : moindre privilège, **SBOM**, **signature**.
6. Centraliser les résultats et mesurer l’efficacité.

---

# Slide 4 — État de l’art & référentiels

- **DevOps vs DevSecOps** : sécurité continue et partagée à chaque étape.
- **Référentiels clés** :
  - OWASP SAMM & OWASP DevSecOps Guideline
  - NIST SSDF (SP 800-218)
  - SLSA (intégrité de la supply chain)
  - OWASP Top 10 CI/CD Security Risks
- **Tests** : Secrets, SAST, SCA, Container, IaC, DAST.

---

# Slide 5 — Architecture cible de la chaîne

```
Code / Commit
  └─> Pre-commit (Gitleaks, Ruff, Bandit)
        └─> Build & Tests (pytest ≥ 80 %)
              └─> SAST + SCA + Secrets (Bandit, Semgrep, Trivy)
                    └─> IaC & Dockerfile (Hadolint, Checkov)
                          └─> Image + Scan + SBOM (Syft) + Signature (Cosign OIDC)
                                └─> Staging + DAST (OWASP ZAP)
                                      └─> Quality Gate
                                            ├─ OK -> GHCR signé + Supervision
                                            └─ KO -> Blocage + Notification
```

---

# Slide 6 — Application de démonstration : TaskSec

- **Backend** : FastAPI + SQLAlchemy (requêtes paramétrées) + Pydantic.
  - Endpoints `/api/tasks`, `/api/stats`, `/health`, `/metrics` (Prometheus).
  - En-têtes de sécurité HTTP (`nosniff`, `DENY`, `Referrer-Policy`, etc.).
- **Frontend** : HTML/CSS/JS sans `innerHTML` (anti-XSS) + Nginx non-root + CSP.
- **Base de données** : PostgreSQL 16 Alpine (réseau interne isolé).
- **Tests** : 5/5 réussis, **96,64 %** de couverture.

---

# Slide 7 — Sécurité des conteneurs & Infrastructure as Code

- **Dockerfiles durcis** : multi-stage, utilisateur non-root (`10001` / `101`), `HEALTHCHECK`.
- **Docker Compose** : `read_only`, `cap_drop: ALL`, `no-new-privileges`.
- **IaC** :
  - Terraform (namespace `restricted`, `NetworkPolicies` *default-deny*).
  - Kubernetes & Helm (seccomp `RuntimeDefault`, probes, limites CPU/RAM).
- **GitOps & Admission** : Argo CD + **Kyverno** (images signées Cosign, `:latest` interdit).

---

# Slide 8 — Pipeline CI/CD GitHub Actions (8 jobs)

1. `Secrets Scan` (Gitleaks)
2. `Lint & Unit Tests` (Ruff, pytest + coverage)
3. `SAST` (Bandit + Semgrep OWASP Top 10)
4. `SCA & Licenses` (Trivy FS)
5. `IaC & Dockerfile Scan` (Hadolint + Checkov)
6. `Build, Scan, SBOM & Sign` (Docker, Trivy image, Syft CycloneDX, Cosign OIDC)
7. `Staging Deploy & DAST` (Docker Compose + OWASP ZAP Baseline)
8. `Quality Gate` (blocage + résumé + notification Slack/Telegram)

---

# Slide 9 — Sécurisation de la chaîne elle-même (Phase 5)

- `permissions: contents: read` global (moindre privilège).
- Runners éphémères + `persist-credentials: false`.
- Actions épinglées à des **tags figés** (`@v0.36.0`, `@v12` — plus de `@master`).
- Authentification **OIDC keyless** pour Cosign (pas de clé statique).
- `CODEOWNERS` + `Dependabot` (PR automatiques hebdomadaires).
- Audit continu **OpenSSF Scorecard**.

---

# Slide 10 — Politique de sécurité & gestion des exceptions

- Approche progressive : **Audit → Bloquant**.
- Seuils bloquants : `CRITICAL` et `HIGH` (avec correctif disponible), couverture ≥ 80 %, 0 secret.
- SLA de correction : 48 h (`CRITICAL`), 7 j (`HIGH`), 30 j (`MEDIUM`), 90 j (`LOW`).
- Faux positifs / exceptions : ciblées, justifiées, validées par PR et **expirantes** (`.trivyignore`, `.gitleaks.toml`).

---

# Slide 11 — Résultats & preuve réelle sur GitHub Actions

- **En local** : Ruff `0 erreur`, pytest **5/5 (96,64 %)**, Bandit **0 vulnérabilité**.
- **Sur GitHub Actions (PR #12 Dependabot)** :
  - ✅ Gitleaks, SAST, SCA, IaC/Dockerfile validés.
  - ❌ `Lint & Unit Tests` en échec → **Quality Gate a bloqué la fusion** automatiquement.
- **Supervision** : stack Prometheus + Grafana préconfigurée.

---

# Slide 12 — Démonstration en direct (5 minutes)

1. Montrer l’interface **TaskSec** (`http://127.0.0.1:8080`) et créer une tâche.
2. Montrer le workflow `.github/workflows/devsecops.yml` et le résumé **Quality Gate** sur GitHub.
3. Montrer la **PR #12 Dependabot** bloquée par le Quality Gate.
4. Montrer les manifests **Kyverno / Argo CD / Terraform** et le dashboard **Grafana**.

---

# Slide 13 — Difficultés rencontrées & solutions

- Règles Ruff (`UP035`/`UP017`) et réponse HTTP `204` sous FastAPI → corrigés.
- Sécurisation du workflow (remplacement de `@master` par tags figés).
- Gestion des mises à jour automatiques Dependabot validée par la CI.
- Démonstration assurée même hors Docker grâce au mode local FastAPI + SQLite.

---

# Slide 14 — Conclusion & perspectives

- **Bilan** : chaîne DevSecOps complète, automatisée, documentée et opérationnelle.
- **Perspectives** :
  - Cluster Kubernetes réel (k3s) avec Kyverno et Argo CD actifs.
  - Intégration de **DefectDojo / SonarQube** et **HashiCorp Vault**.
  - Épinglage par digest SHA complet et tests DAST authentifiés.

**Merci pour votre attention — Place aux questions !**
