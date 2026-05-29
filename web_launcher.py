"""
Simple local web launcher: serves the `web/` folder and exposes a POST /run-level
endpoint that spawns the local Python game in a new console window.

Usage:
    python web_launcher.py

Then open: http://localhost:8000/web/index.html
"""
import http.server
import socketserver
import json
import subprocess
import sys
import os
from urllib.parse import urlparse

ROOT = os.path.dirname(__file__)
PORT = 8000

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/run-level':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body.decode('utf-8'))
                level = int(data.get('level', 1))
            except Exception:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'Invalid JSON')
                return

            # Build command to run the game with the selected start level
            python_exe = sys.executable
            game_script = os.path.join(ROOT, 'snakeGame', 'main.py')
            cmd = [python_exe, game_script, '--start-level', str(level)]

            try:
                # On Windows create new console so game window appears
                if os.name == 'nt':
                    creationflags = subprocess.CREATE_NEW_CONSOLE
                    subprocess.Popen(cmd, cwd=ROOT, creationflags=creationflags)
                else:
                    # On Unix, detach from server
                    subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode('utf-8'))
                return

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'launched', 'level': level}).encode('utf-8'))
        else:
            super().do_POST()

if __name__ == '__main__':
    os.chdir(ROOT)
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"Serving at http://localhost:{PORT}/web/index.html")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\nStopping server...')
            httpd.server_close()
