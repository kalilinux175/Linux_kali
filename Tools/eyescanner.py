#!/usr/bin/env python3
"""
THE SHADOW — privacy-respecting OSINT + defensive utility console
Made By: Elijah Atienza
Company: tokemekiai
Stand: CEO

Only performs lookups against public information services and public profile URLs.
Phone-number analysis is metadata-only: it does not locate or track a person's device.

Controls inside every category menu:
  NN    run tool NN with your own input
  NNt   run tool NN with built-in TEST DATA
  98    self-test every tool in the category with test data
  99    help info for every tool   (99 05 = help for tool 05 only)
  00    back
"""

from __future__ import annotations

import base64
import getpass
import hashlib
import hmac
import io
import ipaddress
import json
import math
import os
import platform
import re
import secrets
import shutil
import socket
import ssl
import string
import subprocess
import sys
import textwrap
import threading
import time
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone as dt_tz
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    import requests
except ImportError:
    requests = None

try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, timezone as pn_timezone
except ImportError:
    phonenumbers = None
    carrier = geocoder = pn_timezone = None


APP_NAME = "THE SHADOW"
VERSION = "3.1"
VERSION_NAME = "NIGHTFALL"
SESSION_PENETRATION_COUNT = 0
LOCAL_SERVER = None
CREATOR = "Elijah Atienza"
COMPANY = "tokemekiai"
STAND = "CEO"
TIMEOUT = 12

TEST_MODE = False
LAST_ERROR = False
LAST_REPORT = ""
ANSI_RE = re.compile(r"\033\[[0-9;]*m")

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[97m"

SOCIAL_SITES = [
    ("GitHub", "https://github.com/{}"),
    ("GitLab", "https://gitlab.com/{}"),
    ("Reddit", "https://www.reddit.com/user/{}"),
    ("Instagram", "https://www.instagram.com/{}"),
    ("TikTok", "https://www.tiktok.com/@{}"),
    ("X", "https://x.com/{}"),
    ("Pinterest", "https://www.pinterest.com/{}"),
    ("Twitch", "https://www.twitch.tv/{}"),
    ("YouTube", "https://www.youtube.com/@{}"),
    ("Medium", "https://medium.com/@{}"),
    ("Dev.to", "https://dev.to/{}"),
    ("Behance", "https://www.behance.net/{}"),
    ("Dribbble", "https://dribbble.com/{}"),
    ("SoundCloud", "https://soundcloud.com/{}"),
    ("Keybase", "https://keybase.io/{}"),
]

try:
    SELF_PATH = os.path.abspath(__file__)
except NameError:
    SELF_PATH = ""

# ───────────────────────────── display helpers ─────────────────────────────

EYE = [
    "              ▄▄▄▄▄▄▄████████████▄▄▄▄▄▄▄",
    "          ▄▄██▀▀▀▀▀                ▀▀▀▀▀██▄▄",
    "      ▄▄██▀▀        ▄▄▄▄▄▄▄▄▄▄▄▄        ▀▀██▄▄",
    "   ▄██▀▀         ▄██▀▀▀▀▀▀▀▀▀▀▀▀██▄         ▀▀██▄",
    "  ██▀          ▄██▀    ▄████▄    ▀██▄          ▀██",
    "   ▀██▄▄        ▀██▄   ▀████▀   ▄██▀        ▄▄██▀",
    "      ▀▀██▄▄        ▀▀▀██████▀▀▀        ▄▄██▀▀",
    "          ▀▀██▄▄▄▄▄                ▄▄▄▄▄██▀▀",
    "              ▀▀▀▀▀▀▀████████████▀▀▀▀▀▀▀",
]

FONT = {
    "T": ["█████", "  █  ", "  █  ", "  █  ", "  █  "],
    "H": ["█   █", "█   █", "█████", "█   █", "█   █"],
    "E": ["█████", "█    ", "████ ", "█    ", "█████"],
    "S": [" ████", "█    ", " ███ ", "    █", "████ "],
    "A": [" ███ ", "█   █", "█████", "█   █", "█   █"],
    "D": ["████ ", "█   █", "█   █", "█   █", "████ "],
    "O": [" ███ ", "█   █", "█   █", "█   █", " ███ "],
    "W": ["█   █", "█   █", "█ █ █", "██ ██", "█   █"],
    " ": ["   ", "   ", "   ", "   ", "   "],
}


def big_text(text: str) -> list[str]:
    rows = [""] * 5
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for i in range(5):
            rows[i] += glyph[i] + " "
    return [r.rstrip() for r in rows]


def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"


def paint(text: str, color: str) -> str:
    return f"{color}{text}{RESET}" if supports_color() else text


def term_width() -> int:
    return shutil.get_terminal_size((100, 30)).columns


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_block(rows, each: bool = False) -> None:
    """Center rows [(text, color)] in the terminal.
    Block mode keeps art aligned; each=True centers every line on its own."""
    cols = term_width()
    width = max((len(t) for t, _ in rows), default=0)
    for text, color in rows:
        pad = " " * max(0, ((cols - (len(text) if each else width)) // 2))
        print(pad + (paint(text, color) if color and text else text))


def loading(message: str = "Starting The Shadow", duration: float = 1.8) -> None:
    frames = ["[>    ]", "[=>   ]", "[==>  ]", "[===> ]", "[====>]"]
    end = time.monotonic() + duration
    pad = " " * max(0, (term_width() - (len(message) + 12)) // 2)
    i = 0
    while time.monotonic() < end:
        print(f"\r{pad}{paint('◆', CYAN)} {message} {paint(frames[i % len(frames)], MAGENTA)}", end="", flush=True)
        time.sleep(0.12)
        i += 1
    print()


def header(full=True) -> None:
    """full=True: eye logo only if the terminal is tall enough. 'force': always. False: title only."""
    _, rows = shutil.get_terminal_size((100, 30))
    if full == "force" or (full and rows >= 36):
        print_block([(line, CYAN) for line in EYE])
        print()
    print_block([(line, BOLD + WHITE) for line in big_text("THE SHADOW")])
    print()
    print_block([
        ("OSINT + DEFENSIVE SECURITY CONSOLE", DIM),
        (f"Made By: {CREATOR}  |  Company: {COMPANY}  |  Stand: {STAND}", BLUE),
        (f"Version {VERSION} {VERSION_NAME}  •  Checks: {SESSION_PENETRATION_COUNT}  •  {datetime.now():%Y-%m-%d %H:%M}", DIM),
        ("─" * 66, CYAN),
    ], each=True)


def pause() -> None:
    input(paint("\n  Press ENTER to continue...", DIM))


def err(msg: str) -> None:
    global LAST_ERROR
    LAST_ERROR = True
    print(paint(f"  {msg}", RED))


def warn(msg: str) -> None:
    print(paint(f"  {msg}", YELLOW))


def info(msg: str) -> None:
    print(f"  {msg}")


def kv(label: str, value, width: int = 28) -> None:
    print("  " + paint(f"{label:<{width}}", GREEN) + f" {value}")


def clip(text: str, n: int = 66) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)
        return len(s)

    def flush(self):
        for st in self.streams:
            st.flush()

    def isatty(self):
        return self.streams[0].isatty()


# ───────────────────────────── networking helpers ──────────────────────────

def require_requests() -> bool:
    if requests is None:
        err("Missing dependency: requests. Run: pip install requests")
        return False
    return True


def safe_request(url: str, headers=None, allow_redirects: bool = True, strict: bool = True):
    if not require_requests():
        return None
    h = {"User-Agent": f"TheShadow/{VERSION} (public information lookup)"}
    if headers:
        h.update(headers)
    try:
        response = requests.get(url, timeout=TIMEOUT, headers=h, allow_redirects=allow_redirects)
        if strict:
            response.raise_for_status()
        return response
    except requests.RequestException as exc:
        err(f"Network/API error: {exc}")
        return None


def normalize_url(raw: str):
    raw = raw.strip()
    if not raw:
        return None
    if not re.match(r"^https?://", raw, re.I):
        raw = "https://" + raw
    parts = urllib.parse.urlsplit(raw)
    return raw if parts.hostname else None


def clean_host(raw: str) -> str:
    return raw.strip().removeprefix("https://").removeprefix("http://").split("/")[0].split(":")[0]


HOST_RE = re.compile(r"[A-Za-z0-9.-]{1,253}")

# ───────────────────────────── tool registry ───────────────────────────────

CAT_ORDER = [
    ("net", "NETWORK & DNS"),
    ("web", "WEB & PROFILES"),
    ("phone", "PHONE METADATA"),
    ("crypto", "CRYPTO & ENCODING"),
    ("data", "DATA & TEXT"),
    ("sys", "SYSTEM & SESSION"),
]
CATEGORIES = {cid: {"title": title, "tools": []} for cid, title in CAT_ORDER}


class Tool:
    def __init__(self, name, func, help, prompt, sample, network, secret):
        self.name, self.func, self.help = name, func, help
        self.prompt, self.sample, self.network, self.secret = prompt, sample, network, secret


def add_tool(cid, name, func, help, prompt=None, sample="", network=False, secret=False):
    CATEGORIES[cid]["tools"].append(Tool(name, func, help, prompt, sample, network, secret))


def tool(cid, name, help, prompt=None, sample="", network=False, secret=False):
    def deco(fn):
        add_tool(cid, name, fn, help, prompt, sample, network, secret)
        return fn
    return deco


def record_check() -> None:
    global SESSION_PENETRATION_COUNT
    SESSION_PENETRATION_COUNT += 1


def run_tool(t: Tool, test: bool = False, quiet: bool = False):
    """Runs one tool. Returns (status, seconds). quiet=True hides output (used by self-test)."""
    global TEST_MODE, LAST_ERROR, LAST_REPORT
    TEST_MODE, LAST_ERROR = test, False
    if t.prompt is None:
        arg = ""
    elif test:
        arg = t.sample
        if not quiet:
            info(paint("TEST DATA: ", MAGENTA) + ("(hidden test value)" if t.secret else clip(t.sample)))
    else:
        label = f"  {t.prompt}: "
        arg = getpass.getpass(label) if t.secret else input(label)
    real, buf = sys.stdout, io.StringIO()
    sys.stdout = buf if quiet else Tee(real, buf)
    started = time.monotonic()
    crashed = False
    try:
        t.func(arg)
    except KeyboardInterrupt:
        print("\n  Interrupted.")
    except Exception as exc:  # keep the console alive whatever a tool does
        crashed = True
        err(f"Tool crashed: {exc}")
    finally:
        sys.stdout = real
        TEST_MODE = False
    if not getattr(t.func, "_no_capture", False):
        LAST_REPORT = ANSI_RE.sub("", buf.getvalue())
    status = "FAIL" if (crashed or LAST_ERROR) else "PASS"
    if status == "PASS":
        record_check()
    return status, time.monotonic() - started


# ═════════════════════════════ NETWORK & DNS ═══════════════════════════════

@tool("net", "IP address information lookup",
      "Geolocates a public IP to country/city/ISP/ASN using ipwho.is. Blank input uses your own public IP. "
      "Approximate: it identifies a network, not a person or exact address.",
      prompt="IP address (blank = your public IP)", sample="8.8.8.8", network=True)
def t_ip_lookup(arg):
    target = arg.strip()
    if not target:
        r = safe_request("https://api.ipify.org?format=json")
        if not r:
            return
        target = r.json().get("ip", "")
        kv("Detected public IP", target)
    try:
        parsed = ipaddress.ip_address(target)
    except ValueError:
        err("That is not a valid IPv4 or IPv6 address.")
        return
    if parsed.is_private or parsed.is_loopback or parsed.is_link_local:
        warn("This is a private/local address; public geolocation is unavailable.")
        return
    r = safe_request(f"https://ipwho.is/{urllib.parse.quote(target, safe=':')}")
    if not r:
        return
    data = r.json()
    if not data.get("success", False):
        err(f"Lookup failed: {data.get('message', 'Unknown API error')}")
        return
    conn, tz = data.get("connection") or {}, data.get("timezone") or {}
    for key, value in {
        "IP": data.get("ip"), "Type": data.get("type"), "Country": data.get("country"),
        "Country code": data.get("country_code"), "Region": data.get("region"),
        "City": data.get("city"), "Postal code": data.get("postal"),
        "Continent": data.get("continent"),
        "Coordinates (approx.)": f"{data.get('latitude')}, {data.get('longitude')}",
        "ISP": conn.get("isp"), "Organization": conn.get("org"), "ASN": conn.get("asn"),
        "Timezone": tz.get("id"),
        "Map": f"https://www.google.com/maps?q={data.get('latitude')},{data.get('longitude')}",
    }.items():
        kv(key, value)
    warn("\n  Note: IP geolocation is approximate and usually identifies a network, not a person.")


@tool("net", "Show your public IP address",
      "Asks api.ipify.org which public IP address your connection presents to the internet.",
      network=True)
def t_my_ip(arg):
    r = safe_request("https://api.ipify.org?format=json")
    if r:
        kv("Public IP", paint(r.json().get("ip", "Unknown"), GREEN))


@tool("net", "Safe IP / host diagnostics",
      "DNS lookup plus a TCP connect check on ports 22, 80, 443 and 8080. No logins, no payloads, not a "
      "vulnerability scan. Only use hosts you own or are authorized to test.",
      prompt="Hostname or IP you own / are authorized to test", sample="127.0.0.1")
def t_host_diag(arg):
    host = clean_host(arg)
    if not host:
        warn("No host entered.")
        return
    if not HOST_RE.fullmatch(host):
        err("Invalid host input.")
        return
    try:
        addresses = sorted({x[4][0] for x in socket.getaddrinfo(host, None)})
        kv("DNS addresses", ", ".join(addresses))
    except socket.gaierror as exc:
        warn(f"DNS lookup failed: {exc}")
        return
    info("\n  TCP reachability only (no login attempts):")
    for port in (22, 80, 443, 8080):
        try:
            with socket.create_connection((host, port), timeout=1.5):
                info(f"{port}: OPEN")
        except OSError:
            info(f"{port}: closed / filtered / no response")
    warn("Basic connectivity check only; not a vulnerability scan.")


@tool("net", "DNS resolver (A / AAAA)",
      "Resolves a hostname to its IPv4 and IPv6 addresses using your system resolver.",
      prompt="Hostname", sample="example.com", network=True)
def t_dns_resolve(arg):
    host = clean_host(arg)
    if not HOST_RE.fullmatch(host):
        err("Enter a valid hostname.")
        return
    try:
        seen = sorted({(x[0], x[4][0]) for x in socket.getaddrinfo(host, None)}, key=lambda p: (p[0].value, p[1]))
    except socket.gaierror as exc:
        err(f"DNS lookup failed: {exc}")
        return
    for family, addr in seen:
        kv("IPv6" if family == socket.AF_INET6 else "IPv4", addr)


@tool("net", "Reverse DNS (PTR) lookup",
      "Finds the hostname registered for an IP address, if the owner published a PTR record.",
      prompt="IP address", sample="8.8.8.8", network=True)
def t_reverse_dns(arg):
    try:
        ip = ipaddress.ip_address(arg.strip())
    except ValueError:
        err("Enter a valid IP address.")
        return
    try:
        name, aliases, _ = socket.gethostbyaddr(str(ip))
        kv("Hostname", name)
        if aliases:
            kv("Aliases", ", ".join(aliases))
    except OSError as exc:
        warn(f"No PTR record found: {exc}")


@tool("net", "DNS records over HTTPS (A/AAAA/MX/NS/TXT)",
      "Queries Cloudflare's public DNS-over-HTTPS service for the main record types of a domain.",
      prompt="Domain", sample="example.com", network=True)
def t_doh(arg):
    domain = clean_host(arg)
    if not HOST_RE.fullmatch(domain):
        err("Enter a valid domain.")
        return
    types = {"A": 1, "AAAA": 28, "MX": 15, "NS": 2, "TXT": 16}
    for name, num in types.items():
        r = safe_request("https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": domain, "type": name}),
                         headers={"accept": "application/dns-json"})
        if not r:
            return
        values = [a.get("data", "") for a in r.json().get("Answer", []) if a.get("type") == num]
        kv(name, clip("; ".join(values), 80) if values else "(none)", 8)


@tool("net", "Domain registration lookup (RDAP)",
      "Public domain registration data via RDAP: status, key dates, nameservers, registrar. "
      "Domains only, not people.",
      prompt="Domain", sample="example.com", network=True)
def t_rdap(arg):
    domain = clean_host(arg)
    if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,}", domain):
        err("Enter a valid domain such as example.com.")
        return
    r = safe_request(f"https://rdap.org/domain/{domain}", headers={"Accept": "application/rdap+json"})
    if not r:
        return
    d = r.json()
    kv("Domain", d.get("ldhName"))
    kv("Status", ", ".join(d.get("status", [])) or "n/a")
    for ev in d.get("events", []):
        kv(str(ev.get("eventAction")), ev.get("eventDate"))
    ns = [n.get("ldhName") for n in d.get("nameservers", []) if n.get("ldhName")]
    kv("Nameservers", ", ".join(ns) or "n/a")
    for ent in d.get("entities", []):
        if "registrar" in ent.get("roles", []):
            for item in (ent.get("vcardArray") or [None, []])[1]:
                if item and item[0] == "fn":
                    kv("Registrar", item[3])


@tool("net", "Subnet / CIDR calculator",
      "Works out network, mask, broadcast, usable host range and size for an IPv4/IPv6 CIDR block. Offline.",
      prompt="CIDR (e.g. 192.168.1.0/24)", sample="192.168.1.0/24")
def t_cidr(arg):
    try:
        net = ipaddress.ip_network(arg.strip(), strict=False)
    except ValueError as exc:
        err(f"Invalid network: {exc}")
        return
    n = net.num_addresses
    kv("Network", net.network_address)
    kv("Prefix length", f"/{net.prefixlen}")
    kv("Total addresses", f"{n:,}")
    if net.version == 4:
        kv("Netmask", net.netmask)
        kv("Wildcard mask", net.hostmask)
        kv("Broadcast", net.broadcast_address)
        if net.prefixlen <= 30:
            kv("Usable hosts", f"{n - 2:,}")
            kv("First host", net.network_address + 1)
            kv("Last host", net.broadcast_address - 1)
    kv("Private range", net.is_private)


@tool("net", "IP address classifier",
      "Tells you whether an IP is private, loopback, link-local, multicast, reserved or public. Offline.",
      prompt="IP address", sample="10.0.0.5")
def t_ip_class(arg):
    try:
        ip = ipaddress.ip_address(arg.strip())
    except ValueError:
        err("Enter a valid IP address.")
        return
    kv("Version", f"IPv{ip.version}")
    for label, value in [("Global / public", ip.is_global), ("Private", ip.is_private),
                         ("Loopback", ip.is_loopback), ("Link-local", ip.is_link_local),
                         ("Multicast", ip.is_multicast), ("Reserved", ip.is_reserved),
                         ("Unspecified", ip.is_unspecified)]:
        kv(label, value)
    kv("Reverse pointer", ip.reverse_pointer)


COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 67: "DHCP server", 80: "HTTP",
    110: "POP3", 123: "NTP", 143: "IMAP", 161: "SNMP", 389: "LDAP", 443: "HTTPS", 445: "SMB",
    465: "SMTPS", 587: "SMTP submission", 993: "IMAPS", 995: "POP3S", 1433: "Microsoft SQL Server",
    3306: "MySQL / MariaDB", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis",
    8080: "HTTP alternate", 8443: "HTTPS alternate", 27017: "MongoDB",
}


@tool("net", "Common port reference",
      "Looks up well-known TCP/UDP ports by number or by service name. Blank lists them all. Offline.",
      prompt="Port number or service name (blank = list all)", sample="443")
def t_ports(arg):
    q = arg.strip().lower()
    hits = {p: s for p, s in COMMON_PORTS.items() if not q or q == str(p) or q in s.lower()}
    if not hits:
        warn("No match in the built-in list of common ports.")
    for p, s in sorted(hits.items()):
        kv(str(p), s, 8)


@tool("net", "Local network interfaces",
      "Shows this machine's hostname, primary LAN address and interface summary. Local only, nothing is sent.")
def t_ifaces(arg):
    kv("Hostname", socket.gethostname())
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))  # UDP connect sends no packet; it only selects a route
        kv("Primary LAN address", s.getsockname()[0])
    except OSError:
        warn("No active network route found.")
    finally:
        s.close()
    cmd = ["ip", "-brief", "address"] if shutil.which("ip") else (["ipconfig"] if os.name == "nt" else None)
    if cmd:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=8).stdout
        print("\n" + "\n".join("  " + l for l in out.splitlines()[:40]))


# ═════════════════════════════ WEB & PROFILES ══════════════════════════════

@tool("web", "Public username profile checker",
      "Checks whether public profile URLs for a username respond on 15 popular sites. A 200 response can still "
      "be a generic page, so verify results manually.",
      prompt="Username", sample="octocat", network=True)
def t_username(arg):
    username = arg.strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", username):
        err("Use 1–40 letters, numbers, dots, underscores, or hyphens.")
        return
    if not require_requests():
        return
    info(paint("Checking public profile URLs (HTTP results can be false positives)...\n", DIM))
    for name, template in SOCIAL_SITES:
        url = template.format(urllib.parse.quote(username, safe="._-"))
        try:
            r = requests.get(url, timeout=8, allow_redirects=True, headers={"User-Agent": f"TheShadow/{VERSION}"})
            status = "URL responds" if r.status_code == 200 else f"HTTP {r.status_code}"
            info(f"{name:14} {paint(status, GREEN if r.status_code == 200 else YELLOW)}  {url}")
        except requests.RequestException:
            info(f"{name:14} {paint('No response / blocked', DIM)}  {url}")
    warn("\n  Verify each result manually; platforms may block automated checks or show generic pages.")


@tool("web", "HTTP response headers viewer",
      "Fetches a URL and prints the status code, final URL and every response header.",
      prompt="URL or domain", sample="https://example.com", network=True)
def t_headers(arg):
    url = normalize_url(arg)
    if not url:
        err("Enter a valid URL or domain.")
        return
    r = safe_request(url, strict=False)
    if not r:
        return
    kv("Status", f"{r.status_code} {r.reason}")
    kv("Final URL", r.url)
    kv("Response time", f"{r.elapsed.total_seconds() * 1000:.0f} ms")
    print()
    for k, v in r.headers.items():
        kv(k, clip(v, 70), 30)


@tool("web", "Security headers audit",
      "Checks a site's response for common defensive headers (HSTS, CSP, X-Frame-Options, etc.) and flags "
      "headers that leak server details.",
      prompt="URL or domain", sample="https://example.com", network=True)
def t_secheaders(arg):
    url = normalize_url(arg)
    if not url:
        err("Enter a valid URL or domain.")
        return
    r = safe_request(url, strict=False)
    if not r:
        return
    wanted = ["Strict-Transport-Security", "Content-Security-Policy", "X-Content-Type-Options",
              "X-Frame-Options", "Referrer-Policy", "Permissions-Policy"]
    score = 0
    for h in wanted:
        present = h in r.headers
        score += present
        kv(h, paint("present", GREEN) if present else paint("MISSING", YELLOW), 30)
    for leak in ("Server", "X-Powered-By"):
        if leak in r.headers:
            kv(f"{leak} (info leak)", clip(r.headers[leak], 40), 30)
    info(f"\n  Score: {score}/{len(wanted)}")


@tool("web", "Redirect chain tracer",
      "Follows a URL hop by hop (up to 10) and shows each status code and destination, without auto-following.",
      prompt="URL", sample="http://github.com", network=True)
def t_redirects(arg):
    url = normalize_url(arg)
    if not url:
        err("Enter a valid URL.")
        return
    for hop in range(1, 11):
        r = safe_request(url, allow_redirects=False, strict=False)
        if r is None:
            return
        kv(f"Hop {hop}", f"{r.status_code}  {url}", 10)
        loc = r.headers.get("Location")
        if 300 <= r.status_code < 400 and loc:
            url = urllib.parse.urljoin(url, loc)
        else:
            info("\n  Final destination reached.")
            return
    warn("Stopped after 10 hops (possible redirect loop).")


@tool("web", "TLS certificate inspector",
      "Connects to port 443 and reports the certificate subject, issuer, validity dates, SANs and TLS version.",
      prompt="Hostname", sample="example.com", network=True)
def t_tls(arg):
    host = clean_host(arg)
    if not HOST_RE.fullmatch(host) or not host:
        err("Enter a valid hostname.")
        return
    try:
        with socket.create_connection((host, 443), timeout=TIMEOUT) as sock:
            with ssl.create_default_context().wrap_socket(sock, server_hostname=host) as s:
                cert, version, cipher = s.getpeercert(), s.version(), s.cipher()
    except (OSError, ssl.SSLError) as exc:
        err(f"TLS connection failed: {exc}")
        return
    subject = dict(x[0] for x in cert.get("subject", ()))
    issuer = dict(x[0] for x in cert.get("issuer", ()))
    days = (ssl.cert_time_to_seconds(cert["notAfter"]) - time.time()) / 86400
    kv("Subject CN", subject.get("commonName"))
    kv("Issuer", issuer.get("organizationName") or issuer.get("commonName"))
    kv("Valid from", cert.get("notBefore"))
    kv("Valid until", cert.get("notAfter"))
    kv("Days remaining", f"{days:.0f}")
    kv("TLS version", version)
    kv("Cipher", cipher[0] if cipher else "n/a")
    kv("Alt names", clip(", ".join(v for _, v in cert.get("subjectAltName", ())), 70))


def _fetch_text_file(arg, path):
    url = normalize_url(arg)
    if not url:
        err("Enter a valid URL or domain.")
        return
    p = urllib.parse.urlsplit(url)
    target = f"{p.scheme}://{p.netloc}{path}"
    r = safe_request(target, strict=False)
    if not r:
        return
    if r.status_code != 200:
        warn(f"{target} returned HTTP {r.status_code}.")
        return
    kv("Source", target)
    print()
    for line in r.text.splitlines()[:60]:
        info(line[:110])


@tool("web", "robots.txt viewer",
      "Downloads and prints the first 60 lines of a site's public robots.txt.",
      prompt="URL or domain", sample="https://example.com", network=True)
def t_robots(arg):
    _fetch_text_file(arg, "/robots.txt")


@tool("web", "security.txt viewer",
      "Looks for a site's /.well-known/security.txt: the public contact point for reporting vulnerabilities.",
      prompt="URL or domain", sample="https://github.com", network=True)
def t_securitytxt(arg):
    _fetch_text_file(arg, "/.well-known/security.txt")


@tool("web", "URL parser",
      "Splits a URL into scheme, host, port, path, query parameters and fragment. Offline.",
      prompt="URL", sample="https://user@example.com:8443/path/a?b=1&c=two#frag")
def t_urlparse(arg):
    p = urllib.parse.urlsplit(arg.strip())
    if not p.scheme or not p.netloc:
        err("Enter a full URL including the scheme (https://...).")
        return
    kv("Scheme", p.scheme)
    kv("Host", p.hostname)
    kv("Port", p.port or "(default)")
    kv("User info", p.username or "(none)")
    kv("Path", p.path or "/")
    kv("Fragment", p.fragment or "(none)")
    for k, v in urllib.parse.parse_qs(p.query).items():
        kv(f"Query: {k}", ", ".join(v))


@tool("web", "HTTP status code reference",
      "Explains an HTTP status code (e.g. 404), or searches by name (e.g. 'forbidden'). Blank shows common ones. Offline.",
      prompt="Status code or keyword (blank = common codes)", sample="404")
def t_http_status(arg):
    q = arg.strip().lower()
    if not q:
        for c in (200, 301, 302, 401, 403, 404, 429, 500, 502, 503):
            kv(str(c), HTTPStatus(c).phrase, 8)
        return
    hits = [s for s in HTTPStatus if q == str(s.value) or q in s.phrase.lower()]
    if not hits:
        warn("No matching status code.")
    for s in hits[:8]:
        kv(f"{s.value} {s.phrase}", s.description, 26)


# ═════════════════════════════ PHONE METADATA ══════════════════════════════

def phone_details(raw):
    n = phonenumbers.parse(raw, None)
    F, T = phonenumbers.PhoneNumberFormat, phonenumbers.PhoneNumberType
    names = {T.FIXED_LINE: "Fixed line", T.MOBILE: "Mobile", T.FIXED_LINE_OR_MOBILE: "Fixed line or mobile",
             T.TOLL_FREE: "Toll-free", T.PREMIUM_RATE: "Premium rate", T.SHARED_COST: "Shared cost",
             T.VOIP: "VoIP", T.PERSONAL_NUMBER: "Personal number", T.PAGER: "Pager", T.UAN: "UAN",
             T.VOICEMAIL: "Voicemail", T.UNKNOWN: "Unknown"}
    geo = (str(phonenumbers.is_number_geographical(n))
           if hasattr(phonenumbers, "is_number_geographical") else "Not exposed by this library version")
    return {
        "Parsed successfully": "Yes",
        "Valid numbering-plan number": str(phonenumbers.is_valid_number(n)),
        "Possible number length": str(phonenumbers.is_possible_number(n)),
        "Number category": names.get(phonenumbers.number_type(n), "Unknown"),
        "International format": phonenumbers.format_number(n, F.INTERNATIONAL),
        "National format": phonenumbers.format_number(n, F.NATIONAL),
        "E.164 format": phonenumbers.format_number(n, F.E164),
        "RFC3966 format": phonenumbers.format_number(n, F.RFC3966),
        "Country calling code": f"+{n.country_code}",
        "Region code": phonenumbers.region_code_for_number(n),
        "Geographic description": geocoder.description_for_number(n, "en") or "Not available",
        "Carrier label (may be outdated)": carrier.name_for_number(n, "en") or "Not available",
        "Time-zone possibilities": ", ".join(pn_timezone.time_zones_for_number(n)) or "Not available",
        "National significant number": str(n.national_number),
        "Extension": n.extension or "None",
        "Can be dialed internationally": str(phonenumbers.can_be_internationally_dialled(n)),
        "Geographically assigned": geo,
    }


def _phone_runner(keys):
    def run(arg):
        if phonenumbers is None:
            err("Missing dependency: phonenumbers. Run: pip install phonenumbers")
            return
        raw = arg.strip()
        if not raw:
            warn("No number entered.")
            return
        try:
            details = phone_details(raw)
        except phonenumbers.NumberParseException as exc:
            err(f"Could not parse number: {exc}")
            return
        for k in (keys or list(details)):
            kv(k, details[k], 38)
        print(paint("\n  Privacy note: numbering-plan details only, not subscriber identity, live location, "
                    "owner records, or device tracking.", YELLOW))
    return run


PHONE_PROMPT = "Phone number with country code (e.g. +639171234567)"
PHONE_SAMPLE = "+14155552671"
for _name, _keys, _help in [
    ("Full phone metadata report (17 checks)", None,
     "Runs all 17 metadata checks: validity, every format, line type, region, carrier label, time zones."),
    ("Validate number and possible length", ["Valid numbering-plan number", "Possible number length"],
     "Checks whether the number fits its country's numbering plan and has a plausible length."),
    ("Convert to E.164 format", ["E.164 format"], "Canonical +CCNNNNNNN format used by APIs and databases."),
    ("Convert to international format", ["International format"], "Human-readable +CC NNN NNN format."),
    ("Convert to national format", ["National format"], "How the number is written when dialed inside its own country."),
    ("Show country / region code", ["Country calling code", "Region code"], "Calling code (+63) and ISO region (PH)."),
    ("Show carrier label", ["Carrier label (may be outdated)"],
     "Original carrier of the number range. Numbers can be ported, so it may be outdated."),
    ("Show geographic numbering description", ["Geographic description"], "Area the number range was assigned to."),
    ("Show possible time zones", ["Time-zone possibilities"], "Time zones the number range could belong to."),
    ("Identify line type (mobile, fixed, VoIP...)", ["Number category"], "Classifies the number range by line type."),
    ("Show RFC3966 dial string", ["RFC3966 format"], "tel: URI form used in links and VoIP."),
    ("Check international dialability", ["Can be dialed internationally"], "Whether it can be dialed from abroad."),
    ("Show national significant number", ["National significant number"], "The number without country code or prefixes."),
    ("Show extension, if present", ["Extension"], "Extracts an extension (e.g. 'ext. 22') if one was supplied."),
]:
    add_tool("phone", _name, _phone_runner(_keys), _help, PHONE_PROMPT, PHONE_SAMPLE)


@tool("phone", "Explain what phone lookup cannot reveal",
      "Plain-language limits of phone-number analysis.")
def t_phone_limits(arg):
    info("A phone number alone cannot reliably reveal a person's live GPS location,")
    info("home address, identity, messages, call history, or device activity.")
    info("This tool intentionally does not attempt to obtain private subscriber data.")


# ═════════════════════════════ CRYPTO & ENCODING ═══════════════════════════

@tool("crypto", "Hash text (MD5/SHA family/BLAKE2)",
      "Computes MD5, SHA-1, SHA-256, SHA-512, SHA3-256 and BLAKE2b of the text you enter. MD5 and SHA-1 are "
      "broken for security use. Offline.",
      prompt="Text to hash", sample="hello")
def t_hash(arg):
    data = arg.encode()
    for algo in ("md5", "sha1", "sha256", "sha512", "sha3_256", "blake2b"):
        kv(algo.upper(), clip(hashlib.new(algo, data).hexdigest(), 76), 10)


@tool("crypto", "File hash (integrity check)",
      "Computes MD5, SHA-1 and SHA-256 of a file so you can verify downloads against a published checksum.",
      prompt="File path", sample=SELF_PATH)
def t_filehash(arg):
    path = os.path.expanduser(arg.strip().strip("'\""))
    if not os.path.isfile(path):
        err("File not found.")
        return
    hs = {a: hashlib.new(a) for a in ("md5", "sha1", "sha256")}
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            for h in hs.values():
                h.update(chunk)
    kv("Size", f"{os.path.getsize(path):,} bytes", 10)
    for a, h in hs.items():
        kv(a.upper(), h.hexdigest(), 10)


@tool("crypto", "Base64 encode / decode",
      "Encodes text to Base64 (standard and URL-safe). Prefix the input with 'd:' to decode instead. Offline.",
      prompt="Text (prefix d: to decode)", sample="hello shadow")
def t_base64(arg):
    if arg.startswith("d:"):
        raw = arg[2:].strip()
        try:
            out = base64.b64decode(raw + "=" * (-len(raw) % 4), validate=False)
            kv("Decoded", out.decode("utf-8", errors="replace"), 12)
        except ValueError as exc:
            err(f"Not valid Base64: {exc}")
        return
    b = arg.encode()
    kv("Standard", base64.b64encode(b).decode(), 12)
    kv("URL-safe", base64.urlsafe_b64encode(b).decode(), 12)


@tool("crypto", "URL percent-encode / decode",
      "Shows the percent-encoded and decoded forms of the input. Offline.",
      prompt="Text or URL fragment", sample="hello world & more/ünï")
def t_urlenc(arg):
    kv("Encoded", urllib.parse.quote(arg, safe=""), 12)
    kv("Decoded", urllib.parse.unquote(arg), 12)
    kv("Decoded (+ as space)", urllib.parse.unquote_plus(arg), 12)


def _sample_jwt():
    enc = lambda o: base64.urlsafe_b64encode(json.dumps(o, separators=(",", ":")).encode()).rstrip(b"=").decode()
    return f"{enc({'alg': 'HS256', 'typ': 'JWT'})}.{enc({'sub': '1234567890', 'name': 'Test User', 'iat': 1516239022})}.c2lnbmF0dXJl"


def _b64url_decode(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


@tool("crypto", "JWT decoder (no verification)",
      "Decodes the header and payload of a JSON Web Token and converts exp/iat/nbf to dates. It does NOT verify "
      "the signature, so never trust a decoded token on its own. Offline.",
      prompt="JWT", sample=_sample_jwt())
def t_jwt(arg):
    parts = arg.strip().split(".")
    if len(parts) != 3:
        err("A JWT has three dot-separated parts.")
        return
    try:
        header_ = json.loads(_b64url_decode(parts[0]))
        payload = json.loads(_b64url_decode(parts[1]))
    except ValueError as exc:
        err(f"Could not decode token: {exc}")
        return
    info(paint("Header:", GREEN))
    print(json.dumps(header_, indent=2))
    info(paint("Payload:", GREEN))
    print(json.dumps(payload, indent=2))
    for claim in ("iat", "nbf", "exp"):
        if isinstance(payload.get(claim), (int, float)):
            kv(claim, datetime.fromtimestamp(payload[claim], dt_tz.utc).isoformat(), 6)
    if str(header_.get("alg", "")).lower() == "none":
        warn("alg=none means the token is unsigned.")
    warn("Signature NOT verified.")


COMMON_PASSWORDS = {"password", "123456", "123456789", "qwerty", "letmein", "admin", "welcome",
                    "iloveyou", "password1", "12345678", "abc123", "111111"}


@tool("crypto", "Password strength estimator",
      "Estimates entropy from length and character variety and flags common passwords and repeats. Input is "
      "hidden, and nothing is stored or sent anywhere.",
      prompt="Password (hidden)", sample="Tr0ub4dor&3", secret=True)
def t_pwstrength(arg):
    if not arg:
        warn("Nothing entered.")
        return
    pool = sum(n for pat, n in ((r"[a-z]", 26), (r"[A-Z]", 26), (r"\d", 10), (r"[^A-Za-z0-9]", 32)) if re.search(pat, arg))
    bits = len(arg) * math.log2(pool) if pool else 0
    rating = ("very weak" if bits < 28 else "weak" if bits < 36 else "fair" if bits < 60
              else "strong" if bits < 80 else "very strong")
    kv("Length", len(arg))
    kv("Character pool size", pool)
    kv("Estimated entropy", f"{bits:.1f} bits")
    kv("Rating", rating)
    if arg.lower() in COMMON_PASSWORDS:
        warn("This is one of the most commonly used passwords.")
    if re.search(r"(.)\1{2,}", arg):
        warn("Contains a character repeated 3+ times.")
    info("\n  Rough estimate only. Long random passphrases + a password manager beat clever substitutions.")


@tool("crypto", "Secure password generator",
      "Generates random passwords with Python's cryptographically secure 'secrets' module. Length 8–128. Offline.",
      prompt="Length (default 20)", sample="16")
def t_pwgen(arg):
    n = int(arg) if arg.strip().isdigit() else 20
    n = max(8, min(128, n))
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    for i in range(3):
        while True:
            pw = "".join(secrets.choice(alphabet) for _ in range(n))
            if (any(c.islower() for c in pw) and any(c.isupper() for c in pw)
                    and any(c.isdigit() for c in pw) and any(c in "!@#$%^&*()-_=+" for c in pw)):
                break
        kv(f"Password {i + 1}", pw, 12)


@tool("crypto", "UUID / token generator",
      "Generates random UUIDv4 values plus URL-safe and hex tokens from the 'secrets' module. Offline.",
      prompt="How many UUIDs (default 3)", sample="3")
def t_uuid(arg):
    n = max(1, min(20, int(arg))) if arg.strip().isdigit() else 3
    for _ in range(n):
        kv("UUIDv4", uuid.uuid4(), 14)
    kv("Token (urlsafe)", secrets.token_urlsafe(24), 16)
    kv("Token (hex)", secrets.token_hex(16), 16)


@tool("crypto", "HMAC-SHA256 calculator",
      "Computes an HMAC-SHA256 signature. Format: key:message (split at the first colon). Offline.",
      prompt="key:message", sample="secretkey:hello")
def t_hmac(arg):
    key, sep, msg = arg.partition(":")
    if not sep or not key:
        err("Use the form key:message")
        return
    kv("HMAC-SHA256", hmac.new(key.encode(), msg.encode(), hashlib.sha256).hexdigest(), 14)


@tool("crypto", "Hash type identifier",
      "Guesses likely hash algorithms from a hash's length, charset and prefix. Many algorithms share a length, "
      "so treat it as a hint. Offline.",
      prompt="Hash string", sample=hashlib.sha256(b"hello").hexdigest())
def t_hashid(arg):
    h = arg.strip()
    if not h:
        warn("Nothing entered.")
        return
    by_len = {32: ["MD5", "NTLM", "MD4"], 40: ["SHA-1", "RIPEMD-160"], 56: ["SHA-224", "SHA3-224"],
              64: ["SHA-256", "SHA3-256", "BLAKE2s", "Keccak-256"], 96: ["SHA-384", "SHA3-384"],
              128: ["SHA-512", "SHA3-512", "BLAKE2b"]}
    if re.fullmatch(r"\$2[abxy]?\$\d\d\$[./A-Za-z0-9]{53}", h):
        guess = ["bcrypt"]
    elif h.startswith("$argon2"):
        guess = ["Argon2"]
    elif h.startswith("$6$"):
        guess = ["SHA-512 crypt"]
    elif h.startswith("$5$"):
        guess = ["SHA-256 crypt"]
    elif h.startswith("$1$"):
        guess = ["MD5 crypt (obsolete)"]
    elif re.fullmatch(r"[0-9a-fA-F]+", h):
        guess = by_len.get(len(h), [])
    else:
        guess = []
    kv("Length", len(h))
    kv("Likely algorithms", ", ".join(guess) or "No match")


# ═════════════════════════════ DATA & TEXT ═════════════════════════════════

@tool("data", "Timestamp converter",
      "Converts Unix epoch (seconds or milliseconds) to UTC/local time, or an ISO date to epoch. Blank = now. Offline.",
      prompt="Epoch or ISO date (blank = now)", sample="1700000000")
def t_timestamp(arg):
    a = arg.strip()
    try:
        if not a:
            ts = time.time()
        elif re.fullmatch(r"-?\d+(\.\d+)?", a):
            ts = float(a)
            if abs(ts) > 1e11:
                ts /= 1000
        else:
            dt = datetime.fromisoformat(a.replace("Z", "+00:00"))
            ts = (dt if dt.tzinfo else dt.replace(tzinfo=dt_tz.utc)).timestamp()
        utc = datetime.fromtimestamp(ts, dt_tz.utc)
    except (ValueError, OverflowError, OSError):
        err("Could not parse that value as an epoch or ISO date.")
        return
    kv("Epoch (seconds)", int(ts))
    kv("UTC", utc.isoformat())
    kv("Local", utc.astimezone().isoformat())


@tool("data", "JSON validator / pretty-printer",
      "Validates JSON and prints it formatted with sorted keys. Reports the line/column of any error. Offline.",
      prompt="JSON text", sample='{"tool":"The Shadow","version":3.1,"tags":["osint","defense"]}')
def t_json(arg):
    try:
        data = json.loads(arg)
    except json.JSONDecodeError as exc:
        err(f"Invalid JSON: {exc.msg} (line {exc.lineno}, col {exc.colno})")
        return
    kv("Valid JSON", f"yes (top-level {type(data).__name__})")
    print(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))


@tool("data", "Regex tester",
      "Tests a regular expression against text. Format: pattern ::: text. Lists matches and capture groups. Offline.",
      prompt="pattern ::: text", sample=r"(\d+)-(\w+) ::: order 42-alpha and 7-beta")
def t_regex(arg):
    pat, sep, text = arg.partition(":::")
    if not sep:
        err("Use the form: pattern ::: text")
        return
    try:
        rx = re.compile(pat.strip())
    except re.error as exc:
        err(f"Bad pattern: {exc}")
        return
    matches = list(rx.finditer(text.strip()))
    kv("Matches", len(matches))
    for i, m in enumerate(matches[:50], 1):
        kv(f"#{i}", f"{m.group(0)!r} at {m.start()}-{m.end()}  groups={m.groups()}", 6)


@tool("data", "Defang / refang indicators",
      "Makes URLs, IPs and emails safe to share in reports (http→hxxp, . → [.]) and reverses it. Offline.",
      prompt="Text", sample="http://malicious.example.com/payload 192.0.2.10")
def t_defang(arg):
    d = arg.replace("http", "hxxp").replace("://", "[://]").replace(".", "[.]").replace("@", "[@]")
    r = (d.replace("hxxp", "http").replace("[://]", "://").replace("[.]", ".").replace("[@]", "@"))
    kv("Defanged", d, 10)
    kv("Refanged", r, 10)


IOC_PATTERNS = [
    ("IPv4", r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"),
    ("URL", r"(?:https?|hxxps?)://[^\s<>\"']+"),
    ("Email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    ("Domain", r"\b(?:[A-Za-z0-9-]+\.)+(?:com|net|org|io|info|biz|xyz|ru|cn|ph|gov|edu|co|me|top)\b"),
    ("SHA-256", r"\b[a-fA-F0-9]{64}\b"),
    ("SHA-1", r"\b[a-fA-F0-9]{40}\b"),
    ("MD5", r"\b[a-fA-F0-9]{32}\b"),
    ("CVE", r"\bCVE-\d{4}-\d{4,7}\b"),
]


@tool("data", "IOC extractor",
      "Pulls indicators (IPs, URLs, emails, domains, hashes, CVE IDs) out of pasted text such as alerts or "
      "reports. Heuristic. Offline.",
      prompt="Text to scan",
      sample=("Alert: host 192.0.2.44 contacted http://bad.example.com/a.php; mail from ops@example.org. "
              f"Hash {hashlib.sha256(b'sample').hexdigest()} relates to CVE-2021-44228."))
def t_ioc(arg):
    found_any = False
    for label, pat in IOC_PATTERNS:
        hits = sorted(set(re.findall(pat, arg, re.I if label == "CVE" else 0)))
        if hits:
            found_any = True
            kv(label, clip(", ".join(hits), 80), 10)
    if not found_any:
        warn("No indicators found.")


@tool("data", "Number base converter",
      "Converts a number between decimal, hex, binary and octal. Accepts 0x / 0b / 0o prefixes. Offline.",
      prompt="Number (e.g. 255, 0xFF, 0b1010)", sample="255")
def t_baseconv(arg):
    s = arg.strip()
    try:
        n = int(s, 0)
    except ValueError:
        try:
            n = int(s, 10)
        except ValueError:
            err("Not a valid integer.")
            return
    kv("Decimal", n, 10)
    kv("Hex", hex(n), 10)
    kv("Binary", bin(n), 10)
    kv("Octal", oct(n), 10)
    if 32 <= n < 127:
        kv("ASCII", chr(n), 10)


@tool("data", "MAC address analyzer",
      "Validates a MAC address, shows common notations and tells you whether it is unicast/multicast and "
      "universal/locally administered (randomized). Offline.",
      prompt="MAC address", sample="00:1A:2B:3C:4D:5E")
def t_mac(arg):
    if re.search(r"[^0-9A-Fa-f:.\-\s]", arg):
        err("Invalid characters in MAC address.")
        return
    h = re.sub(r"[^0-9A-Fa-f]", "", arg).lower()
    if len(h) != 12:
        err("A MAC address has 12 hex digits.")
        return
    first = int(h[:2], 16)
    pairs = [h[i:i + 2] for i in range(0, 12, 2)]
    kv("Colon", ":".join(pairs), 16)
    kv("Dash", "-".join(pairs), 16)
    kv("Cisco dotted", ".".join(h[i:i + 4] for i in range(0, 12, 4)), 16)
    kv("OUI (vendor prefix)", ":".join(pairs[:3]), 16)
    kv("Cast type", "multicast" if first & 1 else "unicast", 16)
    kv("Administration", "locally administered (often randomized)" if first & 2 else "universally administered", 16)
    info("\n  Vendor names: look up the OUI at https://standards-oui.ieee.org/")


# ═════════════════════════════ SYSTEM & SESSION ════════════════════════════

@tool("sys", "USB device inspector",
      "Lists connected USB devices (lsusb / system_profiler / PowerShell). Inventory only: no unlocking, "
      "password guessing, or modification. Kali: sudo apt install usbutils.")
def t_usb(arg):
    if os.name == "nt":
        cmd = ["powershell", "-NoProfile", "-Command",
               "Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -like 'USB*'} | "
               "Select Status,Class,FriendlyName,InstanceId | Format-Table -AutoSize"]
    elif sys.platform == "darwin":
        cmd = ["system_profiler", "SPUSBDataType"]
    else:
        cmd = ["lsusb"]
    if not shutil.which(cmd[0]):
        warn("USB listing utility not found. On Kali/Debian: sudo apt install usbutils")
        return
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=12)
        print((res.stdout or res.stderr or "No USB devices reported.")[:12000])
    except (OSError, subprocess.TimeoutExpired) as exc:
        err(f"USB inventory error: {exc}")
    print(paint("  Inventory only: no device unlocking, password guessing, or modification.", DIM))


def copy_clipboard(value):
    try:
        if os.name == "nt":
            subprocess.run(["clip"], input=value, text=True, check=True, timeout=3)
            return True
        if sys.platform == "darwin" and shutil.which("pbcopy"):
            subprocess.run(["pbcopy"], input=value, text=True, check=True, timeout=3)
            return True
        for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
            if shutil.which(cmd[0]):
                subprocess.run(cmd, input=value, text=True, check=True, timeout=3)
                return True
    except (OSError, subprocess.SubprocessError):
        pass
    return False


class LocalPage(BaseHTTPRequestHandler):
    def do_GET(self):
        body = (b"<!doctype html><title>THE SHADOW</title><h1>THE SHADOW // LOCAL NODE</h1>"
                b"<p>Localhost server is running on this computer only.</p>")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@tool("sys", "Localhost server (start + copy local link)",
      "Starts a tiny web page bound to 127.0.0.1 only (never exposed to your network), copies the link to your "
      "clipboard, and stops when you press ENTER. In test mode it requests its own page and shuts down.",
      prompt="Port (default 8000)", sample="8765")
def t_localhost(arg):
    global LOCAL_SERVER
    if LOCAL_SERVER:
        warn("Server is already running.")
        return
    raw = arg.strip() or "8000"
    if not raw.isdigit() or not 1024 <= int(raw) <= 65535:
        err("Use a port between 1024 and 65535.")
        return
    port = int(raw)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), LocalPage)
    except OSError as exc:
        err(f"Could not start server: {exc}")
        return
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    LOCAL_SERVER = server
    url = f"http://127.0.0.1:{port}/"
    print(paint(f"\n  LOCAL LINK: {url}", GREEN + BOLD))
    info("Bound to 127.0.0.1 only; not exposed to your network or the internet.")
    try:
        if TEST_MODE:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(url, timeout=3) as resp:
                kv("Self-test HTTP status", resp.status)
                if resp.status != 200:
                    err("Unexpected status from local server.")
        else:
            info("Clipboard: " + ("copied" if copy_clipboard(url) else "not available, copy the URL above"))
            input("\n  Press ENTER to stop the local server...")
    except (EOFError, KeyboardInterrupt):
        pass
    except OSError as exc:
        err(f"Self-test request failed: {exc}")
    finally:
        server.shutdown()
        server.server_close()
        LOCAL_SERVER = None
        print(paint("  Local server stopped.", DIM))


@tool("sys", "System information",
      "Shows OS, kernel, Python version, CPU count, disk usage and terminal size of this machine. Local only.")
def t_sysinfo(arg):
    total, used, free = shutil.disk_usage("/")
    kv("Hostname", socket.gethostname())
    kv("OS", platform.platform())
    kv("Architecture", platform.machine())
    kv("Python", platform.python_version())
    kv("CPU cores", os.cpu_count())
    kv("User", getpass.getuser())
    kv("Disk used / total", f"{used / 1e9:.1f} GB / {total / 1e9:.1f} GB ({free / 1e9:.1f} GB free)")
    kv("Terminal size", "{}x{}".format(*shutil.get_terminal_size((0, 0))))


@tool("sys", "Local listening ports",
      "Lists TCP/UDP ports currently listening on THIS machine (ss / netstat). Useful for spotting services "
      "you did not mean to expose.")
def t_listening(arg):
    if os.name == "nt":
        cmd = ["netstat", "-an"]
    elif shutil.which("ss"):
        cmd = ["ss", "-tuln"]
    elif shutil.which("netstat"):
        cmd = ["netstat", "-tuln"]
    else:
        warn("Neither ss nor netstat is installed.")
        return
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
    for line in out.splitlines()[:60]:
        info(line[:110])


@tool("sys", "Security dashboard / diagnostic counter",
      "Shows how many tool runs completed successfully this session and how many tools are loaded.")
def t_dashboard(arg):
    total = sum(len(c["tools"]) for c in CATEGORIES.values())
    kv("Checks completed (session)", SESSION_PENETRATION_COUNT, 30)
    kv("Tools loaded", total, 30)
    for cid, title in CAT_ORDER:
        kv(f"  {title}", len(CATEGORIES[cid]["tools"]), 30)
    info("\n  This counter records successful diagnostic/lookup runs, not intrusions.")
    warn("Brute-force functionality is not included.")


@tool("sys", "Save last report to a file",
      "Saves the output of the previous tool run to ~/shadow_reports/ as a timestamped .txt file.")
def t_export(arg):
    if not LAST_REPORT.strip():
        warn("Nothing to save yet. Run a tool first.")
        return
    folder = os.path.expanduser("~/shadow_reports")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"shadow_report_{datetime.now():%Y%m%d_%H%M%S}.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"{APP_NAME} {VERSION} report — {datetime.now():%Y-%m-%d %H:%M:%S}\n\n{LAST_REPORT}")
    kv("Saved to", path, 10)


t_export._no_capture = True

# ═════════════════════════════ menus, help, self-test ══════════════════════

def show_help(tools, idx=None) -> None:
    for i in (range(len(tools)) if idx is None else [idx]):
        t = tools[i]
        print(paint(f"  {i + 1:02}  {t.name}", BOLD + CYAN) + (paint("   [needs internet]", YELLOW) if t.network else ""))
        for line in textwrap.wrap(t.help, 72):
            print("      " + line)
        print("      Input    : " + (t.prompt or "none"))
        print("      Test data: " + (("(hidden)" if t.secret else clip(t.sample, 60)) if t.prompt else "none needed"))
        print()


def self_test(pairs) -> None:
    ans = input("  Include tests that use the internet? (y/N): ").strip().lower() == "y"
    print()
    passed = failed = skipped = 0
    for label, t in pairs:
        if t.network and not ans:
            status, secs = "SKIP", 0.0
            skipped += 1
        else:
            print(paint(f"  running {label} ...", DIM), end="\r", flush=True)
            status, secs = run_tool(t, test=True, quiet=True)
            passed += status == "PASS"
            failed += status == "FAIL"
        color = {"PASS": GREEN, "FAIL": RED, "SKIP": YELLOW}[status]
        print(f"  {paint(status, color)}  {label:<8} {t.name:<46} {secs:5.2f}s")
    print(paint(f"\n  Result: {passed} passed, {failed} failed, {skipped} skipped", BOLD + WHITE))
    if failed:
        warn("FAIL usually means a missing dependency (requests / phonenumbers) or no internet.")


def category_menu(cid: str) -> None:
    cat = CATEGORIES[cid]
    tools = cat["tools"]
    while True:
        clear_screen()
        header(False)
        rows = [(cat["title"], BOLD + MAGENTA), ("", "")]
        for i, t in enumerate(tools, 1):
            rows.append((f"{i:02}  {t.name}{' *' if t.network else ''}", WHITE))
        rows += [("", ""),
                 ("NNt  run tool NN with TEST DATA", CYAN),
                 ("98   self-test every tool here", CYAN),
                 ("99   help info for each tool  (99 05 = one tool)", CYAN),
                 ("00   back          * needs internet", YELLOW)]
        print()
        print_block(rows)
        choice = input(paint("\n  shadow@system  Select: ", GREEN)).strip().lower()
        if choice in ("0", "00", "b", "back"):
            return
        m = re.fullmatch(r"99\s*(\d{1,2})?", choice)
        if m:
            idx = int(m.group(1)) - 1 if m.group(1) else None
            if idx is not None and not 0 <= idx < len(tools):
                warn("No such tool number.")
                time.sleep(0.9)
                continue
            clear_screen()
            header(False)
            print(paint(f"\n  HELP // {cat['title']}\n", BOLD + MAGENTA))
            show_help(tools, idx)
            pause()
            continue
        if choice == "98":
            clear_screen()
            header(False)
            print(paint(f"\n  SELF-TEST // {cat['title']}\n", BOLD + MAGENTA))
            self_test([(f"{cid}.{i:02}", t) for i, t in enumerate(tools, 1)])
            pause()
            continue
        m = re.fullmatch(r"(\d{1,2})\s*(t?)", choice)
        if m and 1 <= int(m.group(1)) <= len(tools):
            t = tools[int(m.group(1)) - 1]
            clear_screen()
            header(False)
            print(paint(f"\n  {t.name.upper()}", BOLD + CYAN))
            run_tool(t, test=bool(m.group(2)))
            pause()
        else:
            warn("Invalid selection.")
            time.sleep(0.9)


def main_menu() -> None:
    while True:
        clear_screen()
        header(True)
        rows = [("MAIN MENU // NIGHTFALL", BOLD + MAGENTA), ("", "")]
        for n, (cid, title) in enumerate(CAT_ORDER, 1):
            rows.append((f"[{n:02}]  {title:<22} {len(CATEGORIES[cid]['tools']):>2} tools", CYAN))
        rows += [("", ""),
                 ("[98]  Self-test every tool with test data", WHITE),
                 ("[99]  Help info for every tool", WHITE),
                 ("[00]  Exit The Shadow", YELLOW)]
        print()
        print_block(rows)
        choice = input(paint("\n  shadow@system  Select option: ", GREEN)).strip()
        if choice in ("0", "00"):
            print(paint("\n  Closing The Shadow. Stay safe.\n", CYAN))
            return
        if choice == "98":
            clear_screen()
            header(False)
            print(paint("\n  GLOBAL SELF-TEST\n", BOLD + MAGENTA))
            self_test([(f"{cid}.{i:02}", t) for cid, _ in CAT_ORDER for i, t in enumerate(CATEGORIES[cid]["tools"], 1)])
            pause()
        elif choice == "99":
            for cid, title in CAT_ORDER:
                clear_screen()
                header(False)
                print(paint(f"\n  HELP // {title}\n", BOLD + MAGENTA))
                show_help(CATEGORIES[cid]["tools"])
                if input(paint("  ENTER = next category, q = stop: ", DIM)).strip().lower() == "q":
                    break
        elif choice.isdigit() and 1 <= int(choice) <= len(CAT_ORDER):
            category_menu(CAT_ORDER[int(choice) - 1][0])
        else:
            warn("Invalid option. Choose one of the listed numbers.")
            time.sleep(0.9)


def main() -> None:
    clear_screen()
    header("force")
    print()
    loading("Booting The Shadow", 2.0)
    main_menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(paint("\n\n  Interrupted. The Shadow is closing.\n", YELLOW))
