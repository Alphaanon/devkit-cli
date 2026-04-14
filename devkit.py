#!/usr/bin/env python3
"""
DevKit - A Swiss-army-knife CLI for developers.
Fast JSON formatting, JWT decoding, UUID generation, hash computation,
base64 encoding/decoding, timestamp conversion, regex testing, and more.
All in one dependency-free script.

Usage:
    python3 devkit.py json '{"a":1,"b":2}'
    python3 devkit.py uuid
    python3 devkit.py uuid 5
    python3 devkit.py hash sha256 "hello world"
    python3 devkit.py b64e "hello"
    python3 devkit.py b64d "aGVsbG8="
    python3 devkit.py ts 1697000000
    python3 devkit.py ts now
    python3 devkit.py jwt "eyJ..."
    python3 devkit.py regex "\\d+" "abc123def456"
    python3 devkit.py ip
    python3 devkit.py colors "#ff5733"
    python3 devkit.py pw 20
    python3 devkit.py slug "Hello World! This is a test."
    python3 devkit.py lorem 3
    python3 devkit.py csv2json data.csv
    python3 devkit.py serve .
    python3 devkit.py port 8080
    python3 devkit.py env
    python3 devkit.py size /path/to/dir
"""

import sys
import json
import uuid
import hashlib
import base64
import re
import os
import time
import datetime
import secrets
import string
import csv
import io

VERSION = "1.0.0"

def cmd_json(args):
    """Pretty-print JSON from string or stdin"""
    data = args[0] if args else sys.stdin.read()
    try:
        parsed = json.loads(data)
        print(json.dumps(parsed, indent=2, sort_keys=True, ensure_ascii=False))
    except json.JSONDecodeError as e:
        print(f"Invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_uuid(args):
    """Generate UUIDs (default: 1, or specify count)"""
    count = int(args[0]) if args else 1
    for _ in range(count):
        print(uuid.uuid4())

def cmd_hash(args):
    """Compute hash: hash <algo> <text>"""
    if len(args) < 2:
        print("Usage: hash <md5|sha1|sha256|sha512> <text>", file=sys.stderr)
        sys.exit(1)
    algo, text = args[0], args[1]
    h = hashlib.new(algo)
    h.update(text.encode())
    print(h.hexdigest())

def cmd_b64e(args):
    """Base64 encode"""
    data = args[0] if args else sys.stdin.read().rstrip('\n')
    print(base64.b64encode(data.encode()).decode())

def cmd_b64d(args):
    """Base64 decode"""
    data = args[0] if args else sys.stdin.read().rstrip('\n')
    try:
        print(base64.b64decode(data).decode())
    except Exception as e:
        print(f"Decode error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_ts(args):
    """Timestamp conversion: ts <unix_ts|now|iso_string>"""
    if not args or args[0] == 'now':
        now = datetime.datetime.now(datetime.timezone.utc)
        print(f"UTC:   {now.isoformat()}")
        print(f"Unix:  {int(now.timestamp())}")
        print(f"Local: {datetime.datetime.now().isoformat()}")
    else:
        try:
            ts = float(args[0])
            dt = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc)
            print(f"UTC:   {dt.isoformat()}")
            print(f"Local: {datetime.datetime.fromtimestamp(ts).isoformat()}")
            print(f"Ago:   {datetime.datetime.now(datetime.timezone.utc) - dt}")
        except ValueError:
            dt = datetime.datetime.fromisoformat(args[0])
            print(f"Unix:  {int(dt.timestamp())}")
            print(f"ISO:   {dt.isoformat()}")

def cmd_jwt(args):
    """Decode a JWT token (header + payload, no verification)"""
    if not args:
        print("Usage: jwt <token>", file=sys.stderr)
        sys.exit(1)
    parts = args[0].split('.')
    if len(parts) < 2:
        print("Invalid JWT format", file=sys.stderr)
        sys.exit(1)
    for i, label in enumerate(['Header', 'Payload']):
        padded = parts[i] + '=' * (4 - len(parts[i]) % 4)
        decoded = base64.urlsafe_b64decode(padded)
        data = json.loads(decoded)
        print(f"--- {label} ---")
        print(json.dumps(data, indent=2))
        if label == 'Payload':
            for key in ['exp', 'iat', 'nbf']:
                if key in data:
                    dt = datetime.datetime.fromtimestamp(data[key], tz=datetime.timezone.utc)
                    print(f"  {key}: {dt.isoformat()}")

def cmd_regex(args):
    """Test regex: regex <pattern> <string>"""
    if len(args) < 2:
        print("Usage: regex <pattern> <string>", file=sys.stderr)
        sys.exit(1)
    pattern, text = args[0], args[1]
    matches = list(re.finditer(pattern, text))
    if matches:
        for i, m in enumerate(matches):
            print(f"Match {i}: '{m.group()}' at [{m.start()}:{m.end()}]")
            if m.groups():
                for j, g in enumerate(m.groups(), 1):
                    print(f"  Group {j}: '{g}'")
    else:
        print("No matches found.")

def cmd_pw(args):
    """Generate a secure password"""
    length = int(args[0]) if args else 16
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(chars) for _ in range(length))
    print(password)

def cmd_slug(args):
    """Slugify a string"""
    text = ' '.join(args) if args else sys.stdin.read().strip()
    slug = re.sub(r'[^\w\s-]', '', text.lower())
    slug = re.sub(r'[\s_]+', '-', slug).strip('-')
    print(slug)

def cmd_colors(args):
    """Convert hex color to RGB and HSL"""
    if not args:
        print("Usage: colors <#hex>", file=sys.stderr)
        sys.exit(1)
    hex_color = args[0].lstrip('#')
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    print(f"HEX: #{hex_color}")
    print(f"RGB: rgb({r}, {g}, {b})")
    print(f"RGB%: rgb({r/255*100:.1f}%, {g/255*100:.1f}%, {b/255*100:.1f}%)")
    # HSL conversion
    r1, g1, b1 = r/255, g/255, b/255
    mx, mn = max(r1,g1,b1), min(r1,g1,b1)
    l = (mx+mn)/2
    if mx == mn:
        h = s = 0
    else:
        d = mx-mn
        s = d/(2-mx-mn) if l > 0.5 else d/(mx+mn)
        if mx == r1: h = (g1-b1)/d + (6 if g1<b1 else 0)
        elif mx == g1: h = (b1-r1)/d + 2
        else: h = (r1-g1)/d + 4
        h /= 6
    print(f"HSL: hsl({h*360:.0f}, {s*100:.0f}%, {l*100:.0f}%)")

def cmd_lorem(args):
    """Generate lorem ipsum paragraphs"""
    base = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur."
    count = int(args[0]) if args else 1
    for i in range(count):
        print(base)
        if i < count - 1:
            print()

def cmd_csv2json(args):
    """Convert CSV to JSON"""
    if not args:
        data = sys.stdin.read()
    else:
        with open(args[0]) as f:
            data = f.read()
    reader = csv.DictReader(io.StringIO(data))
    print(json.dumps(list(reader), indent=2))

def cmd_serve(args):
    """Start a simple HTTP server"""
    import http.server
    directory = args[0] if args else '.'
    port = int(args[1]) if len(args) > 1 else 8000
    os.chdir(directory)
    print(f"Serving {os.path.abspath('.')} on http://localhost:{port}")
    handler = http.server.SimpleHTTPRequestHandler
    server = http.server.HTTPServer(('', port), handler)
    server.serve_forever()

def cmd_port(args):
    """Check if a port is in use"""
    import socket
    port = int(args[0]) if args else 8080
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    print(f"Port {port}: {'IN USE' if result == 0 else 'AVAILABLE'}")

def cmd_env(args):
    """Show environment variables (filtered)"""
    pattern = args[0] if args else ''
    for k, v in sorted(os.environ.items()):
        if pattern.lower() in k.lower():
            # Mask potentially sensitive values
            if any(s in k.upper() for s in ['SECRET', 'KEY', 'TOKEN', 'PASS', 'AUTH']):
                v = v[:4] + '***' + v[-4:] if len(v) > 8 else '***'
            print(f"{k}={v}")

def cmd_size(args):
    """Show directory/file sizes"""
    path = args[0] if args else '.'
    if os.path.isfile(path):
        size = os.path.getsize(path)
        print(f"{path}: {_fmt_size(size)}")
    else:
        total = 0
        items = []
        for entry in sorted(os.scandir(path), key=lambda e: e.name):
            if entry.is_file():
                s = entry.stat().st_size
            elif entry.is_dir():
                s = sum(f.stat().st_size for f in _walk(entry.path))
            else:
                continue
            total += s
            items.append((entry.name + ('/' if entry.is_dir() else ''), s))
        for name, s in sorted(items, key=lambda x: -x[1]):
            print(f"  {_fmt_size(s):>10}  {name}")
        print(f"  {'─'*10}")
        print(f"  {_fmt_size(total):>10}  TOTAL")

def _walk(path):
    for entry in os.scandir(path):
        if entry.is_file():
            yield entry
        elif entry.is_dir():
            yield from _walk(entry.path)

def _fmt_size(b):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if b < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} TB"

def cmd_ip(args):
    """Show public IP address"""
    import urllib.request
    try:
        ip = urllib.request.urlopen('https://api.ipify.org').read().decode()
        print(f"Public IP: {ip}")
    except Exception as e:
        print(f"Could not determine IP: {e}", file=sys.stderr)

COMMANDS = {
    'json': (cmd_json, 'Pretty-print JSON'),
    'uuid': (cmd_uuid, 'Generate UUID(s)'),
    'hash': (cmd_hash, 'Compute hash (md5/sha1/sha256/sha512)'),
    'b64e': (cmd_b64e, 'Base64 encode'),
    'b64d': (cmd_b64d, 'Base64 decode'),
    'ts':   (cmd_ts,   'Timestamp conversion'),
    'jwt':  (cmd_jwt,  'Decode JWT token'),
    'regex':(cmd_regex,'Test regex pattern'),
    'pw':   (cmd_pw,   'Generate secure password'),
    'slug': (cmd_slug, 'Slugify text'),
    'colors':(cmd_colors, 'Convert hex color'),
    'lorem':(cmd_lorem,'Generate lorem ipsum'),
    'csv2json':(cmd_csv2json, 'Convert CSV to JSON'),
    'serve':(cmd_serve,'Start HTTP server'),
    'port': (cmd_port, 'Check if port is in use'),
    'env':  (cmd_env,  'Show environment variables'),
    'size': (cmd_size, 'Show directory sizes'),
    'ip':   (cmd_ip,   'Show public IP'),
}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'help'):
        print(f"DevKit v{VERSION} — Developer Swiss Army Knife")
        print(f"\nCommands:")
        for name, (_, desc) in sorted(COMMANDS.items()):
            print(f"  {name:12s} {desc}")
        print(f"\nUsage: devkit <command> [args...]")
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd == '--version':
        print(f"DevKit v{VERSION}")
        sys.exit(0)

    if cmd not in COMMANDS:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        print(f"Run 'devkit help' for available commands", file=sys.stderr)
        sys.exit(1)

    COMMANDS[cmd][0](sys.argv[2:])

if __name__ == '__main__':
    main()
