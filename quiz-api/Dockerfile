# Image de l'API basée sur une image python
FROM python:3.13-alpine

WORKDIR /app

# Dépendances d'abord, pour profiter du cache Docker
COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

ENV FLASK_DEBUG=0 \
    FLASK_ENV=production \
    FLASK_APP=app.py \
    PYTHONUNBUFFERED=1

# Code + modèle de base vide (db_empty.db.save)
COPY . .

# La base vit dans /app/data (bind mount) ; elle est créée au démarrage depuis le modèle si absente
RUN mkdir -p /app/data

LABEL maintainer="HO Richard <richard.ho@edu.esiee.fr>"

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--worker-class", "gthread", "--workers", "1", "--threads", "4", \
     "--log-level", "info", "--error-logfile", "-", "--access-logfile", "-", \
     "--access-logformat", "%(h)s %(t)s \"%(r)s\" %(s)s %(b)s xff=\"%({x-forwarded-for}i)s\"", \
     "app:app"]
