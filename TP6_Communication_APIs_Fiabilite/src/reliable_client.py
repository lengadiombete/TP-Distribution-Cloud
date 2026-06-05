"""Client HTTP avec timeout, retry, backoff exponentiel et jitter.

Demarrer d'abord le serveur:
    python api_server.py
Puis lancer:
    python reliable_client.py
"""

import json
import random
import time
import urllib.error
import urllib.request
import uuid

BASE_URL = "http://localhost:8000"
RETRYABLE_STATUS = {500, 502, 503, 504}


def request_json(method: str, path: str, data=None, token=None, timeout=5, retries=2, base_delay=1, idempotency_key=None):
    body = None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    if data is not None:
        body = json.dumps(data).encode("utf-8")

    url = BASE_URL + path
    last_error = None

    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=body, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as response:
                payload = response.read().decode("utf-8")
                return response.status, json.loads(payload) if payload else {}
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in RETRYABLE_STATUS or attempt == retries:
                try:
                    payload = json.loads(exc.read().decode("utf-8"))
                except Exception:
                    payload = {"error": str(exc)}
                return exc.code, payload
        except Exception as exc:
            last_error = exc
            if attempt == retries:
                raise

        delay = min(base_delay * (2 ** attempt), 10)
        delay = random.uniform(0, delay)  # full jitter
        print(f"Retry {attempt + 1}/{retries} apres {delay:.2f}s - cause: {last_error}")
        time.sleep(delay)

    raise RuntimeError(f"Echec apres retries: {last_error}")


if __name__ == "__main__":
    print("1) Login")
    status, payload = request_json("POST", "/api/v1/auth/login", {"username": "michael", "password": "admin123"})
    print(status, payload)
    token = payload["token"]

    print("\n2) Creation document avec Idempotency-Key")
    idem = str(uuid.uuid4())
    doc = {"title": "Rapport TP6", "content": "Communication API et fiabilite", "tags": ["api", "fiabilite"]}
    print(request_json("POST", "/api/v1/documents", doc, token=token, retries=0, idempotency_key=idem))
    print("Rejeu de la meme requete avec la meme cle:")
    print(request_json("POST", "/api/v1/documents", doc, token=token, retries=0, idempotency_key=idem))

    print("\n3) Liste des documents")
    print(request_json("GET", "/api/v1/documents?page=1&per_page=10", token=token, timeout=3))

    print("\n4) Recherche")
    print(request_json("GET", "/api/v1/search?q=tp6", token=token, timeout=3))
