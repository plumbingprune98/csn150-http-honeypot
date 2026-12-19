
#!/usr/bin/env python3

import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HOST = os.getenv("HONEYPOT_HOST", "127.0.0.1")
PORT = int(os.getenv("HONEYPOT_PORT", "8081"))

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
EVENT_FILE = LOG_DIR / "events.json"

LOG_DIR.mkdir(exist_ok=True)

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Employee Portal</title>
<style>
body {
    font-family: Arial, sans-serif;
    background: #eef2f7;
    margin: 0;
    padding: 40px 15px;
}
.container {
    max-width: 420px;
    margin: auto;
    background: white;
    padding: 30px;
    border-radius: 10px;
    box-shadow: 0 4px 15px rgba(0,0,0,.1);
}
h1 { text-align: center; color: #24364b; }
p { text-align: center; color: #667085; }
label { display: block; margin-top: 18px; }
input {
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    margin-top: 7px;
    border: 1px solid #ccd3dc;
    border-radius: 5px;
}
button {
    width: 100%;
    padding: 12px;
    margin-top: 22px;
    background: #2457a7;
    color: white;
    border: 0;
    border-radius: 5px;
}
footer {
    margin-top: 25px;
    text-align: center;
    color: #98a2b3;
    font-size: 12px;
}
</style>
</head>
<body>
<div class="container">
    <h1>Employee Portal</h1>
    <p>Company account access</p>
    <form method="POST" action="/login">
        <label>Username</label>
        <input type="text" name="username"
               placeholder="Enter username" disabled>
        <label>Password</label>
        <input type="password" name="password"
               placeholder="Enter password" disabled>
        <button type="button" disabled>Sign In</button>
    </form>
    <footer>Employee Services Portal</footer>
</div>
</body>
</html>
"""


def record_event(handler, method):
    event = {
        "timestamp": datetime.now(timezone.utc).astimezone().isoformat(),
        "source_ip": handler.client_address[0],
        "source_port": handler.client_address[1],
        "method": method,
        "path": urlparse(handler.path).path,
        "user_agent": handler.headers.get("User-Agent", "Unknown")
    }

    with EVENT_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    print(
        f"[{event['timestamp']}] "
        f"{event['source_ip']} {method} {event['path']}"
    )


class HoneypotHandler(BaseHTTPRequestHandler):

    def send_page(self):
        body = HTML_PAGE.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        record_event(self, "GET")

        if urlparse(self.path).path == "/":
            self.send_page()
        else:
            self.send_error(404, "Page not found")

    def do_POST(self):
        # Record request metadata only.
        # Never read or store the submitted request body.
        record_event(self, "POST")

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Request recorded.")

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), HoneypotHandler)

    print(f"Honeypot listening on {HOST}:{PORT}")
    print(f"Event log: {EVENT_FILE}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nHoneypot stopped.")
    finally:
        server.server_close()
