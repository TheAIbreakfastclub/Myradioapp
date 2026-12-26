# Consignes pour assistants IA

Lire d'abord [README.md](README.md) et [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

- Application en français, un seul fichier : `index.html`.
- `main` est publiée automatiquement. Demander l'accord avant d'y envoyer.
- Lancer `python tests/test_myradioapp.py` avant tout envoi.
- Ne pas inventer d'adresse de flux : la vérifier dans l'annuaire Radio Browser.
- Ne pas renommer les clés `ondes.*` du stockage local.
- Ne pas ajouter de traqueur, de clé d'API ni de dépendance sans demande.
- Modifier `state` uniquement par `setState`.
- Toute panne de lecture passe par `failed`, avec le contrôle de `attempt`.
- Mettre à jour `CHANGELOG.md`, et la documentation si le comportement change.
