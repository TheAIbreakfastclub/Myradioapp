# Contribuer

## Règles

1. **Aucun secret.** Le dépôt est public et l'application n'a besoin d'aucune clé.
2. **Rien à compiler.** HTML, CSS et JavaScript natifs. Une dépendance se justifie dans la demande.
3. **Texte externe jamais inséré comme HTML.** Les noms venant de l'annuaire passent par `textContent`.
4. **Compatibilité.** Viser aussi les anciennes tablettes Android : éviter les fonctions CSS trop récentes.
5. **Honnêteté.** Ne déclarer « testé » que ce que les tests couvrent.

## Ajouter ou corriger une station

Dans `index.html`, objet `MAIN` :

```js
['Nom affiché', 'Description courte', 'https://adresse-du-flux', 'https://adresse-de-secours'],
```

- La quatrième valeur est facultative.
- L'adresse doit être en `https` et unique.
- Écouter le flux avant de proposer la modification.
- Mettre à jour les nombres du README et du test.

## Avant d'envoyer

```bash
python tests/test_myradioapp.py
```

Tout envoi sur `main` est publié. Pour un changement important, passer par une branche.

## Messages de commit

Conventional Commits, en français : `feat: …`, `fix: …`, `docs: …`, `test: …`, `chore: …`.
