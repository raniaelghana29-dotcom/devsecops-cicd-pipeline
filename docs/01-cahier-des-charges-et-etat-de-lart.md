# Cahier des charges et état de l'art DevSecOps

**Projet :** Mise en place d'une chaîne CI/CD sécurisée (DevSecOps)  
**Cadre :** PFA - CIR — Année universitaire 2026-2027

---

## 1. Contexte et problématique

Les équipes logicielles livrent en continu via des pipelines CI/CD. Intégrer la sécurité uniquement en fin de cycle (tests manuels avant mise en production) génère un coût de correction élevé et augmente le risque de mise en ligne de vulnérabilités critiques.

La démarche **DevSecOps** intègre la sécurité dès la conception et à chaque étape du pipeline (*shift left*), tout en protégeant la chaîne CI/CD elle-même (secrets, dépendances, runners, artefacts).

**Problématique :**  
*Comment concevoir et mettre en œuvre une chaîne CI/CD qui détecte automatiquement les vulnérabilités, bloque les livraisons non conformes et se protège elle-même, sans ralentir les équipes de développement ?*

---

## 2. Périmètre et objectifs

- Concevoir une application de démonstration (**TaskSec** : frontend Nginx + API FastAPI + PostgreSQL).
- Conteneuriser l'application selon les bonnes pratiques (multi-stage, images minimales, utilisateur non-root, système de fichiers en lecture seule).
- Construire un pipeline **CI/CD as code** (GitHub Actions) intégrant :
  - Détection de secrets (**Gitleaks**, hooks `pre-commit`)
  - Qualité et tests (**Ruff**, **pytest** avec seuil de couverture >= 80 %)
  - SAST (**Bandit**, **Semgrep**)
  - SCA & licences (**Trivy**)
  - Analyse Dockerfile & IaC (**Hadolint**, **Checkov**)
  - SBOM CycloneDX (**Syft**) et signature d'images (**Cosign / Sigstore** via OIDC)
  - Déploiement staging & DAST (**OWASP ZAP Baseline**)
  - Quality gate bloquant et synthèse automatisée
- Déployer l'infrastructure par code (**Terraform**, **Kubernetes**, **Helm**, **Kyverno**, **Argo CD**).
- Centraliser la supervision et les métriques (**Prometheus** / **Grafana**).

---

## 3. État de l'art

### 3.1 DevOps vs DevSecOps et principe du *Shift Left*

| Critère | DevOps classique | DevSecOps |
| :--- | :--- | :--- |
| Place de la sécurité | En fin de cycle (audit ponctuel) | À chaque étape du SDLC (continue et automatisée) |
| Responsabilité | Équipe sécurité isolée | Responsabilité partagée (Dev + Sec + Ops) |
| Détection | Tardive (pré-prod / prod) | Précoce (pre-commit, PR, build) |
| Coût de remédiation | Élevé | Faible |

Le **Shift Left** consiste à déplacer les contrôles de sécurité le plus tôt possible dans le cycle de développement afin de corriger les défauts avant qu'ils n'atteignent la production.

### 3.2 Référentiels et modèles de maturité

- **OWASP SAMM** : modèle de maturité de la sécurité logicielle structuré en 5 fonctions (Gouvernance, Conception, Implémentation, Vérification, Opérations).
- **OWASP DevSecOps Guideline** : guide pratique pour l'intégration des outils de sécurité dans les pipelines CI/CD.
- **NIST SSDF (SP 800-218)** : *Secure Software Development Framework*, 4 groupes de pratiques (Prepare the Organization, Protect the Software, Produce Well-Secured Software, Respond to Vulnerabilities).
- **SLSA** (*Supply-chain Levels for Software Artifacts*) : niveaux d'intégrité garantissant la provenance et l'authenticité des artefacts via des builds reproductibles, des SBOM et des signatures cryptographiques (ex : Cosign / Sigstore).

### 3.3 Typologie des tests de sécurité

| Type | Acronyme | Ce qu'il analyse | Outils retenus dans ce projet |
| :--- | :--- | :--- | :--- |
| Analyse statique du code | **SAST** | Code source (injections, mauvaises pratiques) | Bandit, Semgrep |
| Analyse dynamique | **DAST** | Application en cours d'exécution (HTTP, headers, XSS) | OWASP ZAP Baseline |
| Analyse interactive | **IAST** | Comportement exécuté via instrumentation (runtime) | Non déployé (hors périmètre gratuit léger) |
| Composition logicielle | **SCA** | Dépendances tierces, CVE (CVSS / NVD / EPSS), licences | Trivy |
| Détection de secrets | **Secrets** | Clés API, jetons, mots de passe dans le dépôt | Gitleaks, pre-commit |
| Scan de conteneurs | **Container** | Images Docker (OS, paquets, configuration) | Trivy, Hadolint |
| Scan d'infrastructure | **IaC** | Terraform, Kubernetes, Helm | Checkov |

### 3.4 Menaces sur la chaîne d'approvisionnement logicielle

- **SolarWinds (2020)** : compromission du système de build pour injecter une porte dérobée dans des mises à jour signées légitimement.
- **Codecov (2021)** : modification du script uploader CI afin d'exfiltrer les variables d'environnement et secrets des pipelines.
- **event-stream (2018)** : prise de contrôle d'une dépendance npm populaire pour introduire du code malveillant ciblant des portefeuilles.
- **Log4Shell (CVE-2021-44228)** : vulnérabilité critique dans une bibliothèque Java omniprésente ; illustre l'importance d'un **SBOM** à jour pour identifier rapidement les actifs exposés.

---

## 4. Planning et jalons (Roadmap Phases 0 à 6)

| Phase | Contenu | Livrable principal |
| :--- | :--- | :--- |
| Phase 0 | Cadrage, état de l'art, choix d'architecture | Présent document |
| Phase 1 | App TaskSec + Dockerfiles + CI de base | `backend/`, `frontend/`, `docker-compose.yml` |
| Phase 2 | Secrets, SAST, SCA, pre-commit | `.gitleaks.toml`, `.pre-commit-config.yaml`, jobs CI |
| Phase 3 | Scan image, SBOM, signature, scan IaC | Trivy, Syft, Cosign, Hadolint, Checkov, `infra/` |
| Phase 4 | Staging + DAST + politiques K8s / GitOps | OWASP ZAP, `kyverno-policies.yaml`, `argocd/` |
| Phase 5 | Durcissement du pipeline et du dépôt | `CODEOWNERS`, `dependabot.yml`, `scorecard.yml` |
| Phase 6 | Métriques, dashboard, rapport final & soutenance | Grafana, rapport Avant/Après, guide démo |
