#!/usr/bin/env python3
"""Fill the quiz through the API: delete every question, then recreate those of questions.json.

The order of the questions in questions.json gives their position (1, 2, 3...).
The "image" field is a path relative to this folder, sent as a base64 data URI.

Usage:
    PASSWORD=... python3 seed/seed.py                                   # local: http://localhost:8080/api
    BASE_URL=https://quiz.moiiom.fr/api PASSWORD=... python3 seed/seed.py

Without PASSWORD, the password is prompted for. Outside localhost, a confirmation is asked
(pass --yes to skip it). No dependency outside the standard library.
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
        sys.exit(f"Failed: {what} -> HTTP {status} {text[:200]}")


def image_data_uri(relative_path):
    path = HERE / relative_path
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def main():
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))

    host = urlparse(BASE_URL).hostname
    if host not in ("localhost", "127.0.0.1") and "--yes" not in sys.argv:
        answer = input(f"Every question on {BASE_URL} will be deleted and recreated. Continue? [y/N] ")
        if answer.strip().lower() not in ("o", "oui", "y", "yes"):
            sys.exit("Cancelled.")

    password = os.environ.get("PASSWORD") or getpass.getpass("Admin password: ")
    status, text = call("POST", "/login", {"password": password})
    expect(status, text, 200, "login")
    token = json.loads(text)["token"]

    status, text = call("DELETE", "/questions/all", token=token)
    expect(status, text, 204, "delete questions")
    print(f"{BASE_URL}: questions deleted")

    for position, question in enumerate(questions, start=1):
        payload = dict(question, position=position)
        if payload.get("image"):
            payload["image"] = image_data_uri(payload["image"])
        status, text = call("POST", "/questions", payload, token=token)
        expect(status, text, 200, f"question {position} ({question['title']})")
        print(f"  {position:2d}. {question['title']}")

    status, text = call("GET", "/quiz-info")
    expect(status, text, 200, "check")
    size = json.loads(text)["size"]
    if size != len(questions):
        sys.exit(f"Failed: {size} questions in the database, {len(questions)} expected")
    print(f"OK: {size} questions in the database")


if __name__ == "__main__":
    main()
