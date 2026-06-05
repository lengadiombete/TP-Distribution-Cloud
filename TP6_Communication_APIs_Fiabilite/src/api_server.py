"""Mini API HTTP pour le TP6 - Communication, APIs et Fiabilite.

Execution:
    python api_server.py
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json
import time
import uuid

DOCUMENTS = {}
IDEMPOTENCY_CACHE = {}
TOKENS = {"demo-token": "michael"}


def json_response(handler, status: int, payload: dict):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("X-Request-Id", str(uuid.uuid4()))
    handler.end_headers()
    handler.wfile.write(body)


def require_auth(handler) -> bool:
    auth = handler.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        json_response(handler, 401, {"error": "Token manquant"})
        return False
    token = auth.replace("Bearer ", "", 1)
    if token not in TOKENS:
        json_response(handler, 403, {"error": "Token invalide"})
        return False
    return True


class APIHandler(BaseHTTPRequestHandler):
    server_version = "TP6API/1.0"

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > 50_000:
            raise ValueError("Payload trop grand")
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")

    def do_POST(self):
        path = urlparse(self.path).path

        if path == "/api/v1/auth/login":
            try:
                data = self._read_json()
            except Exception:
                json_response(self, 400, {"error": "JSON invalide"})
                return
            if data.get("username") == "michael" and data.get("password") == "admin123":
                json_response(self, 200, {"token": "demo-token", "expires_in": 3600})
            else:
                json_response(self, 401, {"error": "Identifiants invalides"})
            return

        if path == "/api/v1/documents":
            if not require_auth(self):
                return
            idem_key = self.headers.get("Idempotency-Key")
            if idem_key and idem_key in IDEMPOTENCY_CACHE:
                json_response(self, 200, IDEMPOTENCY_CACHE[idem_key])
                return
            try:
                data = self._read_json()
            except Exception as exc:
                json_response(self, 400, {"error": str(exc)})
                return
            title = data.get("title")
            content = data.get("content")
            tags = data.get("tags", [])
            if not isinstance(title, str) or not title.strip() or len(title) > 200:
                json_response(self, 400, {"error": "title invalide"})
                return
            if not isinstance(content, str) or len(content) > 50_000:
                json_response(self, 400, {"error": "content invalide"})
                return
            if not isinstance(tags, list) or len(tags) > 10:
                json_response(self, 400, {"error": "tags invalide"})
                return
            doc_id = str(len(DOCUMENTS) + 1)
            doc = {"id": doc_id, "title": title, "content": content, "tags": tags}
            DOCUMENTS[doc_id] = doc
            response = {"document": doc, "created": True}
            if idem_key:
                IDEMPOTENCY_CACHE[idem_key] = response
            json_response(self, 201, response)
            return

        json_response(self, 404, {"error": "Endpoint introuvable"})

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/api/v1/auth/verify":
            if require_auth(self):
                json_response(self, 200, {"valid": True})
            return

        if path == "/api/v1/documents":
            if not require_auth(self):
                return
            page = max(int(query.get("page", [1])[0]), 1)
            per_page = min(max(int(query.get("per_page", [10])[0]), 1), 100)
            docs = list(DOCUMENTS.values())
            start = (page - 1) * per_page
            end = start + per_page
            json_response(self, 200, {"page": page, "per_page": per_page, "total": len(docs), "items": docs[start:end]})
            return

        if path.startswith("/api/v1/documents/"):
            if not require_auth(self):
                return
            doc_id = path.rsplit("/", 1)[-1]
            doc = DOCUMENTS.get(doc_id)
            if not doc:
                json_response(self, 404, {"error": "Document introuvable"})
                return
            json_response(self, 200, {"document": doc})
            return

        if path == "/api/v1/search":
            if not require_auth(self):
                return
            q = query.get("q", [""])[0].lower()
            if len(q) > 100:
                json_response(self, 400, {"error": "Query trop longue"})
                return
            if query.get("slow", ["0"])[0] == "1":
                time.sleep(3)  # simulation d'un service lent
            results = [d for d in DOCUMENTS.values() if q in d["title"].lower() or q in d["content"].lower()]
            json_response(self, 200, {"total": len(results), "items": results})
            return

        json_response(self, 404, {"error": "Endpoint introuvable"})


def main():
    server = HTTPServer(("localhost", 8000), APIHandler)
    print("Serveur API TP6 lance sur http://localhost:8000")
    print("CTRL+C pour arreter")
    server.serve_forever()


if __name__ == "__main__":
    main()
