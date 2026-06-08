import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).parent
HOST = "127.0.0.1"
PORT = 8000

items = []
next_id = 1


class CrudHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path).path

        if parsed_path == "/":
            self.send_file(BASE_DIR / "templates" / "index.html", "text/html")
        elif parsed_path == "/items":
            self.send_json(items)
        elif parsed_path.startswith("/static/"):
            self.serve_static(parsed_path)
        else:
            self.send_error(404, "Page not found")

    def do_POST(self):
        global next_id

        if self.path != "/items":
            self.send_error(404, "Page not found")
            return

        data = self.read_json()
        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        course = data.get("course", "").strip()

        if not name or not email or not course:
            self.send_json({"error": "Name, email, and course are required"}, 400)
            return

        item = {"id": next_id, "name": name, "email": email, "course": course}
        items.append(item)
        next_id += 1
        self.send_json(item, 201)

    def do_PUT(self):
        item_id = self.get_item_id()
        if item_id is None:
            self.send_error(404, "Page not found")
            return

        data = self.read_json()
        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        course = data.get("course", "").strip()

        if not name or not email or not course:
            self.send_json({"error": "Name, email, and course are required"}, 400)
            return

        for item in items:
            if item["id"] == item_id:
                item["name"] = name
                item["email"] = email
                item["course"] = course
                self.send_json(item)
                return

        self.send_json({"error": "Item not found"}, 404)

    def do_DELETE(self):
        item_id = self.get_item_id()
        if item_id is None:
            self.send_error(404, "Page not found")
            return

        for item in items:
            if item["id"] == item_id:
                items.remove(item)
                self.send_json({"message": "Item deleted"})
                return

        self.send_json({"error": "Item not found"}, 404)

    def get_item_id(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 2 and parts[0] == "items" and parts[1].isdigit():
            return int(parts[1])
        return None

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        body = self.rfile.read(length).decode("utf-8")
        return json.loads(body)

    def send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, content_type):
        if not path.exists():
            self.send_error(404, "File not found")
            return

        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_static(self, request_path):
        relative_path = request_path.lstrip("/")
        file_path = BASE_DIR / relative_path

        content_types = {
            ".css": "text/css",
            ".js": "application/javascript",
        }
        self.send_file(file_path, content_types.get(file_path.suffix, "text/plain"))


if __name__ == "__main__":
    print(f"Open this link in your browser: http://{HOST}:{PORT}")
    server = HTTPServer((HOST, PORT), CrudHandler)
    server.serve_forever()
