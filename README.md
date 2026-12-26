# Myradioapp

Web-app installable pour écouter la radio en direct et des podcasts, sur téléphone et tablette. Sans compte, sans clé d'API, sans publicité ajoutée.

**[Ouvrir l'application](https://theaibreakfastclub.github.io/Myradioapp/)** · [Page d'accueil](https://theaibreakfastclub.github.io/Myradioapp/accueil.html)

[![Tests](https://github.com/TheAIbreakfastclub/Myradioapp/actions/workflows/ci.yml/badge.svg)](https://github.com/TheAIbreakfastclub/Myradioapp/actions/workflows/ci.yml)

| Radios | Podcasts (données d'exemple) |
| :---: | :---: |
| <img src="docs/images/accueil.png" width="280" alt="Écran d'accueil : cadran des favoris et principales radios françaises"> | <img src="docs/images/podcasts.png" width="280" alt="Classement des podcasts de sciences, avec données d’exemple"> |

## Sommaire

- [Fonctionnalités et état](#fonctionnalités-et-état)
- [Installer sur un appareil](#installer-sur-un-appareil)
- [Architecture](#architecture)
- [Composants et licences](#composants-et-licences)
- [Données personnelles](#données-personnelles)
- [Développement local](#développement-local)
- [Déploiement](#déploiement)
- [Limites connues](#limites-connues)
- [Documentation](#documentation)

## Fonctionnalités et état

« Testé » signifie couvert par `tests/test_myradioapp.py`, avec un annuaire et un son simulés.

| Fonction | Description | État |
| :--- | :--- | :--- |
| Principales radios | 72 stations : France 19, Royaume-Uni 17, Australie 15, États-Unis 12, Canada 9 | Testé |
| Recherche | Par nom, dans le monde entier, filtrable par pays | Testé |
| Parcours par genre | 13 genres et 20 pays, via l'annuaire | Fonctionnel |
| Favoris | Cadran à faire défiler, conservé sur l'appareil | Testé |
| Adresse de secours | Neuf stations ont un second flux en cas de panne | Testé |
| Flux HLS | Lecture native, ou par hls.js si le navigateur ne sait pas | Fonctionnel |
| Classements de podcasts | Top 100 dans 20 pays, 19 catégories et leurs thèmes | Testé |
| Recherche de podcasts | Par mot, filtrable par pays, catégorie et thème | Testé |
| Épisodes | Les 100 derniers au plus, reprise à la même position, saut et vitesse | Testé |
| Podcasts suivis | Conservés sur l'appareil, sous « Mes podcasts » | Testé |
| Minuterie | Arrêt après 15 à 90 minutes | Testé |
| Flux personnel | Ajout d'une adresse `https` | Testé |
| Ouverture hors ligne | L'interface s'ouvre sans réseau, l'écoute exige une connexion | Fonctionnel |
| Écran verrouillé | Commandes lecture, arrêt, favori suivant et précédent | À valider sur appareil |
| Vieille tablette Android | Couleurs et mise en page adaptées | À valider sur appareil |

## Installer sur un appareil

1. Ouvrir [l'application](https://theaibreakfastclub.github.io/Myradioapp/), avec le **M** majuscule dans l'adresse.
2. Android, dans Chrome : menu ⋮, puis **Ajouter à l'écran d'accueil**.
3. iPhone, dans Safari : **Partager**, puis **Sur l'écran d'accueil**.

## Architecture

Pas de serveur, pas de compilation, pas de dépendance à installer.

```text
/
├── index.html              # Toute l'application : styles, interface, stations, lecteur
├── accueil.html           # Page d'accueil : le poste à galène
├── fonts/                  # Police Federo, licence OFL
├── sw.js                   # Ouverture hors ligne et mises à jour
├── manifest.webmanifest    # Nom, icône et affichage plein écran
├── icon-192.png, icon-512.png
├── tests/test_myradioapp.py     # Tests dans un vrai navigateur
├── docs/                   # Architecture et cadre juridique
└── .github/workflows/      # Tests lancés à chaque envoi
```

Détails : [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Composants et licences

| Composant | Usage | Licence |
| :--- | :--- | :--- |
| HTML, CSS et JavaScript natifs | Application | Voir [LICENSE.txt](LICENSE.txt) |
| [Radio Browser](https://www.radio-browser.info/) | Annuaire des stations | Données du domaine public |
| [API de recherche d'Apple](https://performance-partners.apple.com/search-api) et classements | Podcasts : classements, recherche, épisodes | Gratuit et sans clé, conditions d'Apple |
| [hls.js 1.5.13](https://github.com/video-dev/hls.js) | Flux HLS, chargé seulement si nécessaire | Apache 2.0 |
| [Federo](https://fontsource.org/fonts/federo) | Police de la page d'accueil, hébergée ici | SIL OFL 1.1 |
| [Playwright](https://playwright.dev/) | Tests uniquement | Apache 2.0 |

Les noms, logos, pochettes, programmes et podcasts appartiennent à leurs éditeurs. Myradioapp sert à les écouter, pas à les réutiliser. Voir [docs/LEGAL.md](docs/LEGAL.md).

## Données personnelles

- Favoris, podcasts suivis, positions de lecture et réglages restent dans le navigateur de l'appareil.
- Myradioapp n'a ni compte, ni cookie, ni mesure d'audience.
- Des services tiers reçoivent des requêtes : annuaire, Apple, radios, hébergeurs. Le détail est dans [docs/LEGAL.md](docs/LEGAL.md).

## Développement local

```bash
git clone https://github.com/TheAIbreakfastclub/Myradioapp.git
cd Myradioapp
python3 -m http.server 8000
```

Puis ouvrir `http://localhost:8000`.

Tests :

```bash
pip install -r tests/requirements.txt
playwright install chromium
python tests/test_myradioapp.py
```

## Déploiement

GitHub Pages publie la branche `main`, dossier racine. Tout envoi sur `main` met donc l'application à jour, en une à deux minutes. Les tests tournent en parallèle : ils signalent une erreur, mais ne bloquent pas la publication.

## Limites connues

- Les adresses des flux changent sans préavis. Elles ont été relevées le 26 décembre 2026.
- Les publicités des radios commerciales font partie du flux et ne sont pas retirées.
- Apple limite sa recherche à environ 20 appels par minute. Myradioapp garde les réponses dix minutes.
- Les podcasts réservés aux abonnés et certains flux privés n'apparaissent pas.
- Les épisodes ne se téléchargent pas : l'écoute exige une connexion.
- Certaines radios limitent l'écoute à leur pays.
- Absentes de l'annuaire à cette date : BBC Radio 2, BBC 6 Music, WNYC et RTL2.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Cadre juridique et données](docs/LEGAL.md)
- [Contribuer](CONTRIBUTING.md)
- [Consignes pour assistants IA](AGENTS.md)
- [Journal des versions](CHANGELOG.md)
