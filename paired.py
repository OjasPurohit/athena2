"""Two-laptop classroom demo. Only synthetic records enter the detector."""
import json
import secrets
import socket
import threading
import webbrowser
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from ml.anomaly_detector import AthenaSessionPipeline

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dashboard/dist"
KEY = "/" + secrets.token_hex(5)
MODES = {"normal": "Benign session", "burst": "Brute-force", "spray": "Credential spray", "wave": "DDoS replay"}
lock = threading.Lock()
pipeline = AthenaSessionPipeline(None)
snapshot = dict(label="Waiting for laptop 2", stats={}, feed=[], sessions=[], alerts=[])


def record(mode):
    now = datetime.now(timezone.utc)
    batch = []
    for i in range(6 if mode == "wave" else 1):
        sid = secrets.token_hex(5)
        def add(sec, kind, **fields):
            stamp = now + timedelta(seconds=sec-20, milliseconds=-i*50)
            batch.append(dict(session=sid, timestamp=stamp.isoformat(), src_ip=f"192.0.2.{10+i}",
                              eventid="cowrie."+kind, **fields))
        add(0, "session.connect")
        if mode == "normal":
            add(1, "login.success", username="demo")
            for t, cmd in enumerate(["pwd", "date", "ls", "whoami"], 1):
                add(t*4, "command.input", input=cmd, message="CMD: "+cmd)
        else:
            for n in range(4 if mode == "spray" else 6):
                add(1+n*3, "login.failed", username=f"user{n}" if mode == "spray" else "demo")
        add(20, "session.closed")
    docs = [pipeline.score_session(d) for d in pipeline.aggregate_sessions(batch).values()]
    sessions = (docs + snapshot["sessions"])[:60]
    alerts = [s for s in sessions if s["is_anomaly"]]
    feed = sorted(batch, key=lambda e:e["timestamp"], reverse=True) + snapshot["feed"]
    stats = dict(total_sessions=len(sessions), total_alerts=len(alerts), active_alerts=len(alerts),
                 total_raw_events=snapshot["stats"].get("total_raw_events",0)+len(batch),
                 latest_anomaly_score=docs[0]["anomaly_score"], max_anomaly_score=max(s["anomaly_score"] for s in sessions))
    snapshot.update(label=f'{MODES[mode]} / {len(docs)} new sessions / {docs[0]["session_id"]}',
                    feed=feed[:120], sessions=sessions, alerts=alerts, stats=stats)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == KEY:
            return self.reply((ROOT/"controller.html").read_bytes(), "text/html; charset=utf-8")
        if self.client_address[0] == "127.0.0.1":
            if self.path == "/snapshot":
                with lock:
                    data = json.dumps(snapshot, default=float).encode()
                return self.reply(data, "application/json")
            if self.path == "/soc":
                return self.reply((DIST/"index.html").read_bytes(), "text/html; charset=utf-8")
            for file in (DIST/"assets").iterdir():
                if self.path == "/assets/"+file.name and file.suffix in (".css",".js"):
                    return self.reply(file.read_bytes(), "text/css" if file.suffix==".css" else "text/javascript")
        self.send_error(404)

    def do_POST(self):
        prefix, _, mode = self.path.rpartition("/")
        if prefix != KEY or mode not in MODES or self.headers.get("X-Demo") != "1":
            return self.send_error(403)
        with lock:
            record(mode)
            label = snapshot["label"]
        self.reply(label.encode(), "text/plain")


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8787), Handler) as server:
        print("SOC dashboard: http://127.0.0.1:8787/soc")
        for ip in sorted(set(socket.gethostbyname_ex(socket.gethostname())[2]+["127.0.0.1"])):
            print("Controller:", f"http://{ip}:8787{KEY}")
        print("Use the Wi-Fi IPv4 address on laptop 2. Ctrl+C stops the demo.", flush=True)
        webbrowser.open("http://127.0.0.1:8787/soc")
        server.serve_forever()
