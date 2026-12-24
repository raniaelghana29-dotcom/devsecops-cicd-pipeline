# Rapport de tests — Comparaison Avant / Après DevSecOps

Ce rapport compare une chaîne CI/CD classique (build + tests sans contrôles de sécurité) avec la chaîne **DevSecOps** mise en place pour **TaskSec**.

---

## 1. Tableau comparatif synthétique

| Indicateur | Avant DevSecOps (CI classique) | Après DevSecOps (pipeline complet) |
| :--- | :--- | :--- |
| Détection de secrets avant fusion | Aucune (risque d'exposition dans l'historique Git) | Automatique (`pre-commit` + Gitleaks en CI) |
| Analyse statique (SAST) | Absente | Automatique (Bandit + Semgrep OWASP Top 10) |
| Analyse des dépendances (SCA) | Absente | Automatique (Trivy FS + Dependabot hebdomadaire) |
| Sécurité des conteneurs | Dockerfile root / image non scannée | Multi-stage, utilisateur non-root (`10001` / `101`), `read_only`, scan Trivy |
| Traçabilité (SBOM) | Aucune | SBOM **CycloneDX JSON** généré à chaque build (Syft) |
| Intégrité des images | Aucune signature | Signature keyless **Cosign / Sigstore** via OIDC |
| Tests dynamiques (DAST) | Manuels / absents | **OWASP ZAP Baseline** automatique sur staging éphémère |
| Politiques d'admission K8s | Aucune | **Kyverno** (images signées obligatoires, `:latest` interdit) |
| Temps de détection d'une vulnérabilité | Jours / semaines (après déploiement) | Quelques minutes (dès la Pull Request) |
| Durée mesurée du pipeline CI/CD | À mesurer sur run complet | À mesurer après exécution verte complète |
| MTTR (temps moyen de correction) | À mesurer | À mesurer sur l'historique des PR / issues |

---

## 2. Résultats de la vérification locale (Baseline propre)

Exécution de `scripts/verify_local.ps1` sur la version durcie de TaskSec :

- **Lint (`ruff check app tests`)** : `All checks passed!` (0 erreur après correction des 2 règles `UP035`/`UP017` détectées au premier passage).
- **Tests unitaires & couverture (`pytest --cov=app`)** : **5/5 tests réussis (`PASSED`)** en 3,58 s — **96,64 % de couverture** (seuil Quality Gate : 80 %).
- **SAST (`bandit -r app -ll`)** : **0 vulnérabilité** détectée (Undefined: 0, Low: 0, Medium: 0, High: 0 sur 223 lignes analysées).
- **Scans GitHub Actions** : automatiquement produits dans l'onglet **Actions** après le push vers `raniaelghana29-dotcom/devsecops-cicd-pipeline`.

> **Conseil pour la soutenance :** Capturez l'écran de l'onglet **Actions** montrant :
> 1. Un run **en échec** (Quality Gate bloqué sur une Pull Request contenant une vulnérabilité volontaire de démonstration, ex : fonction `eval()` ou Dockerfile en `root`).
> 2. Le run **en succès** après correction.
> 3. Le tableau **Rapport du Quality Gate DevSecOps** dans le résumé GitHub Actions et les artefacts `sbom-cyclonedx`.
