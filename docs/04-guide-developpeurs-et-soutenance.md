# Guide développeur & scénario de soutenance

---

## 1. Guide rapide pour les développeurs

### Installer les hooks `pre-commit`

```bash
pip install pre-commit
pre-commit install
pre-commit run --all-files
```

À chaque `git commit`, Gitleaks, Ruff, Bandit et les vérifications YAML/JSON s'exécutent localement pour bloquer les erreurs avant même le `git push`.

### Règles d'or du dépôt

- **Ne jamais commiter de secret** (même pour un test) : utiliser `.env` (ignoré par Git) ou les GitHub Secrets.
- **Ne jamais pousser directement sur `main`** : créer une branche `feature/...` et ouvrir une Pull Request.
- **Utiliser des requêtes paramétrées** (SQLAlchemy ORM) et éviter `innerHTML` côté frontend (`textContent` uniquement).
- **Utiliser des versions exactes** et des utilisateurs non-root dans les Dockerfiles.

---

## 2. Scénario de démonstration en direct (Soutenance)

Durée : 5 à 7 minutes. Objectif : prouver la chaîne `commit vulnérable -> pipeline bloqué -> correction -> déploiement réussi`.

1. **Montrer l'application fonctionnelle** (`docker compose up -d` → `http://localhost:8080`) : créer une tâche de sécurité, filtrer, résoudre, montrer `/health` et `/metrics`.
2. **Montrer la branche de démonstration** (`demo/vuln-sast`) :
   - Sur une branche dédiée (et **jamais** avec un vrai secret !), introduire temporairement une faille SAST évidente dans une fonction de test (par ex. `subprocess.run(..., shell=True)`).
   - Ouvrir une Pull Request vers `main`.
3. **Montrer le blocage automatique** :
   - Dans **GitHub Actions**, le job `SAST (Bandit & Semgrep)` échoue.
   - Le job `Quality Gate` passe en rouge et bloque la fusion de la PR.
4. **Corriger et valider** :
   - Retirer le code vulnérable et pousser la correction.
   - Tous les jobs repassent au vert, l'artefact `sbom-cyclonedx` est généré et le rapport s'affiche dans le résumé de la run.
5. **Montrer la supervision & l'IaC** :
   - Présenter le tableau de bord **Grafana** (`monitoring/grafana/dashboards/tasksec-overview.json`), les manifests **Kubernetes / Helm**, les règles **Kyverno** et le fichier **Argo CD**.
