# Sécurisation de la chaîne CI/CD elle-même (Phase 5)

Ce document recense les mesures appliquées au pipeline **GitHub Actions** et au dépôt `raniaelghana29-dotcom/devsecops-cicd-pipeline` face aux risques **OWASP Top 10 CI/CD Security Risks**.

| Risque OWASP CI/CD | Mesure appliquée dans ce projet | Preuve / Fichier |
| :--- | :--- | :--- |
| CICD-SEC-1 : Contrôle de flux insuffisant | Protection de branche `main`, revue obligatoire, `CODEOWNERS` | `.github/CODEOWNERS` + paramètres GitHub |
| CICD-SEC-2 : Gestion inadéquate des identités/accès | `permissions: contents: read` global + droits granulaires par job | `.github/workflows/devsecops.yml` |
| CICD-SEC-3 : Dépendances compromises | `dependabot.yml` (pip, docker, github-actions), Trivy SCA, SBOM CycloneDX | `.github/dependabot.yml`, job `sca` |
| CICD-SEC-4 : Pipeline empoisonné (PPE) | `persist-credentials: false`, pas d'exécution de code PR avec droits d'écriture | `.github/workflows/devsecops.yml` |
| CICD-SEC-5 : Isolation insuffisante des runners | Runners éphémères `ubuntu-latest`, nettoyage `docker compose down -v` | `.github/workflows/devsecops.yml` |
| CICD-SEC-6 : Hygiène des secrets insuffisante | Gitleaks pre-commit + CI, `.env` ignoré, OIDC keyless pour Cosign | `.gitleaks.toml`, `.gitignore`, job `build-scan-sign` |
| CICD-SEC-7 : Configuration système non sécurisée | OpenSSF Scorecard automatisé chaque lundi | `.github/workflows/scorecard.yml` |
| CICD-SEC-8 : Gouvernance des intégrations tierces | Actions officielles sélectionnées + suivi Dependabot | `.github/dependabot.yml` |
| CICD-SEC-9 : Intégrité des artefacts non garantie | Signature cryptographique **Cosign / Sigstore** + vérification **Kyverno** | `infra/policies/kyverno-policies.yaml` |
| CICD-SEC-10 : Journalisation et visibilité insuffisantes | Résumé `$GITHUB_STEP_SUMMARY`, artefacts SARIF/JSON, Prometheus/Grafana | `monitoring/`, job `quality-gate` |

## Checklist manuelle à activer sur GitHub

- [ ] Activer **Branch protection rule** sur `main` (PR obligatoire, `Quality Gate` requis, force-push bloqué).
- [ ] Activer **Dependabot alerts** et **Secret scanning** dans *Settings → Code security and analysis*.
- [ ] Configurer les clés GPG/SSH pour **signer vos commits Git** (`git config --global commit.gpgsign true`).
