#!/usr/bin/env python3
"""Remplit le quiz via l'API : supprime toutes les questions puis recrée celles de questions.json.

L'ordre des questions dans questions.json donne leur position (1, 2, 3...).
Le champ "image" est un chemin relatif à ce dossier, envoyé en data URI base64.

Usage :
    PASSWORD=... python3 seed/seed.py                                   # local : http://localhost:8080/api
    BASE_URL=https://quiz.moiiom.fr/api PASSWORD=... python3 seed/seed.py

Sans PASSWORD, le mot de passe est demandé. Hors localhost, une confirmation est demandée
(ajouter --yes pour la sauter). Aucune dépendance en dehors de la bibliothèque standard.
"""
import base64
import getpass
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080/api").rstrip("/")


def call(method, path, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE_URL + path, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def expect(status, text, wanted, what):
    if status != wanted:
        sys.exit(f"Échec : {what} -> HTTP {status} {text[:200]}")


def image_data_uri(relative_path):
    path = HERE / relative_path
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def main():
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))

    host = urlparse(BASE_URL).hostname
    if host not in ("localhost", "127.0.0.1") and "--yes" not in sys.argv:
        answer = input(f"Toutes les questions de {BASE_URL} vont être supprimées puis recréées. Continuer ? [o/N] ")
        if answer.strip().lower() not in ("o", "oui", "y", "yes"):
            sys.exit("Annulé.")

    password = os.environ.get("PASSWORD") or getpass.getpass("Mot de passe admin : ")
    status, text = call("POST", "/login", {"password": password})
    expect(status, text, 200, "login")
    token = json.loads(text)["token"]

    status, text = call("DELETE", "/questions/all", token=token)
    expect(status, text, 204, "suppression des questions")
    print(f"{BASE_URL} : questions supprimées")

    for position, question in enumerate(questions, start=1):
        payload = dict(question, position=position)
        if payload.get("image"):
            payload["image"] = image_data_uri(payload["image"])
        status, text = call("POST", "/questions", payload, token=token)
        expect(status, text, 200, f"question {position} ({question['title']})")
        print(f"  {position:2d}. {question['title']}")

    status, text = call("GET", "/quiz-info")
    expect(status, text, 200, "vérification")
    size = json.loads(text)["size"]
    if size != len(questions):
        sys.exit(f"Échec : {size} questions en base, {len(questions)} attendues")
    print(f"OK : {size} questions en base")


if __name__ == "__main__":
    main()
