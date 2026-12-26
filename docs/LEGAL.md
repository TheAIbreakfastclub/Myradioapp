# Cadre juridique et données

Document d'information. Il ne remplace pas l'avis d'un juriste.

## Contenus des radios

- Les programmes, la musique, les noms et les logos restent la propriété de leurs éditeurs.
- Myradioapp ouvre le flux public de chaque radio. Elle ne l'enregistre pas et ne le rediffuse pas.
- Myradioapp n'est affiliée à aucune radio.
- Les conditions d'utilisation de chaque radio n'ont pas été vérifiées une par une. Le faire avant toute diffusion large ou commerciale.

Demande de retrait d'une station : ouvrir un [ticket](https://github.com/TheAIbreakfastclub/Myradioapp/issues).

## Podcasts

- L'écoute est gratuite et se fait depuis le serveur choisi par chaque éditeur. Rien n'est copié ni rediffusé.
- Les épisodes, pochettes et résumés restent protégés : Myradioapp ne donne aucun droit de réutilisation.
- Les classements et la recherche viennent d'Apple. Chaque fiche renvoie vers Apple Podcasts.
- Les [conditions d'Apple](https://performance-partners.apple.com/resources/documentation/itunes-store-web-service-search-api/) limitent l'usage des contenus promotionnels, dont les pochettes d'albums. Elles ne citent pas les podcasts. À vérifier avant toute diffusion large ou commerciale.

## Composants de tiers

| Élément | Statut |
| :--- | :--- |
| Données de Radio Browser | Domaine public, selon [l'annuaire](https://api.radio-browser.info/) |
| hls.js | Licence Apache 2.0 |

## Données conservées sur l'appareil

Favoris, podcasts suivis, positions de lecture, dernière écoute, pays et vitesse, dans le stockage du navigateur. Effacer les données du site les supprime.

## Requêtes envoyées à des tiers

Comme pour toute page web, chaque service reçoit au moins l'adresse IP de l'appareil.

| Destinataire | Ce qui est envoyé | Quand |
| :--- | :--- | :--- |
| GitHub Pages | Demande de la page | À l'ouverture |
| Radio Browser | Demande de la liste des serveurs | À l'ouverture |
| Radio Browser | Mots cherchés, pays, genre | À chaque recherche |
| Radio Browser | Station écoutée, pour ses statistiques | À la lecture d'une station de l'annuaire |
| Apple | Mots cherchés, pays, thème, podcast ouvert | Dans la rubrique Podcasts |
| La radio ou l'hébergeur du podcast | Demande du flux ou de l'épisode | À l'écoute |
| Sites hébergeant logos et pochettes | Demande de l'image | À l'affichage des résultats |
| cdnjs (Cloudflare) | Demande de hls.js | Si le navigateur ne lit pas le HLS |

La page demande au navigateur de ne pas transmettre son adresse à ces services (`no-referrer`).

## Référencement

La page demande aux moteurs de recherche de ne pas l'indexer. Le dépôt et l'application restent publics.
