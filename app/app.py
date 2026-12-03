from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import socket

APP_VERSION = "1.1.0"
PORT = 80


def get_health_payload():
    return {
        "status": "healthy",
        "version": APP_VERSION,
        "host": socket.gethostname(),
    }


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(get_health_payload()).encode("utf-8"))
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        html = f"<h1>SOC-Protected Web App v{APP_VERSION}</h1><p>Host: {socket.gethostname()}</p>"
        self.wfile.write(html.encode("utf-8"))


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", PORT), AppHandler).serve_forever()
