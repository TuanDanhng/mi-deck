"""Private Mi 9T Deck: run in Termux and access via localhost or SSH."""
import json
import os
import shutil
import socket
import subprocess
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PORT = int(os.environ.get("PORT", "8765"))
HERE = Path(__file__).resolve().parent
def load_config():
    try:
        config = json.loads((HERE / 'config.local.json').read_text())
    except FileNotFoundError:
        config = {'services': {'SSH': 8022}, 'shortcuts': []}
    services, links = config['services'], config['shortcuts']
    if not isinstance(services, dict) or len(services) > 12 or any(type(p) is not int or not 1 <= p <= 65535 for p in services.values()):
        raise ValueError('Configure up to 12 local TCP services with valid ports.')
    if not isinstance(links, list) or any(not isinstance(link, dict) or not isinstance(link.get('name'), str)
        or not isinstance(link.get('url'), str) or not link['url'].startswith(('https://', 'http://')) for link in links):
        raise ValueError('Shortcuts require a name and an HTTP(S) URL.')
    return services, links


SERVICES, SHORTCUTS = load_config()


def up(port):
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=0.25):
            return True
    except OSError:
        return False


def status():
    try:
        battery = json.loads(subprocess.check_output(['termux-battery-status'], timeout=6))
    except (OSError, subprocess.SubprocessError, ValueError):
        battery = {}
    if not isinstance(battery, dict):
        battery = {}
    try:
        ram = {k: int(v.split()[0]) for k, v in (line.split(':', 1) for line in Path('/proc/meminfo').read_text().splitlines()) if k in ('MemAvailable', 'MemTotal')}
    except (OSError, ValueError, IndexError):
        ram = {}
    try:
        uptime = int(time.clock_gettime(time.CLOCK_BOOTTIME))
    except (AttributeError, OSError):
        uptime = None
    disk = shutil.disk_usage(HERE)
    return {**{k: battery.get(k) for k in ('percentage', 'temperature', 'status')},
            'free_gib': round(disk.free / 2**30, 1), 'total_gib': round(disk.total / 2**30, 1),
            'ram_free_gib': round(ram['MemAvailable'] / 2**20, 1) if 'MemAvailable' in ram else None,
            'ram_total_gib': round(ram['MemTotal'] / 2**20, 1) if 'MemTotal' in ram else None,
            'uptime_s': uptime, 'shortcuts': SHORTCUTS, 'services': [{'name': name, 'up': up(port)} for name, port in SERVICES.items()]}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # No CORS, commands, or network bind: access is local or over an authenticated SSH tunnel.
        port = self.server.server_port
        if self.headers.get('Host') not in (f'127.0.0.1:{port}', f'localhost:{port}'):
            self.send_error(403)
            return
        if self.path == '/status':
            body, kind = json.dumps(status()).encode(), 'application/json'
        elif self.path == '/':
            body, kind = (HERE / 'server_deck.html').read_bytes(), 'text/html; charset=utf-8'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    HTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
