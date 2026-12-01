# Catalogue des documents

## Retrouver un document sur le site

Ouvre **Ressources** dans la navigation ou va directement sur `/examens/ressources/`. Les boutons de série filtrent les documents par série; la recherche permet aussi de filtrer par mots du titre, niveau et série. Tous les mots saisis doivent apparaître dans le titre; l'ordre est libre. Les résultats présentent le titre, la matière, le niveau, les séries, la description et la source. Les sujets locaux proposent un aperçu PDF; les références externes ouvrent la page de leur source, où les conditions d'accès peuvent varier.

Les catégories du Bac comprennent A4, A4A, AB, C, D et E. Les pages de référence actuellement trouvées confirment A4, AB, C et D dans l'index du baccalauréat, et des sujets communs C/E sur les pages de matières. Les sujets sont classés séparément par séries lorsqu'ils sont spécifiques, et reliés à toutes les séries concernées lorsqu'ils sont communs. Aucune page de sujet A4A n'a été vérifiée : la série est listée mais n'a pas de faux sujet attribué. Les sujets D de mathématiques 2017–2021 sont intégrés comme PDF locaux. Les PDF D de physique-chimie (2019, 2022) et de SVT (2014–2023) sont consultables directement chez Tchad Éducation, sans copie sur TchadExam. Les autres entrées restent des pages de référence lorsque le fichier direct n'est pas publiquement vérifiable.

Les pages de matières consultées comprennent [mathématiques](https://tchadeducation.com/mathematiques-au-bac-tchad/), [physique-chimie](https://tchadeducation.com/physique-chimie-au-bac-tchad/), [biologie](https://tchadeducation.com/biologie-au-bac-tchad/), [français](https://tchadeducation.com/francais-au-bac-tchad/), [histoire-géographie](https://tchadeducation.com/histoire-geographie-au-bac-tchad/), [philosophie](https://tchadeducation.com/philosophie-au-bac-tchad/) et [anglais](https://tchadeducation.com/anglais-au-bac-tchad/).

## Document classé

| Titre dans le catalogue | Type | Matière | Niveau et série | Pages | Année | État du PDF |
| --- | --- | --- | --- | ---: | --- | --- |
| Top Chrono — Physique & Chimie, Première C & D | Manuel de révision | Physique-Chimie | Première, C et D | 396 | Non renseignée | Aperçu en ligne et téléchargement |
| La chimie en Seconde — Corrigé | Autre ressource | Physique-Chimie | Seconde | 46 | Non renseignée | Aperçu en ligne et téléchargement |
| Statistique et probabilités — Travaux dirigés (4e édition) | Livre d’exercices | Mathématiques | Supérieur | 217 | Non renseignée | Aperçu en ligne et téléchargement |

Les trois fichiers sources se trouvent dans le dossier `Sujets/`. La date de numérisation ou les métadonnées du fichier ne sont pas considérées comme l'année de publication.

Chaque fiche du catalogue affiche une couverture du document. Dans l'administration, ajoute l'image originale du document dans **Couverture du document** (JPG, PNG ou WEBP, 5 Mo maximum); elle remplace l'illustration générée automatiquement selon le titre et la matière. Cliquer sur la couverture ouvre la fiche. En production, les fichiers de couverture doivent être conservés par le stockage média configuré pour le site.

## Ajouter un document avec l'administration

1. Démarre le site et ouvre `/admin/` avec un compte administrateur.
2. Crée la matière si elle n'existe pas dans **Catalogue → Matières**.
3. Vérifie le niveau et ajoute chaque série manquante dans **Catalogue → Séries** (une série est liée à son niveau).
4. Dans **Examens → Ressources documentaires**, crée une fiche descriptive : titre reconnaissable, type, matière, niveau, toutes les séries concernées, collection/éditeur, nom du fichier source et nombre de pages. Ne renseigne l'année que si elle est indiquée comme année de publication.
5. Active **visible dans le catalogue** et joins le PDF seulement si tu as le droit de le diffuser.
6. La fiche affiche alors un aperçu intégré et un bouton de téléchargement.

Les limites de fichier acceptées sont un PDF de 30 Mo maximum. Les fichiers envoyés par l'administration sont stockés sous `media/study_resources/` ; ils ne sont pas enregistrés dans la base de données.

## Charger les fiches de démarrage

Les fixtures contiennent les matières, niveaux, séries et fiches descriptives. Les fichiers PDF ne sont pas inclus dans Git :

```powershell
python manage.py loaddata countries levels subjects series study_resources
```

Les PDF sont stockés sous `media/study_resources/`, dossier ignoré par Git. Pour un autre environnement, charge les fichiers autorisés depuis l'administration afin que les liens d'aperçu et de téléchargement fonctionnent.

## Annales de mathématiques Bac D

Les sujets accessibles au téléchargement public sur [la page Mathématiques au Bac Tchad](https://tchadeducation.com/mathematiques-au-bac-tchad/) ont été renommés et intégrés à **Examens → Sujets** pour 2017, 2018, 2019, 2020 et 2021. Les PDF sont placés sous `static/papers/` afin qu'ils soient livrés avec les fichiers statiques de Vercel, sans dépendre d'un stockage média temporaire. Des copies sous `static/papers/downloads/` sont liées avec l'attribut navigateur `download`; les fichiers originaux restent disponibles pour l'aperçu intégré.

Des transcriptions textuelles publiques pour 2010–2016 sont consultables sur [Sunudaara](https://sunudaara.com/bac/bac-maths-d-tchad-2010). Elles sont proposées dans la liste des sujets par un lien externe; aucun PDF original n'est fourni pour ces années. Les pages 1997–2009 n'ont pas été trouvées en accès public vérifiable et ne sont donc pas présentées comme disponibles. La commande de déploiement Vercel ajoute les fiches PDF 2017–2021 de façon idempotente. Pour une base déjà initialisée, la commande peut aussi être lancée manuellement après le chargement du catalogue de base :

```powershell
python manage.py seed_bac_d_papers
```

Les fiches conservent le lien vers leur page source. Les PDF intégrés peuvent également être gérés depuis **Examens → Sujets** avec le champ **Fichier statique**, qui attend un chemin relatif sous `static/`. Les annales sans PDF hébergé affichent explicitement un lien de consultation externe plutôt qu'un aperçu ou un bouton de téléchargement fictif.

## Physique-Chimie Bac D

Les PDF Bac D de 2019 et 2022 sont proposés dans **Examens → Sujets** comme aperçus externes vers les fichiers publics de [Tchad Éducation](https://tchadeducation.com/physique-chimie-au-bac-tchad/). Le bouton ouvre le PDF dans un nouvel onglet; le téléchargement reste géré par le lecteur PDF du navigateur. Les documents ne sont pas recopiés dans le dépôt, faute de licence de redistribution vérifiée. Le slug source du sujet 2019 contient une coquille (`20019`), mais sa page et le titre du PDF indiquent bien 2019.

## Biologie / SVT Bac D

Les PDF 2014–2023 sont proposés dans **Examens → Sujets** comme aperçus externes vers [la page Biologie au Bac Tchad](https://tchadeducation.com/biologie-au-bac-tchad/). Les liens publics de chacune de ces dix années ont été vérifiés en réponse `application/pdf`; aucune copie n'est hébergée dans le dépôt faute de licence de redistribution vérifiée. Le filtre « Biologie / SVT » est disponible même si cette matière n'est pas encore enregistrée dans la base de production.

La plage demandée « 1900–2026 » semble vouloir dire « 1990–2026 ». Les années 2012–2013 de Biologie et 2010, 2012–2013 de Physique-Chimie demandent une connexion; 2006–2008 Biologie le demande également. Aucun sujet public vérifié n'a été trouvé pour 1990–2009, 2024–2026, ni pour les années de Physique-Chimie autres que 2019 et 2022. Elles ne sont donc pas annoncées comme disponibles.

## Concours et archives

Les concours sont filtrables par catégorie nationale ou internationale et par organisme. Les fiches peuvent indiquer les filières, conditions d'âge, frais de dossier et lien vers l'avis officiel. Ces champs restent vides tant que l'information n'est pas vérifiée. Les sujets et corrigés PDF se joignent dans l'administration; ils sont consultables et téléchargeables depuis la fiche du concours.

Le fichier `apps/competitions/fixtures/tchad_competitions.json` fournit un catalogue de départ établi à partir des informations communiquées. L'annonce ONECS citée fait état de 34 concours d'entrée en première année pour 2026-2027, mais les sources disponibles ne nomment pas les 34 filières. Le catalogue ne prétend donc pas être exhaustif. URF, INST/INSTA, INSP Mao et ENSET Sarh sont conservés comme fiches non publiées car ils restent à confirmer. Les filières ENASTIC affichées sont explicitement une référence 2025, à reconfirmer pour 2026-2027. Les liens officiels et les champs individuels d'âge et de frais ne sont pas inventés.

Pour charger les données initiales dans une base vide :

```powershell
python manage.py loaddata countries levels subjects series study_resources organizations tchad_competitions
```

Les fixtures ne contiennent aucun sujet ni corrigé de concours. N'ajoute un PDF dans l'administration que si le fichier et les droits de diffusion sont disponibles.

## Règles de classement

- **Annale** : un sujet associé à un examen et une année va dans Examens → Examens/Sujets.
- **Manuel ou livre d'exercices** : une ressource pédagogique non rattachée à une session d'examen va dans Ressources documentaires.
- Classe par la matière et le niveau réellement visibles sur le document ; relie toutes les séries couvertes.
- Ne déduis pas l'année de publication de la date de scan, de modification ou du nom du fichier.
- Renseigne le nom de fichier d'origine pour retrouver la copie source sans prendre le chemin local pour une URL publique.
