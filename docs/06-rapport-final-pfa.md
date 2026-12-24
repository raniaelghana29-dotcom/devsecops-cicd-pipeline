# Rapport Final — Projet de Fin d’Année (PFA)

## Mise en place d’une chaîne CI/CD sécurisée (DevSecOps)

**Filière :** CIR  
**Année universitaire :** 2026-2027  
**Auteure :** Rania El Ghana  
**Dépôt GitHub :** https://github.com/raniaelghana29-dotcom/devsecops-cicd-pipeline

---

## Remerciements

Je tiens à remercier mon encadrant(e) ainsi que l’ensemble de l’équipe pédagogique de la filière CIR pour leur accompagnement, leurs conseils méthodologiques et leur disponibilité tout au long de la réalisation de ce projet de fin d’année.

---

## Résumé

Les équipes de développement livrent aujourd’hui plusieurs fois par jour grâce aux chaînes d’intégration et de déploiement continus (CI/CD). Lorsque la sécurité est reléguée en fin de cycle, les vulnérabilités sont détectées tardivement, coûtent cher à corriger et risquent d’atteindre la production.

Ce projet conçoit et implémente une chaîne CI/CD **DevSecOps** complète selon le principe du *shift left*, appliquée à une application web de démonstration baptisée **TaskSec** (frontend Nginx, API REST FastAPI, base PostgreSQL). Le pipeline **GitHub Actions** automatise huit étapes : détection de secrets (Gitleaks), qualité et tests unitaires (Ruff, pytest), analyse statique SAST (Bandit, Semgrep), analyse de composition logicielle SCA et licences (Trivy), sécurité des Dockerfiles et de l’Infrastructure as Code (Hadolint, Checkov), build et signature d’images avec génération de **SBOM CycloneDX** (Syft, Cosign/Sigstore via OIDC), déploiement staging et tests dynamiques DAST (OWASP ZAP), et enfin un **Quality Gate** bloquant avec notification automatisée.

L’infrastructure est décrite en code (**Terraform**, **Kubernetes**, **Helm**, **Kyverno**, **Argo CD**) et supervisée via **Prometheus** et **Grafana**.

**Mots-clés :** DevSecOps, CI/CD, Shift Left, GitHub Actions, SAST, DAST, SCA, SBOM, CycloneDX, Sigstore, Cosign, Trivy, OWASP ZAP, IaC, Kyverno, GitOps.

---

## Table des matières

1. [Introduction, contexte et problématique](#1-introduction-contexte-et-problématique)
2. [État de l’art DevSecOps](#2-état-de-lart-devsecops)
3. [Conception et architecture cible](#3-conception-et-architecture-cible)
4. [Réalisation technique (Phases 1 à 6)](#4-réalisation-technique)
5. [Politique de sécurité et Quality Gates](#5-politique-de-sécurité-et-quality-gates)
6. [Résultats, évaluation et comparaison Avant / Après](#6-résultats-évaluation-et-comparaison-avant--après)
7. [Difficultés rencontrées et solutions apportées](#7-difficultés-rencontrées-et-solutions-apportées)
8. [Conclusion et perspectives](#8-conclusion-et-perspectives)
9. [Bibliographie et webographie](#9-bibliographie-et-webographie)

---

## 1. Introduction, contexte et problématique

### 1.1 Contexte général

L’adoption généralisée de DevOps a permis d’accélérer fortement la fréquence de livraison logicielle grâce à l’automatisation du build, des tests et du déploiement. Cependant, cette vélocité introduit de nouveaux risques de sécurité : code non vérifié poussé en production, clés API exposées dans les dépôts Git, dépendances tierces vulnérables ou compromises, images de conteneurs non vérifiées et configurations cloud/Kubernetes trop permissives.

En parallèle, la chaîne CI/CD elle-même est devenue une cible privilégiée des attaquants : un pipeline compromis permet d’exfiltrer des secrets ou d’injecter du code malveillant directement dans les artefacts livrés aux utilisateurs.

### 1.2 Problématique

> *Comment concevoir et mettre en œuvre une chaîne CI/CD qui détecte automatiquement les vulnérabilités, bloque les livraisons non conformes et se protège elle-même, sans ralentir les équipes de développement ?*

### 1.3 Objectifs du projet

- Assimiler la culture DevOps / DevSecOps et les référentiels de référence.
- Développer et conteneuriser une application de démonstration réaliste (**TaskSec**).
- Intégrer les contrôles de sécurité à chaque étape : secrets, SAST, SCA, conteneurs, IaC, DAST.
- Définir des **Quality Gates** bloquants et une politique de gestion des vulnérabilités et faux positifs.
- Sécuriser la chaîne CI/CD elle-même (runners, secrets, moindre privilège, signature, SBOM).
- Centraliser les résultats et mesurer l’efficacité via des métriques DevSecOps.

---

## 2. État de l’art DevSecOps

### 2.1 DevOps vs DevSecOps et principe du *Shift Left*

Alors que DevOps rapproche développement (Dev) et exploitation (Ops), **DevSecOps** intègre la sécurité (Sec) comme responsabilité partagée à chaque étape du cycle de vie logiciel (SDLC). Le principe du *shift left* consiste à déplacer les contrôles de sécurité vers la gauche du cycle — c’est-à-dire dès le poste du développeur (hooks `pre-commit`) et la Pull Request — afin de réduire le coût et le délai de remédiation.

| Dimension | Approche traditionnelle | Approche DevSecOps |
| :--- | :--- | :--- |
| Moment du contrôle | En fin de cycle / avant mise en prod | À chaque commit et à chaque étape CI/CD |
| Nature des tests | Audits manuels ponctuels | Scans automatisés et continus |
| Coût de correction | Élevé (contexte perdu, urgence) | Faible (retour immédiat dans la PR) |
| Gouvernance | Politique documentaire statique | *Policy as Code* et Quality Gates bloquants |

### 2.2 Référentiels et cadres de maturité

- **OWASP SAMM** (*Software Assurance Maturity Model*) : cadre mesurable couvrant la gouvernance, la conception, l’implémentation, la vérification et les opérations.
- **OWASP DevSecOps Guideline** : bonnes pratiques concrètes pour intégrer les outils de sécurité dans les pipelines CI/CD.
- **NIST SSDF (SP 800-218)** : *Secure Software Development Framework*, structuré en quatre groupes de pratiques pour réduire les vulnérabilités logicielles.
- **SLSA** (*Supply-chain Levels for Software Artifacts*) : cadre d’intégrité garantissant la provenance des artefacts produits (builds isolés, SBOM, signatures cryptographiques).
- **OWASP Top 10 CI/CD Security Risks** : recensement des menaces visant spécifiquement les pipelines (contrôle de flux, privilèges excessifs, empoisonnement de pipeline, hygiène des secrets, etc.).

### 2.3 Typologie des contrôles de sécurité

- **Détection de secrets** : recherche de motifs (regex) et d’entropie dans le code et l’historique Git (*Gitleaks*).
- **SAST** (*Static Application Security Testing*) : analyse du code source sans exécution (*Bandit*, *Semgrep*).
- **SCA** (*Software Composition Analysis*) : analyse des dépendances tierces par rapport aux bases de vulnérabilités (NVD, CVE, score CVSS, EPSS) et vérification des licences (*Trivy*, *Dependabot*).
- **Scan de conteneurs & SBOM** : analyse des images OS/applicatives, linting des Dockerfiles (*Hadolint*) et génération de l’inventaire logiciel CycloneDX (*Syft*).
- **Scan d’IaC** : détection de mauvaises configurations Terraform, Kubernetes et Helm (*Checkov*).
- **DAST** (*Dynamic Application Security Testing*) : test de l’application en cours d’exécution (en-têtes HTTP, injections, XSS) (*OWASP ZAP*).

### 2.4 Attaques majeures sur la chaîne d’approvisionnement

- **SolarWinds (2020)** : compromission du processus de build pour signer et distribuer une porte dérobée.
- **Codecov (2021)** : altération d’un script CI permettant d’exfiltrer les secrets des pipelines.
- **event-stream (2018)** : compromission d’une dépendance open-source populaire.
- **Log4Shell (CVE-2021-44228)** : vulnérabilité critique dans une bibliothèque Java largement répandue ; a mis en évidence la nécessité vitale de disposer d’un **SBOM** à jour.

---

## 3. Conception et architecture cible

### 3.1 Flux de la chaîne CI/CD sécurisée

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
  H -- KO --> J[Blocage + notification]
  I --> K[Supervision Prometheus / Grafana]
```

### 3.2 Choix technologiques justifiés

| Composant | Technologie retenue | Justification |
| :--- | :--- | :--- |
| Dépôt & CI/CD | GitHub + GitHub Actions | Intégration native, runners éphémères, OIDC intégré, gratuit pour dépôts publics/académiques |
| Application démo | FastAPI + Nginx + PostgreSQL | Stack légère, moderne, testable et représentative d’une architecture 3-tiers |
| Secrets (shift left) | Gitleaks + `pre-commit` + GitHub Secrets | Détection rapide locale et en CI, aucune clé statique pour la signature |
| SAST | Bandit + Semgrep | Couverture Python spécialisée et règles multi-langages OWASP Top 10 |
| SCA / Licences / Conteneurs | Trivy + Dependabot | Outil tout-en-un rapide, mises à jour automatisées via Pull Requests |
| SBOM & Signature | Syft (CycloneDX) + Cosign (Sigstore) | Standard industriel, signature *keyless* OIDC sans gestion de clé privée |
| IaC & GitOps | Terraform + Kubernetes + Helm + Kyverno + Argo CD | Reproductibilité, politique d’admission stricte et déploiement déclaratif |
| DAST | OWASP ZAP Baseline | Scan automatisé d’une stack staging éphémère à chaque pipeline |
| Supervision | Prometheus + Grafana | Collecte standardisée des métriques et visualisation en temps réel |

---

## 4. Réalisation technique

### 4.1 Phase 1 — Application **TaskSec** et conteneurisation

L’application **TaskSec** permet de créer, filtrer, résoudre et supprimer des tâches de remédiation sécurité :
- **Backend** (`backend/app/main.py`) : API FastAPI avec validation Pydantic, ORM SQLAlchemy (requêtes paramétrées contre les injections SQL), endpoints `/health` et `/metrics`, en-têtes de sécurité HTTP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, `Cache-Control: no-store`).
- **Frontend** (`frontend/`) : interface web responsive utilisant exclusivement `textContent` (aucun `innerHTML`, prévention XSS), servie par **Nginx unprivileged** avec une politique `Content-Security-Policy` stricte et `server_tokens off`.
- **Dockerfiles durcis** :
  - Backend : build *multi-stage* sur `python:3.12-slim`, utilisateur non-root (`10001`), `HEALTHCHECK`.
  - Frontend : image `nginxinc/nginx-unprivileged:1.27-alpine`, utilisateur non-root (`101`), `HEALTHCHECK`.
- **Docker Compose** (`docker-compose.yml`) : isolation réseau (`backend_net` interne), `no-new-privileges:true`, `cap_drop: ALL`, `read_only: true` sur le backend.

### 4.2 Phase 2 — Sécurité du code source

- Hooks locaux `.pre-commit-config.yaml` : Gitleaks, Ruff, Bandit, validation YAML/JSON.
- Job CI `secrets-scan` : Gitleaks avec configuration `.gitleaks.toml`.
- Job CI `lint-and-test` : Ruff + `pytest --cov=app --cov-fail-under=80`.
- Job CI `sast` : Bandit (`-ll`, niveaux Medium/High) + Semgrep (`p/owasp-top-ten`, `p/python`, `p/javascript`, `p/dockerfile`).
- Job CI `sca` : Trivy en mode `fs` (`vuln,license`), bloquant sur `CRITICAL` et `HIGH` avec correctif disponible.

### 4.3 Phase 3 — Sécurité des conteneurs, SBOM, signature et IaC

- Job CI `iac-scan` : Hadolint sur les deux Dockerfiles (`failure-threshold: warning`) et Checkov (`bridgecrewio/checkov-action@v12`) sur `infra/`.
- Job CI `build-scan-sign` : construction des images Docker, scan Trivy sur chaque image (`aquasecurity/trivy-action@v0.36.0`), génération de deux **SBOM CycloneDX JSON** avec Syft, push vers **GHCR** et signature *keyless* **Cosign (OIDC)** sur la branche `main`.
- **Infrastructure as Code** :
  - `infra/terraform/` : namespace Kubernetes `restricted` (Pod Security Standards) + `NetworkPolicies` *default-deny*.
  - `infra/k8s/manifests.yaml` et `infra/helm/tasksec/` : déploiements durcis (`runAsNonRoot`, `readOnlyRootFilesystem`, `seccompProfile: RuntimeDefault`, limites CPU/RAM).

### 4.4 Phase 4 — Déploiement staging, DAST et GitOps

- Job CI `dast-staging` : démarre la stack complète via `docker compose up -d --build`, attend le healthcheck `/health`, exécute **OWASP ZAP Baseline** sur `http://127.0.0.1:8080`, puis nettoie l’environnement (`docker compose down -v`).
- **Politiques d’admission Kyverno** (`infra/policies/kyverno-policies.yaml`) : bloque tout pod dont l’image n’est pas signée par Cosign depuis le workflow officiel ou utilise le tag `:latest`.
- **GitOps Argo CD** (`infra/argocd/application.yaml`) : synchronisation déclarative automatique avec `prune` et `selfHeal`.

### 4.5 Phase 5 — Sécurisation de la chaîne CI/CD elle-même

Mesures appliquées contre l’**OWASP Top 10 CI/CD Security Risks** :
- **Moindre privilège** : `permissions: contents: read` au niveau global du workflow, permissions minimales accordées uniquement aux jobs qui en ont besoin (`security-events: write`, `packages: write`, `id-token: write`).
- **Isolation** : runners GitHub éphémères, `persist-credentials: false` sur tous les `actions/checkout`.
- **Verrouillage des versions** : actions tierces épinglées à des tags de release (`v0.36.0`, `v12`, `v4`, `v5`, `v6`) au lieu de `@master`.
- **Gouvernance** : `.github/CODEOWNERS`, `.github/dependabot.yml` (mises à jour hebdomadaires pip, docker, github-actions).
- **Évaluation continue** : workflow hebdomadaire `.github/workflows/scorecard.yml` (OpenSSF Scorecard).

### 4.6 Phase 6 — Centralisation, Quality Gate et supervision

- Job CI `quality-gate` : agrège l’état des 7 jobs précédents, génère un tableau récapitulatif dans `$GITHUB_STEP_SUMMARY`, bloque la livraison en cas d’anomalie et déclenche une **notification automatique** (Slack, Telegram ou annotation d’alerte GitHub Actions si aucun webhook n’est configuré).
- Stack **Prometheus + Grafana** (`docker-compose.monitoring.yml`) : scraping automatique de `/metrics` et tableau de bord provisionné (`monitoring/grafana/dashboards/tasksec-overview.json`).

---

## 5. Politique de sécurité et Quality Gates

La politique complète est formalisée dans `docs/02-politique-securite-pipeline.md`. Elle distingue :
- Le **mode progressif** : mode *audit* (non bloquant) lors de l’introduction d’un nouvel outil (ex : Checkov en `soft_fail: true`), puis passage en mode **bloquant** sur les sévérités critiques et hautes.
- Les **SLA de correction** : 48 h (`CRITICAL`), 7 jours (`HIGH`), 30 jours (`MEDIUM`), 90 jours (`LOW`).
- Le **processus d’exception** : toute exception dans `.trivyignore`, `.gitleaks.toml` ou `# nosec` doit être ciblée, justifiée, validée par Pull Request (`CODEOWNERS`) et dotée d’une date d’expiration (≤ 90 jours).

---

## 6. Résultats, évaluation et comparaison Avant / Après

### 6.1 Résultats des vérifications locales (version durcie)

| Outil | Commande | Résultat obtenu |
| :--- | :--- | :--- |
| **Ruff** (Lint) | `ruff check app tests` | ✅ `All checks passed!` (0 erreur) |
| **pytest + cov** | `pytest --cov=app --cov-fail-under=80` | ✅ **5/5 tests passés**, **96,64 %** de couverture (en 3,58 s) |
| **Bandit** (SAST) | `bandit -r app -ll` | ✅ **0 vulnérabilité** détectée (223 lignes analysées) |
| **Docker Compose** | `docker compose config --quiet` | ✅ `docker-compose.yml` et `docker-compose.monitoring.yml` valides |

### 6.2 Validation réelle sur GitHub Actions (audit du commit `9b14eb1`)

Lors de l’exécution réelle du workflow **DevSecOps CI/CD Pipeline** (run `51411968647` sur `main`) et **OpenSSF Scorecard** (run `51411968595` sur `main`) :
- ✅ **Secrets Scan (Gitleaks)** : `success`
- ✅ **SAST (Bandit & Semgrep)** : `success`
- ✅ **SCA & Licenses (Trivy)** : `success`
- ✅ **IaC & Dockerfile Scan** : `success` *(avant passage de Checkov en `soft_fail: false`)*
- ❌ **Lint & Unit Tests** : `failure` à l’étape `Run pytest with coverage` (invocation `pytest` sans `python -m` / `pythonpath = ["."]`) — **corrigé**
- ⊘ **Build, Scan, SBOM & Sign** et **Staging Deploy & DAST** : `skipped` (prérequis en échec)
- ❌ **Quality Gate** : `failure` (livraison bloquée comme prévu)
- ❌ **OpenSSF Scorecard** : `failure` à l’étape `Pull gcr.io/openssf/scorecard-action:v2.4.0` — **mis à jour vers `v2.6.0` (SHA vérifié)**

> Les durées complètes du pipeline vert, le rapport DAST OWASP ZAP, la signature Cosign vérifiée sur GHCR et les artefacts SBOM restent à constater après le push des présentes corrections sur `main`.

### 6.3 Comparaison Avant / Après DevSecOps

| Critère | Avant DevSecOps | Après DevSecOps |
| :--- | :--- | :--- |
| Détection de secrets | Aucune | Automatique (pre-commit + Gitleaks) |
| SAST / SCA / Licences | Absents | Bandit + Semgrep + Trivy + Dependabot |
| Images conteneurs | Exécution root, non scannées | Non-root, multi-stage, scannées Trivy |
| Traçabilité logicielle | Aucune | SBOM CycloneDX JSON (Syft) |
| Intégrité des artefacts | Aucune signature | Cosign/Sigstore (OIDC) + Kyverno |
| Tests dynamiques | Manuels / absents | OWASP ZAP Baseline automatique |
| Blocage automatique | Aucun | Quality Gate + notifications |

---

## 7. Difficultés rencontrées et solutions apportées

1. **Règles Ruff et compatibilité FastAPI (`204 No Content`)** : les premières vérifications ont signalé deux imports obsolètes (`UP035`/`UP017`) et une contrainte FastAPI interdisant un corps de réponse sur un code `204`. Corrigé dans `backend/app/main.py` avec `collections.abc.Generator`, `datetime.UTC` et `response_class=Response`.
2. **Qualité de la chaîne elle-même** : remplacement des références `@master` par des tags figés (`@v0.36.0` et `@v12`) afin de réduire le risque de dérive non contrôlée.
3. **Gestion des PR Dependabot** : la PR #12 (`ruff 0.17.8`) illustre la nécessité d’exécuter automatiquement la CI avant toute fusion de mise à jour de dépendance.
4. **Environnement local Docker Desktop** : lorsque Docker Desktop n’est pas disponible, un lanceur Python local (FastAPI + SQLite) permet de démontrer et vérifier immédiatement l’interface TaskSec sur `http://127.0.0.1:8080`.

---

## 8. Conclusion et perspectives

Ce projet répond à la problématique initiale en démontrant qu’une chaîne CI/CD sécurisée peut détecter automatiquement les vulnérabilités, bloquer les livraisons non conformes et se protéger elle-même sans freiner le travail des développeurs grâce au parallélisme des jobs et aux retours rapides dès la Pull Request.

### Perspectives d’évolution
- Déployer la stack sur un cluster Kubernetes réel (**k3s** ou **minikube**) avec **Kyverno** et **Argo CD** actifs.
- Ajouter **DefectDojo** ou **SonarQube** pour l’agrégation centralisée des rapports SARIF/JSON et le suivi du MTTR.
- Intégrer **HashiCorp Vault** pour la rotation dynamique des secrets applicatifs.
- Épingler les GitHub Actions par **digest SHA complet** (en complément des tags de version).
- Étendre les tests automatisés avec des tests DAST authentifiés et **Nuclei**.

---

## 9. Bibliographie et webographie

1. OWASP Foundation — *OWASP DevSecOps Guideline* & *OWASP Top 10 CI/CD Security Risks*.
2. OWASP Foundation — *OWASP SAMM (Software Assurance Maturity Model)*.
3. NIST — *SP 800-218: Secure Software Development Framework (SSDF)*.
4. OpenSSF — *SLSA Framework (Supply-chain Levels for Software Artifacts)* (`https://slsa.dev`).
5. Documentation officielle : GitHub Actions, Trivy, Syft, Sigstore/Cosign, Semgrep, Bandit, OWASP ZAP, Checkov, Hadolint, Kyverno, Argo CD, Prometheus et Grafana.
6. CIS Benchmarks — *CIS Docker Benchmark* & *CIS Kubernetes Benchmark*.
