from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import urlparse, parse_qs
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8000

documents = {}
next_id = 1
VALID_TOKEN = "tp-token-123"


def json_response(handler, status_code, data):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def html_response(handler, html):
    body = html.encode("utf-8")
    handler.send_response(200)
    handler.send_header("Content-Type", "text/html; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def read_json_body(handler):
    length = int(handler.headers.get("Content-Length", 0))
    if length == 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    return json.loads(raw)


def read_form_body(handler):
    length = int(handler.headers.get("Content-Length", 0))
    raw = handler.rfile.read(length).decode("utf-8")
    data = parse_qs(raw)
    return {k: v[0] for k, v in data.items()}


def is_authorized(handler):
    auth = handler.headers.get("Authorization", "")
    return auth == f"Bearer {VALID_TOKEN}"


class MyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        global documents

        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/":
            html = """
            <html>
            <head>
                <meta charset="utf-8">
                <title>TP API</title>
            </head>
            <body style="font-family: Arial; padding: 20px;">
                <h1>TP Gestion Documentaire</h1>
                <p>Serveur actif.</p>
                <ul>
                    <li><a href="/form">Créer un document</a></li>
                    <li><a href="/docs">Voir les documents</a></li>
                </ul>
            </body>
            </html>
            """
            return html_response(self, html)

        if path == "/form":
            html = """
            <html>
            <head>
                <meta charset="utf-8">
                <title>Créer document</title>
            </head>
            <body style="font-family: Arial; padding: 20px;">
                <h2>Créer un document</h2>
                <form method="POST" action="/form">
                    <label>Titre :</label><br>
                    <input type="text" name="title" style="width:300px;"><br><br>

                    <label>Contenu :</label><br>
                    <textarea name="content" rows="6" cols="50"></textarea><br><br>

                    <label>Tags (séparés par des virgules) :</label><br>
                    <input type="text" name="tags" style="width:300px;"><br><br>

                    <button type="submit">Créer</button>
                </form>
                <br>
                <a href="/docs">Voir les documents</a>
            </body>
            </html>
            """
            return html_response(self, html)

        if path == "/docs":
            html = """
            <html>
            <head>
                <meta charset="utf-8">
                <title>Documents</title>
            </head>
            <body style="font-family: Arial; padding: 20px;">
                <h2>Liste des documents</h2>
            """
            if not documents:
                html += "<p>Aucun document.</p>"
            else:
                for doc in documents.values():
                    html += f"""
                    <div style="border:1px solid #ccc; padding:10px; margin-bottom:10px;">
                        <p><strong>ID :</strong> {doc['id']}</p>
                        <p><strong>Titre :</strong> {doc['title']}</p>
                        <p><strong>Contenu :</strong> {doc['content']}</p>
                        <p><strong>Tags :</strong> {', '.join(doc['tags'])}</p>
                        <p><strong>Date :</strong> {doc['created_at']}</p>
                    </div>
                    """
            html += '<a href="/form">Créer un autre document</a></body></html>'
            return html_response(self, html)

        if path == "/api/v1/documents":
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})
            items = list(documents.values())
            return json_response(self, 200, {"items": items, "total": len(items)})

        if path.startswith("/api/v1/documents/"):
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})
            try:
                doc_id = int(path.split("/")[-1])
            except ValueError:
                return json_response(self, 400, {"error": "ID invalide"})
            doc = documents.get(doc_id)
            if not doc:
                return json_response(self, 404, {"error": "Document introuvable"})
            return json_response(self, 200, doc)

        if path == "/api/v1/search":
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})
            q = query.get("q", [""])[0].lower().strip()
            results = []
            for doc in documents.values():
                if q in doc["title"].lower() or q in doc["content"].lower():
                    results.append(doc)
            return json_response(self, 200, {"query": q, "items": results, "total": len(results)})

        return json_response(self, 404, {"error": "Route non trouvée"})

    def do_POST(self):
        global documents, next_id

        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/form":
            data = read_form_body(self)
            title = data.get("title", "").strip()
            content = data.get("content", "").strip()
            tags_text = data.get("tags", "").strip()
            tags = [t.strip() for t in tags_text.split(",") if t.strip()]

            if not title or not content:
                return html_response(self, """
                <html><body style="font-family: Arial; padding: 20px;">
                <p>Titre et contenu obligatoires.</p>
                <a href="/form">Retour</a>
                </body></html>
                """)

            doc = {
                "id": next_id,
                "title": title,
                "content": content,
                "tags": tags,
                "created_at": datetime.now().isoformat()
            }
            documents[next_id] = doc
            next_id += 1

            return html_response(self, f"""
            <html><body style="font-family: Arial; padding: 20px;">
            <h2>Document créé avec succès</h2>
            <p><strong>ID :</strong> {doc['id']}</p>
            <p><strong>Titre :</strong> {doc['title']}</p>
            <a href="/docs">Voir les documents</a><br><br>
            <a href="/form">Créer un autre document</a>
            </body></html>
            """)

        if path == "/api/v1/auth/login":
            try:
                data = read_json_body(self)
            except Exception:
                return json_response(self, 400, {"error": "JSON invalide"})

            username = data.get("username")
            password = data.get("password")

            if username == "admin" and password == "admin123":
                return json_response(self, 200, {
                    "token": VALID_TOKEN,
                    "expires_at": "2026-12-31T23:59:59"
                })

            return json_response(self, 401, {"error": "Identifiants invalides"})

        if path == "/api/v1/auth/verify":
            try:
                data = read_json_body(self)
            except Exception:
                return json_response(self, 400, {"error": "JSON invalide"})

            token = data.get("token")
            if token == VALID_TOKEN:
                return json_response(self, 200, {
                    "valid": True,
                    "user_id": "1",
                    "role": "admin"
                })

            return json_response(self, 401, {"valid": False, "error": "Token invalide"})

        if path == "/api/v1/auth/logout":
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})
            return json_response(self, 200, {"message": "Logged out"})

        if path == "/api/v1/documents":
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})

            try:
                data = read_json_body(self)
            except Exception:
                return json_response(self, 400, {"error": "JSON invalide"})

            title = data.get("title", "").strip()
            content = data.get("content", "").strip()
            tags = data.get("tags", [])

            if not title or not content:
                return json_response(self, 400, {"error": "title et content sont obligatoires"})

            doc = {
                "id": next_id,
                "title": title,
                "content": content,
                "tags": tags,
                "created_at": datetime.now().isoformat()
            }
            documents[next_id] = doc
            next_id += 1

            return json_response(self, 201, doc)

        return json_response(self, 404, {"error": "Route non trouvée"})

    def do_PUT(self):
        global documents

        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/v1/documents/"):
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})

            try:
                doc_id = int(path.split("/")[-1])
            except ValueError:
                return json_response(self, 400, {"error": "ID invalide"})

            if doc_id not in documents:
                return json_response(self, 404, {"error": "Document introuvable"})

            try:
                data = read_json_body(self)
            except Exception:
                return json_response(self, 400, {"error": "JSON invalide"})

            title = data.get("title", "").strip()
            content = data.get("content", "").strip()
            tags = data.get("tags", [])

            if not title or not content:
                return json_response(self, 400, {"error": "title et content sont obligatoires"})

            documents[doc_id]["title"] = title
            documents[doc_id]["content"] = content
            documents[doc_id]["tags"] = tags
            documents[doc_id]["updated_at"] = datetime.now().isoformat()

            return json_response(self, 200, documents[doc_id])

        return json_response(self, 404, {"error": "Route non trouvée"})

    def do_DELETE(self):
        global documents

        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/v1/documents/"):
            if not is_authorized(self):
                return json_response(self, 401, {"error": "Unauthorized"})

            try:
                doc_id = int(path.split("/")[-1])
            except ValueError:
                return json_response(self, 400, {"error": "ID invalide"})

            if doc_id not in documents:
                return json_response(self, 404, {"error": "Document introuvable"})

            del documents[doc_id]
            self.send_response(204)
            self.end_headers()
            return

        return json_response(self, 404, {"error": "Route non trouvée"})


if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), MyHandler)
    print(f"Serveur lancé sur http://{HOST}:{PORT}")
    server.serve_forever()