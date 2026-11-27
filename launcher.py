#!/usr/bin/env python3
"""GhostStrats Multi Tool: Linux Mint simple tool launcher.

Local HTTP UI bound to loopback. Tool processes run unprivileged as the desktop user.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import html
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import threading
import urllib.parse
import webbrowser

ROOT = Path(__file__).resolve().parent
BIN = ROOT / 'bin'
RES = ROOT / 'resources'
DATA = Path(os.environ.get('XDG_DATA_HOME', str(Path.home()/'.local'/'share'))) / 'ghoststrats-multi-tool'
DATA.mkdir(parents=True, exist_ok=True)
TOKEN = secrets.token_hex(24)
LOCK = threading.Lock()
PROCESSES = {}
URLS = {}
SERVER = None

# uConsole/Debian arm64 interim build:
# Native upstream binaries in this package are amd64-only. Keep local/web tools
# that run on Python/browser; mark native binaries unavailable until arm64
# source/builds exist.
TOOLS = [
 {'id':'osint', 'name':'GS OSINT', 'category':'Public-source research', 'kind':'web',
  'description':'Local research workbench with domain checks, image and email analysis, mapping and reports.'},
 {'id':'dark_web', 'name':'GS Dark Web', 'category':'Privacy research', 'kind':'web',
  'description':'Local guides and directory for Tor, Tails, OnionShare and privacy tools.'},
 {'id':'network_view', 'name':'GS Network View', 'category':'Linux diagnostics', 'kind':'linux',
  'description':'Local interface addresses, IP routes, NetworkManager device status and listening ports.'},
 {'id':'dsr', 'name':'GS DSR', 'category':'Wireless analysis', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
 {'id':'intel', 'name':'GS Intel', 'category':'Intelligence', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
 {'id':'spectrum_scanner', 'name':'GS Spectrum Scanner', 'category':'Wireless discovery', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
 {'id':'anti_censorship', 'name':'GS Anti-Censorship', 'category':'Privacy education', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
 {'id':'survival', 'name':'GS Survival', 'category':'Emergency preparedness', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
 {'id':'gs-local-chat', 'name':'GS Local Chat', 'category':'Local network messaging', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
 {'id':'crypto_lab', 'name':'GS Crypto Lab', 'category':'Cryptography', 'kind':'unavailable',
  'description':'Upstream Linux binary is amd64-only in this release; arm64/uConsole source build needed.'},
]
TOOL_IDS = {t['id']: t for t in TOOLS}
PAGES = {'osint':'GS_OSINT.html', 'dark_web':'gs_dark_web.html'}
LOCAL_URL = re.compile(r'https?://(?:127\.0\.0\.1|localhost):\d+[^\s<>"\']*')


def command(args, timeout=5):
    try:
        done = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        if done.returncode != 0:
            return f'Unavailable ({args[0]}: exit {done.returncode})'
        return done.stdout.strip()[:12000] or '(no output)'
    except (OSError, subprocess.TimeoutExpired):
        return f'Unavailable ({args[0]} missing or timed out)'


def network_page():
    sections = [
        ('Network Interfaces', ['ip', '-brief', 'address']),
        ('IP Routes', ['ip', 'route']),
        ('NetworkManager', ['nmcli', '-t', 'device', 'status']),
        ('Listening TCP / UDP Ports', ['ss', '-tuln']),
    ]
    items = ''.join(f'<section><h2>{html.escape(title)}</h2><pre>{html.escape(command(args))}</pre></section>'
                    for title,args in sections)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GS Network View</title><style>
    body{{margin:0;background:#0b0a12;color:#ece6fb;font:15px system-ui,sans-serif}}
    main{{max-width:1050px;margin:auto;padding:36px 18px}}h1{{font-size:25px}}h2{{font-size:16px;color:#c9afff}}
    section{{margin:18px 0;padding:8px 18px 17px;background:#171321;border:1px solid #41334e;border-radius:9px}}
    pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:13px ui-monospace,monospace;color:#e5dfec}}
    a{{color:#c7aaff}}</style></head><body><main><a href="/">GhostStrats Multi Tool</a><h1>GS Network View</h1><p>Read-only Linux diagnostics. No live packet capture.</p>{items}</main></body></html>'''


def watch_output(tool, proc):
    log_path = DATA / f'{tool}.log'
    opened_url = False
    try:
        with log_path.open('a', encoding='utf8', errors='replace') as logfile:
            for line in proc.stdout:
                logfile.write(line)
                logfile.flush()
                if opened_url:
                    continue
                found = LOCAL_URL.search(line)
                if found:
                    url = found.group(0).rstrip('.,)')
                    with LOCK:
                        URLS[tool] = url
                    # Some tools open their own browser already; opening the local
                    # address ensures the apps that only print a URL are usable.
                    try: webbrowser.open(url)
                    except Exception: pass
                    opened_url = True
    except OSError:
        pass


def launch(tool):
    info = TOOL_IDS.get(tool)
    if not info or tool in PAGES or tool == 'network_view':
        return None, 'Invalid application ID'
    if info.get('kind') == 'unavailable':
        return None, 'Unavailable on this arm64/uConsole build: upstream Linux binary is amd64-only. Needs arm64 source/build.'
    binary = BIN / tool
    if not binary.is_file() or not os.access(binary, os.X_OK):
        return None, 'Linux executable is missing or not executable'
    with LOCK:
        prior = PROCESSES.get(tool)
        if prior and prior.poll() is None:
            return {'result':'already running','url':URLS.get(tool) or local_listen_url(prior.pid)}, None
        URLS.pop(tool, None)
        env = os.environ.copy()
        env['GS_SPECTRUM_STORAGE_DIR'] = str(DATA / 'Spectrum')
        args = [str(binary)]
        if tool == 'intel': args += ['--data-dir', str(DATA/'Intel')]
        if tool == 'survival': args += ['--home', str(DATA/'Survival')]
        if tool == 'spectrum_scanner': args += ['--storage-dir', str(DATA/'Spectrum')]
        for path in (DATA/'Intel', DATA/'Survival', DATA/'Spectrum'):
            path.mkdir(exist_ok=True)
        try:
            proc = subprocess.Popen(args, cwd=str(DATA), env=env,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True,
                                    bufsize=1, start_new_session=True)
        except (OSError, ValueError) as exc:
            return None, str(exc)
        PROCESSES[tool] = proc
    threading.Thread(target=watch_output, args=(tool,proc), daemon=True).start()
    return {'result':'starting','url':None}, None


def local_listen_url(pid):
    """Find a process-owned TCP listener using the Linux proc filesystem."""
    try:
        fds = Path(f'/proc/{pid}/fd')
        socket_ids = set()
        for fd in fds.iterdir():
            try:
                target = os.readlink(fd)
                if target.startswith('socket:[') and target.endswith(']'):
                    socket_ids.add(target[8:-1])
            except OSError:
                continue
        if not socket_ids:
            return None
        for table in ('/proc/net/tcp', '/proc/net/tcp6'):
            try:
                rows = Path(table).read_text().splitlines()[1:]
            except OSError:
                continue
            for row in rows:
                cols = row.split()
                if len(cols) < 10 or cols[3] != '0A' or cols[9] not in socket_ids:
                    continue
                addr, port_hex = cols[1].split(':',1)
                # Only expose localhost or a wildcard-bound local service URL.
                if table.endswith('tcp') and addr not in ('0100007F','00000000'):
                    continue
                if table.endswith('tcp6') and addr not in ('00000000000000000000000001000000','00000000000000000000000000000000'):
                    continue
                port = int(port_hex,16)
                if port:
                    return f'http://127.0.0.1:{port}/'
    except (OSError, ValueError):
        return None
    return None


def status():
    with LOCK:
        snapshot = [(k,p,URLS.get(k)) for k,p in PROCESSES.items()]
    result = {}
    for name,proc,url in snapshot:
        alive = proc.poll() is None
        if alive and not url and name != 'gs-local-chat':
            url = local_listen_url(proc.pid)
            if url:
                with LOCK: URLS.setdefault(name,url)
        result[name]={'status':'running' if alive else f'exited ({proc.returncode})',
                      'url':url if alive else None}
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_body(self, body, content_type='text/html; charset=utf-8', code=200, csp=None):
        if isinstance(body, str): body = body.encode('utf8')
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Frame-Options', 'DENY')
        # OSINT's public DNS lookups require outbound HTTPS; the rest remains local.
        self.send_header('Content-Security-Policy', csp or "default-src 'self' data: blob: 'unsafe-inline'; img-src 'self' https: data: blob:; connect-src 'self' https:;")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        path = url.path
        if path == '/':
            page = (RES/'dashboard.html').read_text(encoding='utf8')
            page = page.replace('__TOKEN__', TOKEN)
            page = page.replace('__TOOLS__', json.dumps(TOOLS).replace('<','\\u003c'))
            self.send_body(page)
        elif path == '/api/status':
            self.send_body(json.dumps(status()), 'application/json')
        elif path == '/network':
            self.send_body(network_page())
        elif path == '/resources/eyes.png':
            self.send_body((RES/'eyes.png').read_bytes(), 'image/png')
        elif path in ('/resources/GS_OSINT.html', '/resources/gs_dark_web.html'):
            self.send_body((RES/path.removeprefix('/resources/')).read_bytes())
        else:
            self.send_body('Not found','text/plain; charset=utf-8',404)

    def do_POST(self):
        if self.path not in ('/api/launch', '/api/exit'):
            self.send_body('Not found','text/plain; charset=utf-8',404)
            return
        if self.headers.get('X-GS-Token','') != TOKEN:
            self.send_body('Forbidden','text/plain; charset=utf-8',403)
            return
        origin = self.headers.get('Origin')
        if origin and origin != f"http://{self.headers.get('Host','')}":
            self.send_body('Forbidden','text/plain; charset=utf-8',403)
            return
        if self.path == '/api/exit':
            self.send_body(json.dumps({'result':'closing'}),'application/json')
            threading.Thread(target=SERVER.shutdown, daemon=True).start()
            return
        try:
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 1000: raise ValueError()
            body = json.loads(self.rfile.read(length))
            requested = body['tool']
            if not isinstance(requested, str): raise ValueError()
        except (ValueError, KeyError, TypeError):
            self.send_body(json.dumps({'error':'Invalid request'}),'application/json',400)
            return
        result, err = launch(requested)
        self.send_body(json.dumps(result if err is None else {'error':err}),
                       'application/json', 200 if err is None else 400)


def main():
    global SERVER
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    SERVER = server
    address = f'http://127.0.0.1:{server.server_port}/'
    print('GhostStrats Multi Tool / Linux Mint:', address, flush=True)
    try: webbrowser.open(address)
    except Exception: pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        with LOCK:
            procs = list(PROCESSES.values())
        for proc in procs:
            if proc.poll() is None:
                try: os.killpg(proc.pid, signal.SIGTERM)
                except OSError: pass
        server.server_close()

if __name__ == '__main__':
    main()
