#!/usr/bin/env python3
"""
THE SHADOW — privacy-respecting OSINT utility
Made By: Elijah Atienza
Company: tokemekiai
Stand: CEO

Only performs lookups against public information services and public profile URLs.
Phone-number analysis is metadata-only: it does not locate or track a person's device.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import sys
import time
import urllib.parse
import webbrowser
from datetime import datetime
from typing import Any

try:
    import requests
except ImportError:
    requests = None

try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, timezone
except ImportError:
    phonenumbers = None
    carrier = geocoder = timezone = None


APP_NAME = "THE SHADOW"
VERSION = "3.0"
VERSION_NAME = "NIGHTFALL"
SESSION_PENETRATION_COUNT = 0
LOCAL_SERVER = None
CREATOR = "Elijah Atienza"
COMPANY = "tokemekiai"
STAND = "CEO"
TIMEOUT = 12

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


def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"


def paint(text: str, color: str) -> str:
    return f"{color}{text}{RESET}" if supports_color() else text


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def loading(message: str = "Starting The Shadow", duration: float = 1.8) -> None:
    """Small animated runner; the screen is cleared when the animation finishes."""
    frames = ["[>    ]", "[=>   ]", "[==>  ]", "[===> ]", "[====>]"]
    end = time.monotonic() + duration
    i = 0
    while time.monotonic() < end:
        frame = frames[i % len(frames)]
        print(f"\r{paint('◆', CYAN)} {message:<28} {paint(frame, MAGENTA)}", end="", flush=True)
        time.sleep(0.12)
        i += 1
    print("\r" + " " * (len(message) + 24) + "\r", end="", flush=True)
    clear_screen()


def header() -> None:
    arch = r"""
                 /\                 
                /  \                
               / /\ \               
              / ____ \              
             /_/    \_\             
    """
    print(paint(arch, CYAN))
    print(paint("  T H E   S H A D O W", BOLD + WHITE))
    print(paint("  OSINT + DEFENSIVE SECURITY CONSOLE", DIM))
    print(paint("  Made By: Elijah Atienza  |  Company: tokemekiai  |  Stand: CEO", BLUE))
    print(paint(f"  Version {VERSION} {VERSION_NAME}  •  Checks: {SESSION_PENETRATION_COUNT}  •  {datetime.now():%Y-%m-%d %H:%M}", DIM))
    print(paint("  " + "─" * 66, CYAN))


def pause() -> None:
    input(paint("\n  Press ENTER to return to menu...", DIM))


def require_requests() -> bool:
    if requests is None:
        print(paint("  Missing dependency: requests. Run: pip install -r requirements.txt", RED))
        return False
    return True


def safe_request(url: str) -> Any:
    if not require_requests():
        return None
    try:
        response = requests.get(
            url,
            timeout=TIMEOUT,
            headers={"User-Agent": f"TheShadow/{VERSION} (public information lookup)"},
        )
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        print(paint(f"  Network/API error: {exc}", RED))
        return None


def show_json(data: dict[str, Any]) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def lookup_ip() -> None:
    print(paint("\n  IP ADDRESS INFORMATION", BOLD + CYAN))
    target = input("  Enter an IP address (blank = your public IP): ").strip()
    if not target:
        response = safe_request("https://api.ipify.org?format=json")
        if not response:
            return
        target = response.json().get("ip", "")
        print(f"  Detected public IP: {target}")

    import ipaddress
    try:
        parsed = ipaddress.ip_address(target)
    except ValueError:
        print(paint("  That is not a valid IPv4 or IPv6 address.", RED))
        return
    if parsed.is_private or parsed.is_loopback or parsed.is_link_local:
        print(paint("  This is a private/local address; public geolocation is unavailable.", YELLOW))
        return

    response = safe_request(f"https://ipwho.is/{urllib.parse.quote(target, safe=':')}")
    if not response:
        return
    data = response.json()
    if not data.get("success", False):
        print(paint(f"  Lookup failed: {data.get('message', 'Unknown API error')}", RED))
        return
    connection = data.get("connection") or {}
    tz = data.get("timezone") or {}
    fields = {
        "IP": data.get("ip"),
        "Type": data.get("type"),
        "Country": data.get("country"),
        "Country code": data.get("country_code"),
        "Region": data.get("region"),
        "City": data.get("city"),
        "Postal code": data.get("postal"),
        "Continent": data.get("continent"),
        "Coordinates (approx.)": f"{data.get('latitude')}, {data.get('longitude')}",
        "ISP": connection.get("isp"),
        "Organization": connection.get("org"),
        "ASN": connection.get("asn"),
        "Timezone": tz.get("id"),
        "Map": f"https://www.google.com/maps?q={data.get('latitude')},{data.get('longitude')}",
    }
    for key, value in fields.items():
        print(f"  {paint(key + ':', GREEN):27} {value}")
    record_check()
    print(paint("\n  Note: IP geolocation is approximate and usually identifies a network, not a person or exact address.", YELLOW))


def my_public_ip() -> None:
    print(paint("\n  YOUR PUBLIC IP", BOLD + CYAN))
    response = safe_request("https://api.ipify.org?format=json")
    if response:
        print(f"  Public IP: {paint(response.json().get('ip', 'Unknown'), GREEN)}")


def phone_analysis(selected: int | None = None) -> None:
    print(paint("\n  PHONE NUMBER INTELLIGENCE — METADATA ONLY", BOLD + CYAN))
    if phonenumbers is None:
        print(paint("  Missing dependency: phonenumbers. Run: pip install -r requirements.txt", RED))
        return
    raw = input("  Phone number (include country code, e.g. +639171234567): ").strip()
    if not raw:
        return
    try:
        number = phonenumbers.parse(raw, None)
    except phonenumbers.NumberParseException as exc:
        print(paint(f"  Could not parse number: {exc}", RED))
        return

    valid = phonenumbers.is_valid_number(number)
    possible = phonenumbers.is_possible_number(number)
    kind = phonenumbers.number_type(number)
    type_names = {
        phonenumbers.PhoneNumberType.FIXED_LINE: "Fixed line",
        phonenumbers.PhoneNumberType.MOBILE: "Mobile",
        phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "Fixed line or mobile",
        phonenumbers.PhoneNumberType.TOLL_FREE: "Toll-free",
        phonenumbers.PhoneNumberType.PREMIUM_RATE: "Premium rate",
        phonenumbers.PhoneNumberType.SHARED_COST: "Shared cost",
        phonenumbers.PhoneNumberType.VOIP: "VoIP",
        phonenumbers.PhoneNumberType.PERSONAL_NUMBER: "Personal number",
        phonenumbers.PhoneNumberType.PAGER: "Pager",
        phonenumbers.PhoneNumberType.UAN: "UAN",
        phonenumbers.PhoneNumberType.VOICEMAIL: "Voicemail",
        phonenumbers.PhoneNumberType.UNKNOWN: "Unknown",
    }
    e164 = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)
    national = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.NATIONAL)
    international = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    rfc3966 = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.RFC3966)
    region = phonenumbers.region_code_for_number(number)
    details = [
        ("01. Parsed successfully", "Yes"),
        ("02. Valid numbering-plan number", str(valid)),
        ("03. Possible number length", str(possible)),
        ("04. Number category", type_names.get(kind, "Unknown")),
        ("05. International format", international),
        ("06. National format", national),
        ("07. E.164 format", e164),
        ("08. RFC3966 format", rfc3966),
        ("09. Country calling code", f"+{number.country_code}"),
        ("10. Region code", region),
        ("11. Geographic description", geocoder.description_for_number(number, "en") or "Not available"),
        ("12. Carrier label (may be outdated)", carrier.name_for_number(number, "en") or "Not available"),
        ("13. Time-zone possibilities", ", ".join(timezone.time_zones_for_number(number)) or "Not available"),
        ("14. National significant number", str(number.national_number)),
        ("15. Extension", number.extension or "None"),
        ("16. Number can be dialed from region", str(phonenumbers.can_be_internationally_dialled(number))),
        ("17. Number is geographically assigned", str(phonenumbers.is_number_geographical(number)) if hasattr(phonenumbers, "is_number_geographical") else "Not exposed by this library version"),
    ]
    if selected is None:
        for label, value in details:
            print(f"  {paint(label + ':', GREEN):39} {value}")
    elif 0 <= selected < len(details):
        label, value = details[selected]
        print(f"  {paint(label + ':', GREEN):39} {value}")
    print(paint("\n  Privacy note: these are numbering-plan details, not subscriber identity, live location, owner records, or device tracking.", YELLOW))


def username_search() -> None:
    print(paint("\n  PUBLIC USERNAME CHECK", BOLD + CYAN))
    username = input("  Username: ").strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", username):
        print(paint("  Use 1–40 letters, numbers, dots, underscores, or hyphens.", RED))
        return
    if not require_requests():
        return
    print(paint("  Checking public profile URLs (HTTP results can be false positives)...\n", DIM))
    for name, template in SOCIAL_SITES:
        url = template.format(urllib.parse.quote(username, safe="._-"))
        try:
            response = requests.get(
                url, timeout=8, allow_redirects=True,
                headers={"User-Agent": f"TheShadow/{VERSION}"},
            )
            # Do not claim existence based only on status 200; sites may return generic pages.
            status = "URL responds" if response.status_code == 200 else f"HTTP {response.status_code}"
            print(f"  {name:14} {paint(status, GREEN if response.status_code == 200 else YELLOW)}  {url}")
        except requests.RequestException:
            print(f"  {name:14} {paint('No response / blocked', DIM)}  {url}")
    print(paint("\n  Verify each result manually; platforms may block automated checks or show generic pages.", YELLOW))


def phone_menu() -> None:
    while True:
        clear_screen()
        header()
        print(paint("\n  PHONE NUMBER TOOLKIT", BOLD + MAGENTA))
        items = [
            "01  Full phone metadata report (17 checks)",
            "02  Validate number and possible length",
            "03  Convert to E.164 format",
            "04  Convert to international format",
            "05  Convert to national format",
            "06  Show country / region code",
            "07  Show carrier label",
            "08  Show geographic numbering description",
            "09  Show possible time zones",
            "10  Identify line type (mobile, fixed, VoIP, etc.)",
            "11  Show RFC3966 dial string",
            "12  Check international dialability",
            "13  Show national significant number",
            "14  Show extension, if present",
            "15  Explain what phone lookup cannot reveal",
        ]
        for item in items:
            print(f"  {paint(item, WHITE)}")
        print(f"\n  {paint('00  Back to main menu', YELLOW)}")
        choice = input(paint("\n  Select: ", CYAN)).strip()
        if choice == "00":
            return
        if choice == "15":
            print("\n  A phone number alone cannot reliably reveal a person's live GPS location,")
            print("  home address, identity, messages, call history, or device activity.")
            print("  This tool intentionally does not attempt to obtain private subscriber data.")
            pause()
            continue
        if choice == "01":
            phone_analysis()
            pause()
        elif choice in {f"{i:02}" for i in range(2, 15)}:
            # Each numbered entry runs its corresponding individual check.
            phone_analysis(selected=int(choice) - 1)
            pause()
        else:
            print(paint("  Invalid selection.", RED))
            time.sleep(0.8)



def record_check():
    global SESSION_PENETRATION_COUNT
    SESSION_PENETRATION_COUNT += 1


def safe_ip_diagnostics():
    print(paint("\n  SAFE IP / HOST DIAGNOSTICS", BOLD + CYAN))
    host = input("  Hostname or IP you own / are authorized to test: ").strip()
    if not host:
        return
    host = host.removeprefix("https://").removeprefix("http://").split("/")[0].split(":")[0]
    if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", host):
        print(paint("  Invalid host input.", RED))
        return
    try:
        addresses = sorted({x[4][0] for x in socket.getaddrinfo(host, None)})
        print("  DNS addresses: " + ", ".join(addresses))
        record_check()
    except socket.gaierror as exc:
        print(paint(f"  DNS lookup failed: {exc}", YELLOW))
        return
    print("\n  TCP reachability only (no login attempts):")
    for port in (22, 80, 443, 8080):
        try:
            with socket.create_connection((host, port), timeout=1.5):
                print(f"  {port}: OPEN")
                record_check()
        except OSError:
            print(f"  {port}: closed / filtered / no response")
    print(paint("  Basic connectivity check only; not a vulnerability scan.", YELLOW))


def usb_inventory():
    print(paint("\n  USB DEVICE INSPECTOR", BOLD + CYAN))
    if os.name == "nt":
        cmd = ["powershell", "-NoProfile", "-Command",
               "Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -like 'USB*'} | Select Status,Class,FriendlyName,InstanceId | Format-Table -AutoSize"]
    elif sys.platform == "darwin":
        cmd = ["system_profiler", "SPUSBDataType"]
    else:
        cmd = ["lsusb"]
    if not shutil.which(cmd[0]):
        print(paint("  USB listing utility not found. On Kali/Debian: sudo apt install usbutils", YELLOW))
        return
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=12)
        print((result.stdout or result.stderr or "No USB devices reported.")[:12000])
        if result.returncode == 0:
            record_check()
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(paint(f"  USB inventory error: {exc}", RED))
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
        body = b"<!doctype html><title>THE SHADOW</title><h1>THE SHADOW // LOCAL NODE</h1><p>Localhost server is running on this computer only.</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def localhost_server_tool():
    global LOCAL_SERVER
    print(paint("\n  LOCALHOST SERVER TOOL", BOLD + CYAN))
    if LOCAL_SERVER:
        print(paint("  Server is already running.", YELLOW))
        return
    raw = input("  Port (default 8000): ").strip() or "8000"
    if not raw.isdigit() or not 1024 <= int(raw) <= 65535:
        print(paint("  Use a port between 1024 and 65535.", RED))
        return
    port = int(raw)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), LocalPage)
    except OSError as exc:
        print(paint(f"  Could not start server: {exc}", RED))
        return
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    LOCAL_SERVER = server
    url = f"http://127.0.0.1:{port}/"
    print(paint(f"\n  LOCAL LINK: {url}", GREEN + BOLD))
    print("  Bound to 127.0.0.1 only; not exposed to your network or the internet.")
    print("  Clipboard: " + ("copied" if copy_clipboard(url) else "not available — copy the URL above"))
    try:
        input("\n  Press ENTER to stop the local server...")
    except (EOFError, KeyboardInterrupt):
        pass
    server.shutdown()
    server.server_close()
    LOCAL_SERVER = None
    print(paint("  Local server stopped.", DIM))


def security_dashboard():
    print(paint("\n  SECURITY DASHBOARD", BOLD + CYAN))
    print(f"  Authorized diagnostic checks completed this session: {SESSION_PENETRATION_COUNT}")
    print("  This counter records DNS/TCP/USB checks, not successful intrusions.")
    print(paint("  Brute-force functionality is not included.", YELLOW))


def export_note() -> None:
    print(paint("\n  EXPORT", BOLD + CYAN))
    print("  Reports are displayed in the terminal in this version.")
    print("  You can save terminal output with: python the_shadow.py > report.txt")
    print("  JSON export can be added to a specific lookup when you choose its workflow.")


def menu() -> None:
    options = [
        ("01", "IP address information lookup"),
        ("02", "Show your public IP address"),
        ("03", "Phone number toolkit (metadata only)"),
        ("04", "Public username profile checker"),
        ("05", "Export / save report help"),
        ("06", "Safe IP / host diagnostics"),
        ("07", "USB device inspector"),
        ("08", "Localhost server — start + copy local link"),
        ("09", "Security dashboard / diagnostic counter"),
        ("00", "Exit The Shadow"),
    ]
    while True:
        clear_screen()
        header()
        print(paint("\n  MAIN MENU // NIGHTFALL", BOLD + MAGENTA))
        for number, label in options:
            print(f"  {paint(f'[{number}]', CYAN)}  {label}")
        choice = input(paint("\n  shadow@system  Select option: ", GREEN)).strip()
        actions = {
            "01": lookup_ip, "02": my_public_ip, "04": username_search,
            "05": export_note, "06": safe_ip_diagnostics, "07": usb_inventory,
            "08": localhost_server_tool, "09": security_dashboard,
        }
        if choice == "03":
            phone_menu()
        elif choice in actions:
            clear_screen()
            header()
            actions[choice]()
            pause()
        elif choice == "00":
            print(paint("\n  Closing The Shadow. Stay safe.\n", CYAN))
            break
        else:
            print(paint("  Invalid option. Choose one of the listed numbers.", RED))
            time.sleep(0.8)


def main() -> None:
    loading("Booting The Shadow", 2.0)
    menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(paint("\n\n  Interrupted. The Shadow is closing.\n", YELLOW))