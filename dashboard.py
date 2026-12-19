
#!/usr/bin/env python3

import json
import os
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HOST = os.getenv("DASHBOARD_HOST", "127.0.0.1")
PORT = int(os.getenv("DASHBOARD_PORT", "8082"))

BASE_DIR = Path(__file__).resolve().parent
EVENT_FILE = BASE_DIR / "logs" / "events.json"

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Honeypot Dashboard</title>
<style>
body {
    font-family: Arial, sans-serif;
    background: #101827;
    color: #e5e7eb;
    margin: 0;
    padding: 25px;
}
h1 { color: #60a5fa; }
.subtitle { color: #9ca3af; }
.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 15px;
    margin: 25px 0;
}
.card {
    background: #1f2937;
    padding: 20px;
    border-radius: 8px;
}
.number {
    font-size: 28px;
    color: #60a5fa;
    font-weight: bold;
}
table {
    width: 100%;
    border-collapse: collapse;
    background: #1f2937;
    margin-top: 15px;
}
th, td {
    padding: 11px;
    text-align: left;
    border-bottom: 1px solid #374151;
    word-break: break-word;
}
th { color: #60a5fa; }
section { margin-top: 30px; }
@media(max-width: 650px) {
    body { padding: 12px; }
    table { font-size: 12px; }
}
</style>
</head>
<body>
<h1>HTTP Honeypot Dashboard</h1>
<p class="subtitle">Live request monitoring</p>

<div class="cards">
    <div class="card">Total Requests
        <div class="number" id="total">0</div>
    </div>
    <div class="card">Unique Visitors
        <div class="number" id="visitors">0</div>
    </div>
    <div class="card">GET Requests
        <div class="number" id="gets">0</div>
    </div>
    <div class="card">POST Requests
        <div class="number" id="posts">0</div>
    </div>
</div>

<section>
<h2>Top Requested Paths</h2>
<table>
<thead><tr><th>Path</th><th>Requests</th></tr></thead>
<tbody id="paths"></tbody>
</table>
</section>

<section>
<h2>Recent Events</h2>
<table>
<thead>
<tr>
<th>Time</th>
<th>Source IP</th>
<th>Method</th>
<th>Path</th>
<th>User-Agent</th>
</tr>
</thead>
<tbody id="events"></tbody>
</table>
</section>

<script>
function cell(value) {
    const td = document.createElement("td");
    td.textContent = value ?? "";
    return td;
}

async function refresh() {
    try {
        const response = await fetch("/api/events", {
            cache: "no-store"
        });

        if (!response.ok) throw new Error("API request failed");

        const data = await response.json();

        document.getElementById("total").textContent = data.total;
        document.getElementById("visitors").textContent =
            data.unique_visitors;
        document.getElementById("gets").textContent = data.gets;
        document.getElementById("posts").textContent = data.posts;

        const paths = document.getElementById("paths");
        paths.replaceChildren();

        data.top_paths.forEach(item => {
            const tr = document.createElement("tr");
            tr.append(cell(item.path), cell(item.count));
            paths.appendChild(tr);
        });

        const events = document.getElementById("events");
        events.replaceChildren();

        data.recent_events.forEach(event => {
            const tr = document.createElement("tr");
            tr.append(
                cell(event.timestamp),
                cell(event.source_ip),
                cell(event.method),
                cell(event.path),
                cell(event.user_agent)
            );
            events.appendChild(tr);
        });

    } catch (error) {
        console.error("Dashboard refresh failed:", error);
    }
}

refresh();
setInterval(refresh, 3000);
</script>
</body>
</html>
"""


def load_events():
    events = []

    if not EVENT_FILE.exists():
        return events

    with EVENT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    return events


def get_statistics():
    events = load_events()

    visitors = {
        event.get("source_ip", "Unknown")
        for event in events
    }

    methods = Counter(
        event.get("method", "Unknown")
        for event in events
    )

    paths = Counter(
        event.get("path", "/")
        for event in events
    )

    return {
        "total": len(events),
        "unique_visitors": len(visitors),
        "gets": methods.get("GET", 0),
        "posts": methods.get("POST", 0),
        "top_paths": [
            {"path": path, "count": count}
            for path, count in paths.most_common(10)
        ],
        "recent_events": events[-50:][::-1]
    }


class DashboardHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            body = HTML_PAGE.encode("utf-8")
            content_type = "text/html; charset=utf-8"

        elif path == "/api/events":
            body = json.dumps(get_statistics()).encode("utf-8")
            content_type = "application/json"

        else:
            self.send_error(404, "Page not found")
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), DashboardHandler)

    print(f"Dashboard running on {HOST}:{PORT}")
    print(f"Reading events from: {EVENT_FILE}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()
