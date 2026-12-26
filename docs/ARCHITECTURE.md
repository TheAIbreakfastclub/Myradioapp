# Architecture

## Vue d'ensemble

```text
Navigateur
 ├── index.html ──── recherche ───► Radio Browser (annuaire)
 │        └───────── écoute ──────► serveur de la radio
 ├── localStorage    favoris, dernière station, pays
 └── sw.js           copie de l'interface pour l'ouverture hors ligne
```

Aucun flux audio ne passe par un serveur d'Ondes : il n'y en a pas.

## Les blocs d'`index.html`

| Bloc | Rôle |
| :--- | :--- |
| `MAIN` | Stations intégrées : `[nom, description, adresse, adresse de secours]` |
| `store` | Lecture et écriture locales, sans erreur si le stockage est refusé |
| `api` | Appels à l'annuaire, avec passage au serveur suivant en cas de panne |
| `search` | Liste intégrée, recherche par nom ou parcours par genre |
| `play`, `failed`, `release` | Démarrage, reprise et coupure du flux |
| `setState` | Seul point qui change l'état : `stopped`, `loading`, `playing`, `error` |

## Lecture et reprise

1. `play` ouvre l'adresse principale.
2. Sans son après 15 secondes, ou en cas d'erreur, `failed` relance.
3. Trois nouvelles tentatives au plus, espacées de 1,5, 3 et 4,5 secondes.
4. S'il existe une adresse de secours, les tentatives 1 et 3 l'utilisent.
5. Ensuite, l'état devient « Flux indisponible ».

Chaque essai porte un numéro, `attempt`. Une réponse tardive d'un ancien essai est ignorée. Sans cela, une même panne serait comptée deux fois.

Arrêter vide la source audio. Reprendre repart donc du direct et ne consomme rien entre-temps.

## Recherche

- Les stations intégrées qui correspondent s'affichent d'abord, sans tenir compte des accents.
- Avec plusieurs mots, le mot le plus long est aussi cherché seul, puis filtré. « bbc 4 » trouve ainsi « BBC Radio 4 ».
- Chercher passe au monde entier. Effacer ramène au pays précédent.
- Seuls les flux `https` sont proposés : les navigateurs bloquent les autres sur une page sécurisée.

## Mises à jour

`sw.js` interroge d'abord le réseau, puis sa copie locale. Il ignore les autres domaines : flux et annuaire ne sont jamais mis en cache. Changer `CACHE` si la liste `FILES` change.

## Stockage local

| Clé | Contenu |
| :--- | :--- |
| `ondes.favs` | Favoris |
| `ondes.last` | Dernière station écoutée |
| `ondes.country` | Pays choisi |

Conserver ces noms : les changer effacerait les favoris des utilisateurs.
