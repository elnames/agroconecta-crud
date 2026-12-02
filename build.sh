#!/usr/bin/env bash
# script de build que ejecuta Render en cada despliegue
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py cargar_demo
