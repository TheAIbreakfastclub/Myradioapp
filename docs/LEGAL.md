# Cadre juridique et données

Document d'information. Il ne remplace pas l'avis d'un juriste.

## Contenus des radios

- Les programmes, la musique, les noms et les logos restent la propriété de leurs éditeurs.
- Ondes ouvre le flux public de chaque radio. Elle ne l'enregistre pas et ne le rediffuse pas.
- Ondes n'est affiliée à aucune radio.
- Les conditions d'utilisation de chaque radio n'ont pas été vérifiées une par une. Le faire avant toute diffusion large ou commerciale.

Demande de retrait d'une station : ouvrir un [ticket](https://github.com/TheAIbreakfastclub/Myradioapp/issues).

## Composants de tiers

| Élément | Statut |
| :--- | :--- |
| Données de Radio Browser | Domaine public, selon [l'annuaire](https://api.radio-browser.info/) |
| hls.js | Licence Apache 2.0 |

## Données conservées sur l'appareil

Favoris, dernière station et pays, dans le stockage du navigateur. Effacer les données du site les supprime.

## Requêtes envoyées à des tiers

Comme pour toute page web, chaque service reçoit au moins l'adresse IP de l'appareil.

| Destinataire | Ce qui est envoyé | Quand |
| :--- | :--- | :--- |
| GitHub Pages | Demande de la page | À l'ouverture |
| Radio Browser | Demande de la liste des serveurs | À l'ouverture |
| Radio Browser | Mots cherchés, pays, genre | À chaque recherche |
| Radio Browser | Station écoutée, pour ses statistiques | À la lecture d'une station de l'annuaire |
| La radio | Demande du flux | À l'écoute |
| Sites hébergeant les logos | Demande de l'image | À l'affichage des résultats |
| cdnjs (Cloudflare) | Demande de hls.js | Si le navigateur ne lit pas le HLS |

La page demande au navigateur de ne pas transmettre son adresse à ces services (`no-referrer`).

## Référencement

La page demande aux moteurs de recherche de ne pas l'indexer. Le dépôt et l'application restent publics.
