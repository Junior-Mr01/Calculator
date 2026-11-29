#!/usr/bin/env python3
"""Junior.Cal - standalone calculator using only the Python standard library."""

import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

HOST = "127.0.0.1"
ROOT = Path(__file__).resolve().parent


class CalculatorHandler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        encoded = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        path = unquote(self.path.split("?", 1)[0])
        if path in ("/", "/index.html"):
            file_path = ROOT / "templates" / "index.html"
            content_type = "text/html; charset=utf-8"
        elif path == "/static/style.css":
            file_path = ROOT / "static" / "style.css"
            content_type = "text/css; charset=utf-8"
        else:
            self.send_error(404)
            return
        try:
            self._send(200, file_path.read_bytes(), content_type)
        except OSError:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/calculate":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 4096:
                raise ValueError("Invalid request.")
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            from calculator_backend import calculate
            result = calculate(data.get("expression", ""))
            payload, status = {"success": True, "result": result}, 200
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            payload, status = {"success": False, "error": str(error)}, 400
        self._send(status, json.dumps(payload), "application/json; charset=utf-8")

    def log_message(self, _format, *_args):
        pass


def main():
    server = ThreadingHTTPServer((HOST, 0), CalculatorHandler)
    url = f"http://{HOST}:{server.server_address[1]}"
    print("Junior.Cal is running.")
    print(f"Open this address if the browser does not open: {url}")
    print("Press Ctrl+C in this terminal to close Junior.Cal.")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nJunior.Cal closed.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
