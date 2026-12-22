# Politique de sécurité du pipeline & Quality Gates

Ce document définit les seuils bloquants, les délais de correction (SLA) et le processus de gestion des exceptions et faux positifs pour la chaîne CI/CD **TaskSec**.

---

## 1. Mode progressif : Audit → Bloquant

Conformément aux bonnes pratiques DevSecOps :
- **Mode audit (alerte)** lors de l'introduction d'un nouvel outil (exemple : `Checkov` en `soft_fail: true` tant que les règles organisationnelles sont en cours de calibrage).
- **Mode bloquant** pour tous les contrôles matures sur les sévérités critiques et hautes.

---

## 2. Matrice des Quality Gates

| Étape CI | Outil(s) | Seuil / Règle | Comportement |
| :--- | :--- | :--- | :--- |
| Pre-commit / Secrets | Gitleaks | Tout secret détecté | **Bloquant** |
| Lint | Ruff | Erreurs de style/bugs (`E`, `F`, `I`, `B`, `UP`) | **Bloquant** |
| Tests unitaires | pytest + coverage | >= 80 % de couverture, 0 test en échec | **Bloquant** |
| SAST Python | Bandit | Sévérité `MEDIUM` ou `HIGH` (`-ll`) | **Bloquant** |
| SAST Multi-langages | Semgrep | Règles `p/owasp-top-ten`, `p/python`, `p/javascript`, `p/dockerfile` | **Bloquant** |
| SCA & Licences | Trivy (`fs`) | `CRITICAL`, `HIGH` avec correctif disponible (`ignore-unfixed: true`) | **Bloquant** |
| Dockerfile | Hadolint | Seuil `warning` | **Bloquant** |
| IaC | Checkov | Terraform / Kubernetes / Helm | **Audit** (rapport CLI, passage bloquant prévu après stabilisation) |
| Scan Image | Trivy (`image`) | `CRITICAL`, `HIGH` avec correctif disponible | **Bloquant** |
| SBOM | Syft | Génération CycloneDX JSON obligatoire | **Bloquant** (artefact produit) |
| Signature artefact | Cosign (Sigstore) | Signature keyless OIDC sur `main` | **Bloquant** (sur `main`) |
| DAST Staging | OWASP ZAP Baseline | Scan actif passif/baseline sur `http://127.0.0.1:8080` | **Bloquant** (`-I` pour ne bloquer que sur alertes critiques/échec) |

---

## 3. SLA de correction des vulnérabilités

| Sévérité (CVSS) | Délai de remédiation cible | Action requise |
| :--- | :--- | :--- |
| **CRITICAL** (9.0 – 10.0) | 48 heures | Blocage de livraison, correctif immédiat ou rollback |
| **HIGH** (7.0 – 8.9) | 7 jours | Blocage de livraison sur `main`, patch prioritaire |
| **MEDIUM** (4.0 – 6.9) | 30 jours | Ticket dans le backlog TaskSec |
| **LOW** (0.1 – 3.9) | 90 jours / prochain cycle | Suivi régulier |

---

## 4. Gestion des exceptions et des faux positifs

Aucune règle ne doit être désactivée globalement. Toute exception doit être **ciblée, justifiée, validée et expirante** :

1. **Vérifier** s'il s'agit d'un vrai faux positif ou d'un risque acceptable (non exposée, atténuée par un autre contrôle).
2. **Documenter** l'exception dans le fichier dédié :
   - Trivy : `.trivyignore` avec `CVE-XXXX-YYYY exp:AAAA-MM-JJ  # justification + propriétaire`
   - Bandit : commentaire inline `# nosec BXXX - justification`
   - Gitleaks : règle `allowlist` précise dans `.gitleaks.toml` (jamais pour un vrai secret)
3. **Soumettre en Pull Request** pour revue obligatoire (`CODEOWNERS`).
4. **Réévaluer** à la date d'expiration (maximum 90 jours).
