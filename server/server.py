


PY icon
public_server
import http.server
import os
import socket
import socketserver
import sys
import time

HOST = "0.0.0.0"
START_PORT = int(os.environ.get("PORT", "8080"))
MAX_PORT_TRIES = int(os.environ.get("MAX_PORT_TRIES", "20"))
SERVE_DIR = os.environ.get("SERVE_DIR", os.getcwd())


class QuietPublicHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SERVE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def log_message(self, format, *args):
        client_ip = self.client_address[0]
        sys.stdout.write(f"[{self.log_date_time_string()}] {client_ip} - {format % args}\n")
        sys.stdout.flush()


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def ensure_starter_page(directory: str) -> None:
    os.makedirs(directory, exist_ok=True)
    index_path = os.path.join(directory, "index.html")
    if not os.path.exists(index_path):
        with open(index_path, "w", encoding="utf-8") as f:
            f.write("""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Public Server Running</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      max-width: 680px;
      margin: 4rem auto;
      padding: 0 1.5rem;
      line-height: 1.6;
      color: #1e293b;
      background: #f8fafc;
    }
    .card {
      background: #ffffff;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      padding: 2rem;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
    }
    code {
      background: #f1f5f9;
      padding: 0.15rem 0.4rem;
      border-radius: 4px;
      font-size: 0.9em;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>Public Server is Running</h1>
    <p>This page is being served from <code>SERVE_DIR</code>. Place your HTML, CSS, JS, or static files into the directory and refresh.</p>
  </div>
</body>
</html>
""")


def bind_available_server(host: str, start_port: int, max_tries: int) -> ReusableTCPServer:
    last_error = None
    for offset in range(max_tries):
        port = start_port + offset
        try:
            server = ReusableTCPServer((host, port), QuietPublicHandler)
            return server
        except OSError as exc:
            last_error = exc
            if exc.errno in (socket.EADDRINUSE, 98, 10048):
                print(f"[INFO] Port {port} is busy, trying {port + 1}...")
                continue
            raise
    raise RuntimeError(
        f"Could not bind to any port in {start_port}..{start_port + max_tries - 1}: {last_error}"
    )


def run_supervisor() -> None:
    ensure_starter_page(SERVE_DIR)
    restart_delay = 1.0

    while True:
        httpd = None
        try:
            httpd = bind_available_server(HOST, START_PORT, MAX_PORT_TRIES)
            actual_port = httpd.server_address[1]
            print(f"[OK] http.server.TCPServer running on http://{HOST}:{actual_port} (dir: {SERVE_DIR})")
            restart_delay = 1.0
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[STOP] Shutting down server...")
            if httpd is not None:
                httpd.server_close()
            break
        except Exception as exc:
            print(f"[ERROR] Server stopped unexpectedly: {exc}")
            if httpd is not None:
                try:
                    httpd.server_close()
                except Exception:
                    pass
            print(f"[AUTO-RESTART] Retrying in {restart_delay:.1f}s...")
            time.sleep(restart_delay)
            restart_delay = min(restart_delay * 1.5, 10.0)


if __name__ == "__main__":
    run_supervisor()
Analyzing
