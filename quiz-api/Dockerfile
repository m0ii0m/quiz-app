# Stage 1: install the Python dependencies into a virtualenv
FROM python:3.13.18-alpine3.25 AS build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: runtime image with the virtualenv and the code only
FROM python:3.13.18-alpine3.25

RUN addgroup -S app && adduser -S -G app app

COPY --from=build /opt/venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH" \
    FLASK_DEBUG=0 \
    FLASK_ENV=production \
    FLASK_APP=app.py \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Code + empty database template (db_empty.db.save)
COPY . .

# The database lives in /app/data (bind mount); it is created at startup from the template if missing
RUN mkdir -p /app/data && chown app:app /app/data

USER app

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--worker-class", "gthread", "--workers", "1", "--threads", "4", \
     "--log-level", "info", "--error-logfile", "-", "--access-logfile", "-", \
     "--access-logformat", "%(h)s %(t)s \"%(r)s\" %(s)s %(b)s xff=\"%({x-forwarded-for}i)s\"", \
     "app:app"]
