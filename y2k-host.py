#!/usr/bin/env python3
"""Safe Y2K-themed local simulation dashboard. No scanning or real payloads."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import random
import time

HOST = "0.0.0.0"                 # Listen on all server interfaces
PORT = 8000
PUBLIC_URL = "http://50.246.68.77:8000"

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Y2K Simulation Console</title>
<style>
body{margin:0;background:#080d18;color:#d8f7ff;font:15px system-ui}
main{max-width:900px;margin:36px auto;padding:20px}
h1{color:#61f5d5;letter-spacing:2px}.panel{background:#111c2d;border:1px solid #24536a;border-radius:12px;padding:18px;margin:14px 0}
button{background:#123e50;color:#d8f7ff;border:1px solid #49d9c6;border-radius:8px;padding:10px 16px;margin:4px;cursor:pointer}
#status{color:#61f5d5;font-weight:bold}pre{white-space:pre-wrap;max-height:300px;overflow:auto}
small{color:#9ab6c8}
</style></head><body><main>
<h1>Y2K // SIMULATION CONSOLE</h1>
<p>Safe local demonstration — synthetic telemetry only.</p>
<div class="panel"><div>STATUS: <span id="status">STOPPED</span></div><p id="clock">Waiting for simulation…</p>
<button onclick="act('/start')">Activate simulation</button><button onclick="act('/stop')">Stop</button><button onclick="act('/reset')">Reset</button></div>
<div class="panel"><h3>Simulation telemetry</h3><pre id="events">No events yet.</pre></div>
<small>Public URL configured as http://50.246.68.77:8000. Ensure firewall/NAT rules and authentication/TLS before public exposure.</small>
</main><script>
async function act(path){const r=await fetch(path,{method:'POST'});await refresh()}
async function refresh(){try{const d=await(await fetch('/state')).json();document.querySelector('#status').textContent=d.running?'ACTIVE':'STOPPED';document.querySelector('#clock').textContent='Elapsed: '+d.elapsed+'s';document.querySelector('#events').textContent=d.events.join('\\n')||'No events yet.'}catch(e){document.querySelector('#status').textContent='CONNECTION ERROR'}}
setInterval(refresh,1500);refresh();
</script></body></html>"""

started_at = None
events = []

class Handler(BaseHTTPRequestHandler):
    def send_body(self, status, body, content_type="text/html; charset=utf-8"):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send_body(200, PAGE)
        elif self.path == "/state":
            running = started_at is not None
            elapsed = int(time.time() - started_at) if running else 0
            self.send_body(200, json.dumps({"running": running, "elapsed": elapsed,
                                            "events": events[-30:]}),
                           "application/json; charset=utf-8")
        else:
            self.send_body(404, "Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        global started_at, events
        if self.path == "/start":
            if started_at is None:
                started_at = time.time()
                events.append("Simulation activated — synthetic telemetry started.")
                events.append("No external hosts are contacted.")
        elif self.path == "/stop":
            if started_at is not None:
                events.append("Simulation stopped.")
            started_at = None
        elif self.path == "/reset":
            started_at = None
            events = []
        else:
            self.send_body(404, "Not found", "text/plain; charset=utf-8")
            return
        self.send_body(200, json.dumps({"ok": True}), "application/json; charset=utf-8")

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("Y2K simulation dashboard listening on %s:%d" % (HOST, PORT))
    print("Configured access URL: " + PUBLIC_URL)
    print("Press Ctrl+C to stop. Do not expose publicly without authentication and TLS.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping dashboard.")
    finally:
        server.server_close()
