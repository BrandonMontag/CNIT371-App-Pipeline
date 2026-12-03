from http.server import BaseHTTPRequestHandler, HTTPServer
import datetime
import json
import os
import socket
import time

APP_VERSION = "2.0.0"
PORT = 80
START_TIME = time.time()

# In-memory audit log of visitors & "honeypot" clicks
ACCESS_LOG = []
DEGRADED_MODE = False


def get_health_payload():
    return {
        "status": "degraded" if DEGRADED_MODE else "healthy",
        "version": APP_VERSION,
        "host": socket.gethostname(),
        "uptime_seconds": round(time.time() - START_TIME, 1),
    }


def record_event(client_ip, path, user_agent, note):
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S UTC")
    ACCESS_LOG.insert(
        0,
        {
            "time": timestamp,
            "ip": client_ip,
            "path": path,
            "ua": (user_agent or "Unknown")[:48],
            "note": note,
        },
    )
    del ACCESS_LOG[12:]


class HoneypotSocHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Keep stdout clean
        pass

    def do_GET(self):
        global DEGRADED_MODE
        client_ip = self.headers.get("X-Forwarded-For", self.client_address[0])
        user_agent = self.headers.get("User-Agent", "Unknown")

        if self.path == "/health":
            payload = get_health_payload()
            code = 503 if DEGRADED_MODE else 200
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload, indent=2).encode("utf-8"))
            return

        if self.path == "/api/logs":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(ACCESS_LOG).encode("utf-8"))
            return

        if self.path == "/bait/nuclear-launch-codes":
            record_event(
                client_ip,
                self.path,
                user_agent,
                "🚨 BAIT CLICKED: Tried to download nuclear_codes.pdf",
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "message": "Nice try! GuardDuty & VPC Flow Logs just took a polaroid of your IP.",
                        "your_ip": client_ip,
                        "threat_score": "9001 / 100",
                    }
                ).encode("utf-8")
            )
            return

        if self.path == "/bait/toggle-health":
            DEGRADED_MODE = not DEGRADED_MODE
            state = "DEGRADED (503)" if DEGRADED_MODE else "HEALTHY (200)"
            record_event(client_ip, self.path, user_agent, f"⚠️ Health toggled to {state}")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(get_health_payload()).encode("utf-8"))
            return

        record_event(client_ip, self.path, user_agent, "👀 Recon / Page View")
        hostname = socket.gethostname()
        private_ip = socket.gethostbyname(hostname)
        uptime = round(time.time() - START_TIME, 1)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Totally Not A Honeypot | CNIT 371 SOC Target</title>
  <style>
    :root {{
      --bg: #090d16;
      --panel: #111827;
      --panel-alt: #161f33;
      --border: #1f2937;
      --text: #f3f4f6;
      --muted: #9ca3af;
      --green: #10b981;
      --cyan: #38bdf8;
      --amber: #f59e0b;
      --red: #ef4444;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top right, #132238, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
      padding: 32px 20px;
    }}
    .container {{ max-width: 960px; margin: 0 auto; }}
    header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 28px;
    }}
    .title-group h1 {{
      font-size: 1.75rem;
      letter-spacing: -0.02em;
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .subtitle {{ color: var(--muted); font-size: 0.95rem; margin-top: 4px; }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(16, 185, 129, 0.12);
      border: 1px solid rgba(16, 185, 129, 0.4);
      color: var(--green);
      padding: 8px 14px;
      border-radius: 999px;
      font-weight: 600;
      font-size: 0.85rem;
    }}
    .dot {{
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 10px var(--green);
      animation: pulse 1.8s infinite;
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(1.25); }}
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .stat-card {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }}
    .stat-label {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; }}
    .stat-value {{ font-size: 1.25rem; font-weight: 700; margin-top: 6px; color: var(--cyan); font-family: monospace; }}
    .main-grid {{
      display: grid;
      grid-template-columns: 1fr 1.35fr;
      gap: 20px;
    }}
    @media (max-width: 760px) {{ .main-grid {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 22px;
    }}
    .card h2 {{ font-size: 1.1rem; margin-bottom: 8px; }}
    .card p {{ color: var(--muted); font-size: 0.9rem; line-height: 1.5; margin-bottom: 16px; }}
    .btn {{
      display: block;
      width: 100%;
      padding: 12px 16px;
      border-radius: 8px;
      border: none;
      font-weight: 600;
      font-size: 0.9rem;
      cursor: pointer;
      margin-bottom: 10px;
      transition: transform 0.1s ease, opacity 0.15s ease;
      text-align: left;
    }}
    .btn:hover {{ opacity: 0.92; transform: translateY(-1px); }}
    .btn-danger {{ background: rgba(239, 68, 68, 0.16); border: 1px solid rgba(239, 68, 68, 0.5); color: #fca5a5; }}
    .btn-warn {{ background: rgba(245, 158, 11, 0.15); border: 1px solid rgba(245, 158, 11, 0.45); color: #fcd34d; }}
    .btn-info {{ background: rgba(56, 189, 248, 0.14); border: 1px solid rgba(56, 189, 248, 0.4); color: #7dd3fc; }}
    .toast {{
      margin-top: 12px;
      padding: 12px;
      border-radius: 8px;
      background: var(--panel-alt);
      border-left: 4px solid var(--cyan);
      font-family: monospace;
      font-size: 0.82rem;
      color: #e2e8f0;
      display: none;
      white-space: pre-wrap;
    }}
    .log-list {{ display: flex; flex-direction: column; gap: 10px; max-height: 310px; overflow-y: auto; }}
    .log-item {{
      background: var(--panel-alt);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 0.82rem;
    }}
    .log-top {{ display: flex; justify-content: space-between; color: var(--cyan); font-family: monospace; margin-bottom: 4px; }}
    .log-note {{ color: var(--text); font-weight: 500; }}
    footer {{
      margin-top: 28px;
      text-align: center;
      color: var(--muted);
      font-size: 0.82rem;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="title-group">
        <h1>🛡️ Totally Not A Honeypot™</h1>
        <div class="subtitle">CNIT 371 Automated AWS SOC &amp; DevSecOps Target Node</div>
      </div>
      <div class="badge" id="statusBadge">
        <span class="dot" id="statusDot"></span>
        <span id="statusText">GUARDDUTY ARMED • v{APP_VERSION}</span>
      </div>
    </header>

    <div class="grid">
      <div class="stat-card">
        <div class="stat-label">App Release</div>
        <div class="stat-value">v{APP_VERSION} (CI/CD)</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">EC2 Hostname</div>
        <div class="stat-value">{hostname}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Private VPC IP</div>
        <div class="stat-value">{private_ip}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Your Source IP</div>
        <div class="stat-value">{client_ip}</div>
      </div>
    </div>

    <div class="main-grid">
      <div class="card">
        <h2>🎣 Interactive Threat Bait</h2>
        <p>
          Deployed automatically via <strong>CodePipeline → CodeBuild → CodeDeploy</strong>.
          If GuardDuty detects port scans, AWS Lambda swaps our Security Group to
          <code>quarantine-isolation-sg</code> and this page goes dark.
        </p>
        <button class="btn btn-danger" onclick="triggerBait('/bait/nuclear-launch-codes')">
          ☢️ Download root_passwords_2026.xlsx
        </button>
        <button class="btn btn-warn" onclick="triggerBait('/bait/toggle-health')">
          💥 Toggle /health 503 (Test Rollback)
        </button>
        <button class="btn btn-info" onclick="triggerBait('/health')">
          🩺 Inspect Live /health JSON
        </button>
        <div class="toast" id="toastBox"></div>
      </div>

      <div class="card">
        <h2>📡 Live Telemetry &amp; Skiddie Feed</h2>
        <p>Recent HTTP requests captured on port 80 before VPC Flow Logs ship to S3 &amp; Athena:</p>
        <div class="log-list" id="logList"></div>
      </div>
    </div>

    <footer>
      Provisioned via Terraform • Monitored by Amazon GuardDuty, Athena &amp; QuickSight • Uptime: {uptime}s
    </footer>
  </div>

  <script>
    async function triggerBait(endpoint) {{
      const res = await fetch(endpoint);
      const data = await res.json();
      const box = document.getElementById('toastBox');
      box.style.display = 'block';
      box.textContent = JSON.stringify(data, null, 2);

      if (endpoint === '/bait/toggle-health') {{
        const degraded = data.status === 'degraded';
        document.getElementById('statusText').textContent = degraded
          ? 'DEGRADED (503) • ROLLBACK READY'
          : 'GUARDDUTY ARMED • v{APP_VERSION}';
        document.getElementById('statusDot').style.background = degraded ? '#ef4444' : '#10b981';
        document.getElementById('statusBadge').style.color = degraded ? '#fca5a5' : '#10b981';
      }}
      refreshLogs();
    }}

    async function refreshLogs() {{
      const res = await fetch('/api/logs');
      const logs = await res.json();
      const container = document.getElementById('logList');
      container.innerHTML = logs.map(item => `
        <div class="log-item">
          <div class="log-top">
            <span>${{item.ip}} → ${{item.path}}</span>
            <span>${{item.time}}</span>
          </div>
          <div class="log-note">${{item.note}}</div>
        </div>
      `).join('');
    }}

    refreshLogs();
    setInterval(refreshLogs, 4000);
  </script>
</body>
</html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), HoneypotSocHandler)
    print(f"Serving Totally Not A Honeypot v{APP_VERSION} on port {PORT}...")
    server.serve_forever()
