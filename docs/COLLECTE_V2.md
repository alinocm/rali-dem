# Collecte v2 — mise en œuvre

Branche `corrections-p0`. Cette notice décrit ce qui change, ce qu'il reste
à faire avant la collecte et comment préparer la banque d'items.

## Ce qui change

| Domaine | Avant (collecte 2026) | Maintenant (protocole v2) |
| --- | --- | --- |
| Temps estimés | Un seul (ERT-B), affiché à l'étudiant | ERT-A (Ms Generator V2) et ERT-B, calculés par le serveur, jamais affichés |
| Variables de complexité | Fixées en dur ou modifiées par la page | Calculées par le générateur et enregistrées telles quelles |
| Items | Générés à la volée pour chaque étudiant | 24 items d'une banque validée (communs à tous) + 6 générés, en rotation |
| Mode Bloom / complexité | Compréhension = « moyen », Analyse = « élevé » | Les 15 objectifs dans les 2 modes ; niveau calculé sans le bonus Analyse |
| Options | Cases vides, justifications « erreur : … » | Seulement les options réelles ; même forme de justification pour toutes |
| Écran | Chronomètre, ERT, objectif et mode affichés | Seulement « Question n / 30 » |
| Fiabilité | Réponses perdues, doublons, questions sautées | Nouvel essai automatique, une réponse par question, boutons bloqués après un clic |
| Reprise | Impossible après une coupure | Reprise par le même e-mail ou après rechargement de la page |
| Consentement | Toujours enregistré « oui », texte incomplet | Case réellement transmise, version et date enregistrées |
| Exports | Colonnes décalées (v1) | Sans nom, prénom ni e-mail ; colonnes conformes à l'en-tête |

Les tables existantes sont conservées ; la migration ajoute des colonnes et des
tables au démarrage du serveur, sans toucher aux données de 2026.

## Décisions prises (26/11/2026)

- Conservation des données : 5 ans après la fin de la thèse ; contact : alinocm@gmail.com.
- CONTRAP compte 1 négation (pas de double négation au sens du protocole).
- Pas de correction pendant la session (`FEEDBACK_IMMEDIAT = False`) :
  l'étudiant voit seulement « Réponse enregistrée ».

## À faire avant la collecte

1. **Sauvegarder les données 2026** : télécharger les trois exports v1 depuis la
   page administrateur **avant** tout redéploiement (la base actuelle n'est pas
   sur un volume et sera effacée).
2. **Railway** : attacher un volume persistant monté sur `/data` au service
   `web` (la base y est créée quand `RAILWAY_ENVIRONMENT` est défini) et prévoir
   une sauvegarde régulière.
3. **Sécurité** : définir la variable `RALI_SECRET_KEY` sur Railway (longue
   valeur aléatoire), puis changer le mot de passe administrateur avec le
   bouton « Changer mon mot de passe » sous le nom de l'utilisateur connecté.
   Le code ne contient aucun mot de passe par défaut : sur une base vide, le
   compte `admin@rali-dem.cm` n'est créé que si la variable
   `RALI_ADMIN_PASSWORD` (12 caractères au moins) est définie sur Railway.
   La route `/api/diagnostic` est réservée à l'administrateur connecté.
4. **Banque d'items** : la préparer et la faire valider (ci-dessous).
5. **Pilote** : faire passer 10 à 15 étudiants, puis vérifier l'export.

## Préparer la banque d'items

Tout se fait dans la page administrateur, menu **Expérimentation**, carte
« Banque d'items ».

1. **Générer les candidats** (3 par combinaison par défaut, soit 90 items).
2. **Télécharger la fiche** `banque_items_relecture.csv` et l'ouvrir dans Excel
   (séparateur `;`). Les enseignants écrivent `valide` ou `rejete` dans la
   colonne `statut` (les accents et les majuscules sont acceptés) et, si
   besoin, un commentaire. Ne pas modifier `code_item`.
3. **Envoyer la fiche remplie**, enregistrée au format CSV. On peut l'envoyer
   plusieurs fois ; les lignes non reconnues sont signalées.
4. Le compteur doit indiquer **30 / 30 combinaisons validées**. Pour les
   combinaisons restantes, utiliser « Seulement les combinaisons sans item
   validé », puis recommencer les étapes 2 et 3.

Si plusieurs items sont validés pour une combinaison, le plus ancien est
retenu. Dès qu'un item retenu a été présenté à un étudiant, sa combinaison est
verrouillée (🔒) : on ne peut plus la changer, pour que tous les étudiants
reçoivent le même item. Les items du pilote sont donc ceux de la collecte.

Les mêmes opérations restent possibles par l'API (`/api/exp/banque/generer`,
`/export`, `/validation`, `/validation_csv`, `/etat`).

## Colonnes ajoutées après le pilote (30/11/2026)

- `temps_actif_s` : temps de réponse sans le temps passé hors de l'onglet
  (`temps_reel_s` − `temps_cache_s`). C'est le temps à analyser.
- `option_choisie` : texte de l'option cliquée.
- `distracteur_index` : 0 = bonne réponse, 1 à 3 = distracteur choisi, dans
  l'ordre de `distracteurs_json` de l'export des items.

Une session passe à « terminee » dès la 30e réponse, même si le questionnaire
n'est pas rempli. L'étudiant qui revient avec son e-mail est alors conduit au
questionnaire.

## Alerte sur les réponses très rapides (décision du 30/11/2026)

Après 3 réponses consécutives données en moins de 3 secondes de temps actif,
l'étudiant voit, entre deux questions, l'écran « Prenez le temps de lire ». Le
chronomètre de la question suivante ne démarre qu'après la fermeture de ce
message. Le compte repart à zéro après chaque alerte. La réponse qui a déclenché
l'alerte porte `alerte_rapide = 1` dans l'export. Seuil et nombre :
`SEUIL_RAPIDE_S` et `NB_RAPIDES_ALERTE` dans `backend/experimentation.py`.

## Phases : pilote et collecte (décision du 30/11/2026)

La page administrateur (Expérimentation) affiche la phase en cours et un bouton
pour passer de l'une à l'autre. Chaque phase a ses propres sessions :

- un étudiant qui a fait le pilote peut passer la collecte avec le même e-mail ;
- une session de pilote inachevée n'est pas reprise pendant la collecte ;
- la rotation des items générés repart de 0 au début de la collecte.

Les sessions faites avant l'ajout de cette notion sont rangées dans le pilote.
L'export des réponses et celui du questionnaire contiennent `phase` et
`participant_pilote` (1 si l'étudiant a fait au moins une session de pilote).
Analyse principale : `phase = collecte` et `participant_pilote = 0`.

**Avant le premier étudiant de la collecte, cliquer sur « Passer à la collecte
principale ».**

## Exports (administrateur)

| Route | Contenu |
| --- | --- |
| `/api/exp/export/reponses` | Une ligne par réponse : item, source, position des options, ERT-A, ERT-B et leurs composantes, temps, temps passé hors de la page |
| `/api/exp/export/items` | Tous les items servis, avec leur texte complet |
| `/api/exp/export/qualitatif` | Questionnaire, une ligne par session |
| `/api/exp/export/v1/...` | Données de la collecte 2026 |

## Réglages (`backend/experimentation.py`)

- `NB_GENERES = 6` : nombre de questions générées par session.
- `FEEDBACK_IMMEDIAT = False` : aucune correction pendant la session.
- `CONSENTEMENT_VERSION` : à changer si le texte du consentement change.

Les coefficients des deux formules sont dans `backend/calculator.py`
(`PARAMS_VERSION`) et ne doivent pas être modifiés pendant une collecte.

## Étiquette `structure_syntaxique` (correction du 18/12/2026)

Le champ `structure_syntaxique` reprenait l'étiquette fixe du gabarit, qui ne
correspondait pas toujours aux phrases produites :

- IMP, NEG_IMP et CONTRAP étaient étiquetés SVI, QUANT_TRAD et NEG_QUANT
  EVENT, alors que leurs propositions sont construites en SVO ;
- NEG_SIMPLE et MORGAN étaient étiquetés SVO, alors qu'ils tirent leur
  structure parmi les cinq ;
- VVER et TVER étaient étiquetés SVO, alors qu'ils portent sur P et Q.

Désormais : `SVO` pour les objectifs en SVO, `SYMBOLIQUE` pour VVER et TVER,
et la structure réellement tirée pour NEG_SIMPLE et MORGAN (`SVP`, `EVENT`…,
ou `SVO+SVI` quand P et Q n'ont pas la même structure).

Les items déjà enregistrés gardent l'ancienne étiquette. La colonne
`structure_syntaxique` des exports de la collecte de décembre 2026 n'est donc
pas fiable et ne doit pas être utilisée telle quelle ; aucune analyse de la
thèse ne s'appuie sur elle.
