# TchadExam

Plateforme pédagogique Django pour consulter des annales et concours, suivre des formations et gérer des comptes apprenants. L'interface est en français par défaut et reprend la palette bleu et blanc du logo fourni.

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

Les prestataires de paiement et l'envoi SMS/WhatsApp ne sont pas activés : ils nécessitent les clés de services réels. Les interfaces fournisseurs de paiement échouent explicitement tant qu'elles ne sont pas configurées.
