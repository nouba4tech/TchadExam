#!/usr/bin/env bash
# Build Vercel (appelé par vercel.json). Toutes les commandes sont idempotentes.
set -euo pipefail
pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py setup_production
python manage.py seed_bac_d_papers
python manage.py import_banque_sujets
python manage.py import_corrections
python manage.py seed_study_resources
python manage.py seed_formations
python manage.py collectstatic --noinput
