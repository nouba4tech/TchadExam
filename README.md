# TchadExam

Plateforme pédagogique Django pour consulter des annales et concours, suivre des formations et gérer des comptes apprenants. L'interface est disponible en français, anglais et arabe littéraire et reprend la palette bleu et blanc du logo fourni.

## Prérequis

- Python 3.11 ou 3.12
- pip
- Redis uniquement pour les tâches asynchrones Celery

## Installation locale

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements\dev.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Le site est servi sur `http://127.0.0.1:8000/`. L'administration est disponible à `/admin/`. SQLite est utilisé par défaut ; PostgreSQL peut être configuré avec `DATABASE_URL`.

## Docker

```powershell
Copy-Item .env.example .env
$env:DJANGO_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(50))"
docker compose up --build
```

Les conteneurs web et worker utilisent PostgreSQL et Redis. La clé générée est gardée dans la variable de l'actuel terminal (ne la commite pas). Le conteneur web applique les migrations au démarrage, collecte les fichiers statiques et écoute sur le port 8000. Pour créer le premier compte administrateur :

```powershell
docker compose exec web python manage.py createsuperuser
```

Les données de référence peuvent être chargées avec `python manage.py loaddata countries levels subjects` (ou en préfixant la commande par `docker compose exec web` dans Docker).

Le classement des manuels et autres documents (distincts des annales) est décrit dans [docs/catalogue-documents.md](docs/catalogue-documents.md). Le catalogue se trouve à `/examens/ressources/`. Les anciens sujets sont consultables à `/examens/sujets/` et filtrables par niveau, série, matière et année. Les fixtures complètes de départ sont `countries levels subjects series study_resources`.

Le sélecteur de langue est dans la barre de navigation. Consulte [docs/languages.md](docs/languages.md) pour gérer les traductions et [docs/catalogue-documents.md](docs/catalogue-documents.md) pour classer les documents.

## Vérifications

```powershell
python manage.py check
pytest
```

## Modules

- `accounts` : utilisateurs, profils et authentification
- `catalog`, `exams`, `competitions` : référentiels, annales et concours
- `courses`, `learning`, `quizzes` : formations, progression et auto-évaluation
- `payments`, `community`, `notifications` : fondations pour abonnements, favoris et messages
- `api/v1` : API en lecture seule pour les contenus publiés

Le paiement des abonnements passe par CinetPay (Mobile Money et carte) : il s'active dès que les clés `CINETPAY_*` sont définies. L'envoi SMS/WhatsApp n'est pas activé.

## Mise en ligne

La configuration de production (base PostgreSQL, stockage des fichiers, CinetPay, e-mails, domaine) est décrite dans [docs/deploiement.md](docs/deploiement.md).
