#!/usr/bin/env bash
# Build Vercel (appelé par vercel.json). Toutes les étapes sont idempotentes.
set -euo pipefail
export DJANGO_SETTINGS_MODULE=config.settings.prod

PY=python3
$PY -m pip install --quiet -r requirements.txt 2>/dev/null \
  || $PY -m pip install --quiet --break-system-packages -r requirements.txt

if [ -z "${DATABASE_URL:-}" ]; then
  echo "DATABASE_URL absente : la base n'est pas préparée (le site utilisera db.sqlite3)."
else
  $PY manage.py migrate --noinput

  # Premier déploiement sur une base vide : on reprend tout le contenu de db.sqlite3
  # (sujets, corrigés, ressources, formations, comptes Mobile Money, administrateur).
  has_data=$($PY manage.py shell --no-imports -c "from apps.exams.models import ExamPaper; print(ExamPaper.objects.exists())" | tail -n 1)
  if [ "$has_data" = "False" ] && [ -f db.sqlite3 ]; then
    echo "Base vide : reprise du contenu de db.sqlite3"
    DATABASE_URL= $PY manage.py dumpdata --natural-foreign --natural-primary \
      -e contenttypes -e auth.permission -e sessions -e admin.logentry \
      -o /tmp/initial_data.json
    $PY manage.py loaddata /tmp/initial_data.json
  fi

  $PY manage.py setup_production
  $PY manage.py seed_bac_d_papers
  $PY manage.py import_banque_sujets
  $PY manage.py import_corrections
  $PY manage.py seed_study_resources
  $PY manage.py seed_formations
  $PY manage.py seed_concours_capesa
fi

# Fichiers statiques servis directement par Vercel depuis public/static/.
$PY manage.py collectstatic --noinput
rm -rf public && mkdir -p public && cp -r staticfiles public/static
