# MBSDC Chauffeur — règles de travail

Appli des chauffeurs Masterbulk SDC Trans, publiée sur GitHub Pages :
https://papybeepbeep-rgb.github.io/MBSDCchauffeur/
Copie sur claude.ai : artifact 39f5cce2-2308-48e7-abfb-0a9f3110c72a (« MBSDC Chauffeur »).

## Avant CHAQUE envoi sur GitHub (demande de l'utilisateur)
Mettre à jour la date de mise à jour et le numéro de version, juste avant le commit :

    python3 outils/maj_date.py index.html [copie_claude_ai.html]

Passer aussi la copie claude.ai pour que les deux restent identiques (même date, même version),
puis republier l'artifact. Version : 1.JJMMAAAA (NNNN), NNNN repart à 0001 chaque jour.
`outils/maj_clients.py` le fait déjà quand il écrit une mise à jour des clients.

## Autres règles
- Ne jamais mettre Listing_horaires_clients.xlsx sur GitHub (dépôt public).
- Montrer les changements d'apparence sur claude.ai d'abord ; n'envoyer sur GitHub qu'après l'accord de l'utilisateur.
- Les deux copies ne sont pas identiques (GitHub a en plus manifest/icônes) : appliquer chaque changement aux deux, ne jamais copier l'une sur l'autre.
