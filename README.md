# Mise en place d'une chaîne CI/CD sécurisée (DevSecOps)

**PFA - CIR — Année universitaire 2026-2027**  
Dépôt GitHub cible : [`raniaelghana29-dotcom/devsecops-cicd-pipeline`](https://github.com/raniaelghana29-dotcom/devsecops-cicd-pipeline)

Ce projet implémente une chaîne CI/CD DevSecOps complète (« shift left ») autour de l'application de démonstration **TaskSec** (interface web Nginx + API REST FastAPI + base PostgreSQL), avec contrôles de sécurité automatisés, signature d'images, génération de SBOM, Infrastructure as Code (Terraform, Kubernetes, Helm, Kyverno, Argo CD) et supervision Prometheus / Grafana.

---

## Architecture cible de la chaîne

```mermaid
flowchart LR
  A[Code / Commit] --> B[Pre-commit : secrets, lint]
  B --> C[Build & Tests]
  C --> D[SAST + SCA + Secrets]
  D --> E[Build image + scan + SBOM + signature]
  E --> F[Déploiement staging via IaC]
  F --> G[DAST OWASP ZAP]
  G --> H{Quality gate}
  H -- OK --> I[Production / GHCR signé]
  H -- KO --> J[Blocage + résumé CI]
  I --> K[Supervision Prometheus / Grafana]
```

---

## Structure du dépôt

| Dossier / Fichier | Rôle |
| :--- | :--- |
| `backend/` | API REST **TaskSec** (FastAPI, SQLAlchemy, Pydantic, `/health`, `/metrics`, tests `pytest`) et `Dockerfile` multi-stage non-root |
| `frontend/` | Interface web HTML/CSS/JS sans `innerHTML` (protection XSS) servie par Nginx non-root + en-têtes de sécurité HTTP |
| `docker-compose.yml` | Stack locale / staging durcie (`postgres:16-alpine` + `backend` + `frontend`, réseau interne isolé, `cap_drop: ALL`) |
| `docker-compose.monitoring.yml` | Stack d'observabilité optionnelle (**Prometheus** + **Grafana** avec dashboard provisionné) |
| `.github/workflows/devsecops.yml` | Pipeline CI/CD complet : Gitleaks, Ruff, pytest, Bandit, Semgrep, Trivy, Hadolint, Checkov, Syft SBOM, Cosign OIDC, OWASP ZAP, Quality Gate |
| `.github/workflows/scorecard.yml` | Évaluation continue OpenSSF Scorecard |
| `.github/CODEOWNERS` & `dependabot.yml` | Revue obligatoire et mises à jour automatiques de sécurité |
| `.pre-commit-config.yaml` & `.gitleaks.toml` | Contrôles locaux avant commit |
| `infra/terraform/` | Provisioning Kubernetes déclarable (namespace `restricted`, NetworkPolicies) |
| `infra/k8s/` & `infra/helm/tasksec/` | Manifests Kubernetes et Chart Helm durcis |
| `infra/policies/kyverno-policies.yaml` | Politiques d'admission (images signées Cosign, interdiction du tag `:latest`) |
| `infra/argocd/application.yaml` | Manifest GitOps Argo CD |
| `monitoring/` | Configuration Prometheus et tableau de bord Grafana préconfiguré |
| `docs/` | Livrables académiques complets (cahier des charges, état de l'art, politique de sécurité, rapport avant/après, guide développeur & soutenance) |
| `scripts/verify_local.ps1` | Script de vérification locale (tests, lint, SAST Bandit, validation Docker) |

---

## Démarrage rapide (local)

### 1. Lancer l'application complète avec Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up -d --build
```

- Interface web : `http://localhost:8080`
- Documentation API (Swagger) : `http://localhost:8080/api/docs`
- Healthcheck : `http://localhost:8080/health`

### 2. Lancer la supervision (Prometheus + Grafana)

```powershell
docker compose -f docker-compose.monitoring.yml up -d
```

- Prometheus : `http://localhost:9090`
- Grafana : `http://localhost:3000` (identifiants dans `.env`)

### 3. Lancer les tests & contrôles locaux

```powershell
.\scripts\verify_local.ps1
```

---

## Livrables documentaires

1. [Cahier des charges et état de l'art DevSecOps](docs/01-cahier-des-charges-et-etat-de-lart.md)
2. [Politique de sécurité du pipeline & quality gates](docs/02-politique-securite-pipeline.md)
3. [Rapport de tests — Comparaison Avant / Après DevSecOps](docs/03-rapport-tests-avant-apres.md)
4. [Guide développeur & scénario de soutenance](docs/04-guide-developpeurs-et-soutenance.md)
5. [Checklist de sécurisation de la chaîne CI/CD (Phase 5)](docs/05-securisation-chaine-cicd.md)
6. [Rapport final PFA (prêt à exporter en PDF/Word)](docs/06-rapport-final-pfa.md)
7. [Slides de soutenance (format Marp / PowerPoint)](docs/07-slides-soutenance.md)

---

## Publication sur GitHub & activation des protections

1. Créer le dépôt vide `devsecops-cicd-pipeline` sur votre compte GitHub `raniaelghana29-dotcom`.
2. Pousser le code local vers `main` :
   ```powershell
   git push -u origin main
   ```
3. Activer dans **Settings → Branches → Branch protection rules** sur `main` :
   - Require a pull request before merging (1 approbation minimum + CODEOWNERS)
   - Require status checks to pass (`Quality Gate`)
   - Require signed commits
   - Restrict force pushes & deletions
