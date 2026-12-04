import http.server
import socketserver
import os
import sys

# Bind to 0.0.0.0 so the server listens on all available network interfaces
# (required when exposing via port forwarding, reverse proxy, cloud VM, or tunnel).
HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8080"))
SERVE_DIR = os.environ.get("SERVE_DIR", os.getcwd())


class QuietPublicHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SERVE_DIR, **kwargs)

    def end_headers(self):
        # Basic security & CORS headers suitable for a lightweight public server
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


def main():
    os.makedirs(SERVE_DIR, exist_ok=True)
    index_path = os.path.join(SERVE_DIR, "index.html")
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

    with ReusableTCPServer((HOST, PORT), QuietPublicHandler) as httpd:
        print(f"Serving '{SERVE_DIR}' publicly on http://{HOST}:{PORT} (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            httpd.server_close()


if __name__ == "__main__":
    main()
