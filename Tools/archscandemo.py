#!/usr/bin/env python3
"""
THE SHADOW — privacy-respecting OSINT & defensive diagnostics utility
Made By: Elijah Atienza
Company: tokemekiai
Stand: CEO

Only performs lookups against public information services, public profile URLs,
and local/authorized diagnostics. Phone-number analysis is metadata-only: it does
not locate or track a person's device.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import uuid
from datetime import datetime, timezone as dt_timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable

try:
    import requests
except ImportError:
    requests = None

try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, phonenumberutil, timezone
except ImportError:
    phonenumbers = None
    carrier = geocoder = timezone = None


APP_NAME = "THE SHADOW"
VERSION = "4.0"
VERSION_NAME = "ECLIPSE"
SESSION_PENETRATION_COUNT = 0
LOCAL_SERVER: ThreadingHTTPServer | None = None
CREATOR = "Elijah Atienza"
COMPANY = "tokemekiai"
STAND = "CEO"
TIMEOUT = 10
LAST_REPORT: dict[str, Any] = {
    "generated_at": None,
    "records": [],
}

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

ARCH_LOGO_LINES = [
    "                   -`                    ",
    "                  .o+`                   ",
    "                 `ooo/                   ",
    "                `+oooo:                  ",
    "               `+oooooo:                 ",
    "               -+oooooo+:                ",
    "             `/:-:++oooo+:               ",
    "            `/++++/+++++++:              ",
    "           `/++++++++++++++:             ",
    "          `/+++ooooooooooooo/`           ",
    "         ./ooosssso++osssssso+`          ",
    "        .oossssso-````/ossssss+`         ",
    "       -osssssso.      :ssssssso.        ",
    "      :osssssss/        /osssso+++.      ",
    "     /ossssssss/        +ssssooo/-       ",
    "   `/ossssso+/:-        -:/+osssso+-     ",
    "  `+sso+:-`                 `.-/+oso:    ",
    " `++:.                           `-/+/   ",
    " .`                                 `/   ",
]

SOCIAL_SITES = [
    ("GitHub", "[https://github.com/](https://github.com/){}"),
    ("GitLab", "[https://gitlab.com/](https://gitlab.com/){}"),
    ("Reddit", "[https://www.reddit.com/user/](https://www.reddit.com/user/){}"),
    ("Instagram", "[https://www.instagram.com/](https://www.instagram.com/){}"),
    ("TikTok", "[https://www.tiktok.com/](https://www.tiktok.com/)@{}"),
    ("X", "[https://x.com/](https://x.com/){}"),
    ("Pinterest", "[https://www.pinterest.com/](https://www.pinterest.com/){}"),
    ("Twitch", "[https://www.twitch.tv/](https://www.twitch.tv/){}"),
    ("YouTube", "[https://www.youtube.com/](https://www.youtube.com/)@{}"),
    ("Medium", "[https://medium.com/](https://medium.com/)@{}"),
    ("Dev.to", "[https://dev.to/](https://dev.to/){}"),
    ("Behance", "[https://www.behance.net/](https://www.behance.net/){}"),
    ("Dribbble", "[https://dribbble.com/](https://dribbble.com/){}"),
    ("SoundCloud", "[https://soundcloud.com/](https://soundcloud.com/){}"),
    ("Keybase", "[https://keybase.io/](https://keybase.io/){}"),
    ("Steam", "[https://steamcommunity.com/id/](https://steamcommunity.com/id/){}"),
    ("Roblox", "[https://www.roblox.com/user.aspx?username=](https://www.roblox.com/user.aspx?username=){}"),
    ("Chess.com", "[https://www.chess.com/member/](https://www.chess.com/member/){}"),
    ("Patreon", "[https://www.patreon.com/](https://www.patreon.com/){}"),
    ("Substack", "https://{}.substack.com"),
    ("Flickr", "[https://www.flickr.com/people/](https://www.flickr.com/people/){}"),
    ("Vimeo", "[https://vimeo.com/](https://vimeo.com/){}"),
    ("About.me", "[https://about.me/](https://about.me/){}"),
    ("Telegram", "[https://t.me/](https://t.me/){}"),
]

TOOL_DESCRIPTIONS: dict[str, str] = {
    "01": "IP Address Info: Queries public geolocation, ASN, ISP, and map link for IPv4/IPv6.",
    "02": "Public IP Check: Shows your current public IP address reported by ipify.",
    "03": "Phone Toolkit (30+ Checks): Metadata parsing, validation, formatting, and public URL checks.",
    "04": "Username Checker: Checks public profile URLs across popular social/developer platforms.",
    "05": "Export Session Data: Saves testable session records to JSON or CSV files.",
    "06": "Host & Port Check: Resolves DNS and tests TCP reachability on common ports.",
    "07": "USB Inspector: Lists connected USB devices using platform utilities (lsusb / PowerShell).",
    "08": "Localhost Server: Starts a local 127.0.0.1 HTTP server and copies its local link.",
    "09": "Security Dashboard: Shows session check counters and authorized-use scope notes.",
    "10": "Network & OS Suite (30+ Tools): Local interfaces, DNS, headers, hashes, and encoding checks.",
    "99": "Help & Info (99): Displays testable documentation and usage info for every menu and sub-tool.",
}

PHONE_SUBTOOL_INFO: dict[str, str] = {
    "01": "Full Phone Report: Runs all 30 numbering-plan, formatting, and public link checks.",
    "02": "Valid Number Check: Tests if the number matches official ITU/national numbering rules.",
    "03": "Possible Length Check: Tests if digit length is possible for the detected region.",
    "04": "E.164 Format: Formats number in standard +<country><subscriber> international notation.",
    "05": "International Format: Formats number with spaces/grouping for international dialing.",
    "06": "National Format: Formats number as commonly written within its home country.",
    "07": "RFC3966 URI: Produces a tel:+... URI string usable in links and dialers.",
    "08": "Country Calling Code: Extracts the numeric country code (e.g., +63, +1, +62).",
    "09": "ISO Region Code: Extracts two-letter ISO region code (e.g., PH, US, ID, GB).",
    "10": "Geographic Description: Shows regional/country description from phonenumbers geocoder.",
    "11": "Carrier Label: Shows carrier name from static prefix tables (may be outdated).",
    "12": "Time Zones: Lists time zone(s) associated with the region or prefix.",
    "13": "Number Category: Classifies mobile, fixed line, VoIP, toll-free, personal, UAN, etc.",
    "14": "National Significant #: Extracts subscriber/national digits without country prefix.",
    "15": "Extension Info: Shows any parsed phone extension if present.",
    "16": "Intl Dialability: Checks if the number can be dialed internationally.",
    "17": "Geographical Status: Checks whether the number is geographically bound.",
    "18": "Raw Digits Only: Strips non-digit characters to show pure numeric digits.",
    "19": "E.164 Digits Only: Shows E.164 value without the leading '+' sign.",
    "20": "WhatsApp Link (wa.me): Builds and checks [https://wa.me/](https://wa.me/)<digits> public link reachability.",
    "21": "Telegram Link (t.me): Builds and checks [https://t.me/](https://t.me/)<e164> public link reachability.",
    "22": "Viber Link (viber.click): Builds and checks [https://viber.click/](https://viber.click/)<digits> public link.",
    "23": "Signal Link Builder: Builds signal.me / tel URI reference (no private account query).",
    "24": "Truecaller Web URL: Builds public web search URL and checks HTTP response status.",
    "25": "Sync.me Web URL: Builds public web lookup URL and checks HTTP response status.",
    "26": "Whitepages Web URL: Builds public directory URL and checks HTTP response status.",
    "27": "YellowPages Web URL: Builds public directory URL and checks HTTP response status.",
    "28": "Reverse Search Queries: Generates search engine query strings for public OSINT.",
    "29": "Dialing Prefix Guide: Shows IDD/NDD dialing notes for the parsed region.",
    "30": "Privacy & Limits Note: Explains what phone metadata cannot reveal (GPS, SIM, identity).",
}

NET_SUBTOOL_INFO: dict[str, str] = {
    "01": "Hostname & Local IP: Prints system hostname and local IPv4/IPv6 addresses.",
    "02": "DNS A / AAAA Lookup: Resolves IPv4 and IPv6 records for a domain name.",
    "03": "Reverse DNS (PTR): Performs reverse pointer lookup on an IP address.",
    "04": "HTTP / HTTPS Headers: Fetches response status, server, and security headers.",
    "05": "TLS Certificate Info: Inspects server TLS protocol version and cipher suite.",
    "06": "Robots.txt Inspector: Fetches and previews /robots.txt for a target domain.",
    "07": "Security.txt Inspector: Checks /.well-known/security.txt for a target domain.",
    "08": "Common Web Ports Check: Tests TCP reachability on ports 21,22,25,53,80,443,8000,8080,8443.",
    "09": "CIDR Subnet Calculator: Calculates network, broadcast, mask, and host count for CIDR.",
    "10": "IPv4 / IPv6 Classifier: Inspects IP version, private/public/loopback/multicast flags.",
    "11": "WHOIS / RDAP Hint: Queries RDAP endpoint (where available) for domain/IP registration.",
    "12": "URL Parser & Inspector: Breaks down scheme, host, port, path, query params, and fragment.",
    "13": "URL Encoder / Decoder: Encodes or decodes percent-encoded strings.",
    "14": "Base64 Encoder / Decoder: Encodes or decodes UTF-8 text using Base64.",
    "15": "Hex Encoder / Decoder: Converts text to hexadecimal or decodes hex to text.",
    "16": "MD5 Hash Generator: Computes MD5 digest for text input.",
    "17": "SHA-1 Hash Generator: Computes SHA-1 digest for text input.",
    "18": "SHA-256 Hash Generator: Computes SHA-256 digest for text input.",
    "19": "SHA-512 Hash Generator: Computes SHA-512 digest for text input.",
    "20": "File SHA-256 Checker: Computes SHA-256 checksum of a local file path.",
    "21": "UUID v4 Generator: Generates random UUIDv4 identifiers.",
    "22": "Epoch Timestamp Converter: Converts Unix epoch seconds to UTC and local time.",
    "23": "JWT Payload Decoder: Decodes (without verifying signature) JWT header and payload JSON.",
    "24": "JSON Formatter / Validator: Pretty-prints or validates a JSON string.",
    "25": "Regex Tester: Tests a regular expression pattern against sample text.",
    "26": "Password Entropy Estimator: Estimates character pool and entropy bits for a sample string.",
    "27": "User-Agent Inspector: Parses/displays browser or custom User-Agent strings.",
    "28": "HTTP Status Code Lookup: Explains standard HTTP status codes (200, 301, 403, 404, 429, 500).",
    "29": "Common Service Ports Reference: Lists well-known ports (20-23, 53, 80, 110, 143, 443, 3306, 5432).",
    "30": "Kali Environment Check: Checks presence of common Kali/Linux CLI utilities.",
    "31": "Export Testable Dataset: Writes current session records to JSON/CSV for automated tests.",
}


def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"


def paint(text: str, color: str) -> str:
    return f"{color}{text}{RESET}" if supports_color() else text


def terminal_width() -> int:
    try:
        cols = shutil.get_terminal_size(fallback=(80, 24)).columns
        return max(40, cols)
    except OSError:
        return 80


def center_text(text: str, width: int | None = None) -> str:
    w = width if width is not None else terminal_width()
    if len(text) >= w:
        return text
    pad = (w - len(text)) // 2
    return (" " * pad) + text


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def record_check(category: str = "general", data: dict[str, Any] | None = None) -> None:
    global SESSION_PENETRATION_COUNT
    SESSION_PENETRATION_COUNT += 1
    LAST_REPORT["generated_at"] = datetime.now(dt_timezone.utc).isoformat()
    LAST_REPORT["records"].append(
        {
            "index": SESSION_PENETRATION_COUNT,
            "timestamp_utc": datetime.now(dt_timezone.utc).isoformat(),
            "category": category,
            "data": data if data is not None else {},
        }
    )


def loading(message: str = "Starting The Shadow", duration: float = 1.4) -> None:
    """Animated loader centered for Kali / wide terminals."""
    frames = ["[>        ]", "[=>       ]", "[==>      ]", "[===>     ]", "[====>    ]", "[=====>   ]", "[======>  ]", "[=======> ]", "[========>]"]
    end = time.monotonic() + duration
    i = 0
    w = terminal_width()
    while time.monotonic() < end:
        frame = frames[i % len(frames)]
        line = f"◆ {message:<26} {frame}"
        colored = f"{paint('◆', CYAN)} {paint(f'{message:<26}', WHITE)} {paint(frame, MAGENTA)}"
        pad = max(0, (w - len(line)) // 2)
        print("\r" + (" " * pad) + colored, end="", flush=True)
        time.sleep(0.09)
        i += 1
    print("\r" + (" " * w) + "\r", end="", flush=True)
    clear_screen()


def header() -> None:
    w = terminal_width()
    for line in ARCH_LOGO_LINES:
        print(center_text(paint(line, CYAN + BOLD), w))
    print()
    print(center_text(paint("T H E   S H A D O W", BOLD + WHITE), w))
    print(center_text(paint("OSINT + DEFENSIVE SECURITY CONSOLE (KALI EDITION)", DIM), w))
    print(center_text(paint(f"Made By: {CREATOR}  |  Company: {COMPANY}  |  Stand: {STAND}", BLUE), w))
    status_line = (
        f"Version {VERSION} {VERSION_NAME}  •  "
        f"Checks: {SESSION_PENETRATION_COUNT}  •  "
        f"{datetime.now():%Y-%m-%d %H:%M}"
    )
    print(center_text(paint(status_line, DIM), w))
    rule = "─" * min(70, w - 4)
    print(center_text(paint(rule, CYAN), w))


def pause() -> None:
    input(paint("\n  Press ENTER to return...", DIM))


def require_requests() -> bool:
    if requests is None:
        print(paint("  Missing dependency: requests. Run: pip install requests phonenumbers", RED))
        return False
    return True


def safe_request(url: str, timeout: int = TIMEOUT) -> Any:
    if not require_requests():
        return None
    try:
        response = requests.get(
            url,
            timeout=timeout,
            allow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
                )
            },
        )
        return response
    except requests.RequestException as exc:
        print(paint(f"  Network/API error: {exc}", RED))
        return None


def show_json(data: dict[str, Any]) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


def export_testable_data(custom_payload: dict[str, Any] | None = None) -> None:
    """Exports testable JSON and CSV records to disk."""
    print(paint("\n  EXPORT TESTABLE DATASET (JSON + CSV)", BOLD + CYAN))
    base_name = input("  Output base filename (default: shadow_test_data): ").strip() or "shadow_test_data"
    safe_base = re.sub(r"[^A-Za-z0-9_-]", "_", base_name)
    json_path = f"{safe_base}.json"
    csv_path = f"{safe_base}.csv"

    payload = custom_payload if custom_payload is not None else {
        "app": APP_NAME,
        "version": VERSION,
        "version_name": VERSION_NAME,
        "creator": CREATOR,
        "company": COMPANY,
        "stand": STAND,
        "generated_at_utc": datetime.now(dt_timezone.utc).isoformat(),
        "total_checks": SESSION_PENETRATION_COUNT,
        "records": LAST_REPORT["records"],
    }

    try:
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(payload, jf, indent=2, ensure_ascii=False, default=str)

        records = payload.get("records", [])
        with open(csv_path, "w", newline="", encoding="utf-8") as cf:
            writer = csv.writer(cf)
            writer.writerow(["index", "timestamp_utc", "category", "data_json"])
            for idx, rec in enumerate(records, start=1):
                writer.writerow(
                    [
                        rec.get("index", idx),
                        rec.get("timestamp_utc", ""),
                        rec.get("category", ""),
                        json.dumps(rec.get("data", {}), ensure_ascii=False, default=str),
                    ]
                )
        print(paint(f"  Saved JSON -> {os.path.abspath(json_path)}", GREEN))
        print(paint(f"  Saved CSV  -> {os.path.abspath(csv_path)}", GREEN))
        show_json(payload)
    except OSError as exc:
        print(paint(f"  Export failed: {exc}", RED))


def lookup_ip() -> None:
    print(paint("\n  IP ADDRESS INFORMATION", BOLD + CYAN))
    target = input("  Enter an IP address (blank = your public IP): ").strip()
    if not target:
        response = safe_request("[https://api.ipify.org?format=json](https://api.ipify.org?format=json)")
        if not response or response.status_code >= 400:
            return
        target = response.json().get("ip", "")
        print(f"  Detected public IP: {target}")

    try:
        parsed = ipaddress.ip_address(target)
    except ValueError:
        print(paint("  That is not a valid IPv4 or IPv6 address.", RED))
        return

    if parsed.is_private or parsed.is_loopback or parsed.is_link_local:
        print(paint("  This is a private/local address; public geolocation is unavailable.", YELLOW))
        return

    response = safe_request(f"[https://ipwho.is/](https://ipwho.is/){urllib.parse.quote(target, safe=':')}")
    if not response or response.status_code >= 400:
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
        "Map": f"[https://www.google.com/maps?q=](https://www.google.com/maps?q=){data.get('latitude')},{data.get('longitude')}",
    }
    for key, value in fields.items():
        print(f"  {paint(key + ':', GREEN):27} {value}")
    record_check("ip_lookup", fields)
    print(paint("\n  Note: IP geolocation is approximate and usually identifies a network, not a person.", YELLOW))


def my_public_ip() -> None:
    print(paint("\n  YOUR PUBLIC IP", BOLD + CYAN))
    response = safe_request("[https://api.ipify.org?format=json](https://api.ipify.org?format=json)")
    if response and response.status_code < 400:
        ip_val = response.json().get("ip", "Unknown")
        print(f"  Public IP: {paint(ip_val, GREEN)}")
        record_check("my_public_ip", {"public_ip": ip_val})


def _parse_phone_interactive(default_region: str = "PH") -> tuple[str, Any, str] | None:
    if phonenumbers is None:
        print(paint("  Missing dependency: phonenumbers. Run: pip install phonenumbers", RED))
        return None
    raw = input("  Phone number (e.g. +639171234567 or +6281234567890): ").strip()
    if not raw:
        print(paint("  Phone number cannot be empty.", RED))
        return None
    reg = input(f"  Default region code if no '+' prefix [{default_region}]: ").strip().upper() or default_region
    if not re.fullmatch(r"[A-Z]{2}", reg):
        reg = default_region
    try:
        number = phonenumbers.parse(raw, reg)
    except phonenumbers.NumberParseException as exc:
        print(paint(f"  Could not parse number: {exc}", RED))
        return None
    return raw, number, reg


def _phone_type_name(kind: int) -> str:
    if phonenumbers is None:
        return "Unknown"
    type_names = {
        phonenumberutil.PhoneNumberType.FIXED_LINE: "Fixed line",
        phonenumberutil.PhoneNumberType.MOBILE: "Mobile",
        phonenumberutil.PhoneNumberType.FIXED_LINE_OR_MOBILE: "Fixed line or mobile",
        phonenumberutil.PhoneNumberType.TOLL_FREE: "Toll-free",
        phonenumberutil.PhoneNumberType.PREMIUM_RATE: "Premium rate",
        phonenumberutil.PhoneNumberType.SHARED_COST: "Shared cost",
        phonenumberutil.PhoneNumberType.VOIP: "VoIP",
        phonenumberutil.PhoneNumberType.PERSONAL_NUMBER: "Personal number",
        phonenumberutil.PhoneNumberType.PAGER: "Pager",
        phonenumberutil.PhoneNumberType.UAN: "UAN",
        phonenumberutil.PhoneNumberType.VOICEMAIL: "Voicemail",
        phonenumberutil.PhoneNumberType.UNKNOWN: "Unknown",
    }
    return type_names.get(kind, f"Other ({kind})")


def _probe_url(label: str, url: str) -> dict[str, str]:
    resp = safe_request(url, timeout=7)
    if resp is None:
        return {"site": label, "url": url, "status": "Network/Dependency unavailable"}
    code = resp.status_code
    snippet = (resp.text or "")[:350].lower()
    if code == 200:
        if any(k in snippet for k in ("not found", "no results", "page isn't available", "user not found")):
            note = "Reachable (page indicates no public match)"
        else:
            note = "HTTP 200 (public endpoint responded)"
    elif code in (301, 302, 303, 307, 308):
        note = f"HTTP {code} -> {resp.url}"
    elif code in (401, 403, 429):
        note = f"HTTP {code} (blocked / auth / rate-limited)"
    elif code == 404:
        note = "HTTP 404 (not found)"
    else:
        note = f"HTTP {code}"
    return {"site": label, "url": url, "status": note}


def _build_phone_bundle(number: Any, reg: str) -> dict[str, Any]:
    valid = phonenumbers.is_valid_number(number)
    possible = phonenumbers.is_possible_number(number)
    kind = phonenumbers.number_type(number)
    e164 = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)
    national = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.NATIONAL)
    international = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    rfc3966 = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.RFC3966)
    region = phonenumbers.region_code_for_number(number) or reg
    geo_en = geocoder.description_for_number(number, "en") or "Not available"
    carrier_en = carrier.name_for_number(number, "en") or "Not available"
    tz_list = list(timezone.time_zones_for_number(number))
    e164_digits = e164.lstrip("+")
    nat_digits = str(number.national_number)
    raw_digits = re.sub(r"\D", "", e164_digits)
    geographical = (
        str(phonenumbers.is_number_geographical(number))
        if hasattr(phonenumbers, "is_number_geographical")
        else "N/A"
    )
    return {
        "valid": valid,
        "possible": possible,
        "type": _phone_type_name(kind),
        "e164": e164,
        "e164_digits": e164_digits,
        "national_fmt": national,
        "international_fmt": international,
        "rfc3966": rfc3966,
        "country_code": f"+{number.country_code}",
        "region": region,
        "geo_en": geo_en,
        "carrier_en": carrier_en,
        "timezones": tz_list,
        "national_number": nat_digits,
        "raw_digits": raw_digits,
        "extension": number.extension or "None",
        "intl_dialable": phonenumbers.can_be_internationally_dialled(number),
        "geographical": geographical,
        "links": {
            "whatsapp": f"[https://wa.me/](https://wa.me/){e164_digits}",
            "telegram": f"[https://t.me/](https://t.me/){urllib.parse.quote(e164)}",
            "viber": f"[https://viber.click/](https://viber.click/){e164_digits}",
            "signal_ref": f"tel:{e164}",
            "truecaller": f"[https://www.truecaller.com/search/](https://www.truecaller.com/search/){e164_digits}",
            "syncme": f"[https://sync.me/search/?number=](https://sync.me/search/?number=){urllib.parse.quote(e164)}",
            "whitepages": f"[https://www.whitepages.com/phone/](https://www.whitepages.com/phone/){e164}",
            "yellowpages": f"[https://www.yellowpages.com/phone/](https://www.yellowpages.com/phone/){nat_digits}",
        },
    }


def run_phone_subtool(sub_id: str) -> None:
    if sub_id == "30":
        print(paint("\n  30. PRIVACY & LIMITATIONS OF PHONE LOOKUP", BOLD + CYAN))
        print("  - A phone number alone does not provide live GPS tracking or real-time device location.")
        print("  - Static prefix libraries show numbering-plan metadata, not guaranteed active SIM ownership.")
        print("  - Public web URLs may return HTTP 200/403/404 due to bot defenses or login walls.")
        print("  - Always obtain proper authorization before investigating any number.")
        record_check("phone_privacy_info", {"subtool": "30"})
        return

    parsed_ctx = _parse_phone_interactive()
    if not parsed_ctx:
        return
    raw, number, reg = parsed_ctx
    b = _build_phone_bundle(number, reg)

    print(paint(f"\n  PHONE TOOLKIT RESULT [{sub_id}]", BOLD + CYAN))
    if sub_id == "01":
        rows = [
            ("02. Valid number", b["valid"]),
            ("03. Possible length", b["possible"]),
            ("04. E.164 format", b["e164"]),
            ("05. International fmt", b["international_fmt"]),
            ("06. National fmt", b["national_fmt"]),
            ("07. RFC3966 URI", b["rfc3966"]),
            ("08. Country code", b["country_code"]),
            ("09. ISO region", b["region"]),
            ("10. Geo description", b["geo_en"]),
            ("11. Carrier label", b["carrier_en"]),
            ("12. Time zones", ", ".join(b["timezones"]) or "Unknown"),
            ("13. Number category", b["type"]),
            ("14. National number", b["national_number"]),
            ("15. Extension", b["extension"]),
            ("16. Intl dialable", b["intl_dialable"]),
            ("17. Geographical", b["geographical"]),
            ("18. Raw digits", b["raw_digits"]),
            ("19. E.164 digits", b["e164_digits"]),
        ]
        for k, v in rows:
            print(f"  {paint(k + ':', GREEN):28} {v}")
        print(paint("\n  Public site link checks:", BOLD + MAGENTA))
        probes = []
        for label, url in b["links"].items():
            if label == "signal_ref":
                print(f"  {paint('Signal ref:', GREEN):28} {url}")
                continue
            res = _probe_url(label, url)
            probes.append(res)
            print(f"  {paint(label + ':', GREEN):28} {res['status']} -> {url}")
        b["probes"] = probes
        record_check("phone_full_report", b)
        show_json(b)
    elif sub_id == "02":
        print(f"  Valid number: {paint(str(b['valid']), GREEN if b['valid'] else RED)}")
        record_check("phone_valid", {"input": raw, "valid": b["valid"]})
    elif sub_id == "03":
        print(f"  Possible number length: {paint(str(b['possible']), GREEN if b['possible'] else YELLOW)}")
        record_check("phone_possible", {"input": raw, "possible": b["possible"]})
    elif sub_id == "04":
        print(f"  E.164: {paint(b['e164'], GREEN)}")
        record_check("phone_e164", {"input": raw, "e164": b["e164"]})
    elif sub_id == "05":
        print(f"  International format: {paint(b['international_fmt'], GREEN)}")
        record_check("phone_intl", {"input": raw, "international": b["international_fmt"]})
    elif sub_id == "06":
        print(f"  National format: {paint(b['national_fmt'], GREEN)}")
        record_check("phone_national", {"input": raw, "national": b["national_fmt"]})
    elif sub_id == "07":
        print(f"  RFC3966: {paint(b['rfc3966'], GREEN)}")
        record_check("phone_rfc3966", {"input": raw, "rfc3966": b["rfc3966"]})
    elif sub_id == "08":
        print(f"  Country code: {paint(b['country_code'], GREEN)}")
        record_check("phone_cc", {"input": raw, "country_code": b["country_code"]})
    elif sub_id == "09":
        print(f"  Region code: {paint(b['region'], GREEN)}")
        record_check("phone_region", {"input": raw, "region": b["region"]})
    elif sub_id == "10":
        print(f"  Geographic description: {paint(b['geo_en'], GREEN)}")
        record_check("phone_geo", {"input": raw, "geo": b["geo_en"]})
    elif sub_id == "11":
        print(f"  Carrier label: {paint(b['carrier_en'], GREEN)}")
        record_check("phone_carrier", {"input": raw, "carrier": b["carrier_en"]})
    elif sub_id == "12":
        print(f"  Time zones: {paint(', '.join(b['timezones']) or 'Unknown', GREEN)}")
        record_check("phone_tz", {"input": raw, "timezones": b["timezones"]})
    elif sub_id == "13":
        print(f"  Number category: {paint(b['type'], GREEN)}")
        record_check("phone_type", {"input": raw, "type": b["type"]})
    elif sub_id == "14":
        print(f"  National significant number: {paint(b['national_number'], GREEN)}")
        record_check("phone_nsn", {"input": raw, "national_number": b["national_number"]})
    elif sub_id == "15":
        print(f"  Extension: {paint(b['extension'], GREEN)}")
        record_check("phone_ext", {"input": raw, "extension": b["extension"]})
    elif sub_id == "16":
        print(f"  Internationally dialable: {paint(str(b['intl_dialable']), GREEN)}")
        record_check("phone_dialable", {"input": raw, "intl_dialable": b["intl_dialable"]})
    elif sub_id == "17":
        print(f"  Geographical: {paint(str(b['geographical']), GREEN)}")
        record_check("phone_geographical", {"input": raw, "geographical": b["geographical"]})
    elif sub_id == "18":
        print(f"  Raw digits: {paint(b['raw_digits'], GREEN)}")
        record_check("phone_raw_digits", {"input": raw, "raw_digits": b["raw_digits"]})
    elif sub_id == "19":
        print(f"  E.164 digits only: {paint(b['e164_digits'], GREEN)}")
        record_check("phone_e164_digits", {"input": raw, "e164_digits": b["e164_digits"]})
    elif sub_id in {"20", "21", "22", "24", "25", "26", "27"}:
        key_map = {
            "20": ("WhatsApp (wa.me)", "whatsapp"),
            "21": ("Telegram (t.me)", "telegram"),
            "22": ("Viber (viber.click)", "viber"),
            "24": ("Truecaller Web", "truecaller"),
            "25": ("Sync.me Web", "syncme"),
            "26": ("Whitepages Web", "whitepages"),
            "27": ("YellowPages Web", "yellowpages"),
        }
        site_label, link_key = key_map[sub_id]
        target_url = b["links"][link_key]
        probe = _probe_url(site_label, target_url)
        print(f"  Site:   {site_label}")
        print(f"  URL:    {target_url}")
        print(f"  Status: {paint(probe['status'], GREEN)}")
        record_check("phone_site_probe", probe)
    elif sub_id == "23":
        print(f"  Signal dial reference: {paint(b['links']['signal_ref'], GREEN)}")
        record_check("phone_signal_ref", {"input": raw, "signal_ref": b["links"]["signal_ref"]})
    elif sub_id == "28":
        queries = [
            f'"{b["e164"]}"',
            f'"{b["international_fmt"]}"',
            f'"{b["national_fmt"]}"',
            f'"{b["raw_digits"]}"',
        ]
        for q in queries:
            print(f"  Query: {paint(q, GREEN)}")
        record_check("phone_search_queries", {"input": raw, "queries": queries})
    elif sub_id == "29":
        print(f"  Parsed region: {b['region']} | Country code: {b['country_code']} | E.164: {b['e164']}")
        print("  Use '+' followed by country code when dialing internationally from GSM/mobile networks.")
        record_check("phone_dial_guide", {"input": raw, "region": b["region"], "e164": b["e164"]})


def phone_menu() -> None:
    items = [
        ("01", "Full phone metadata + site link report (30 checks)"),
        ("02", "Validate number against numbering plan"),
        ("03", "Check possible number length"),
        ("04", "Format as E.164 (+...)"),
        ("05", "Format as International"),
        ("06", "Format as National"),
        ("07", "Format as RFC3966 URI (tel:...)"),
        ("08", "Show country calling code"),
        ("09", "Show ISO region code"),
        ("10", "Show geographic description"),
        ("11", "Show carrier label"),
        ("12", "Show possible time zones"),
        ("13", "Identify line category (mobile/fixed/VoIP)"),
        ("14", "Show national significant number"),
        ("15", "Show parsed extension"),
        ("16", "Check international dialability"),
        ("17", "Check geographical assignment"),
        ("18", "Show raw digits only"),
        ("19", "Show E.164 digits without '+'"),
        ("20", "Check WhatsApp wa.me link endpoint"),
        ("21", "Check Telegram t.me link endpoint"),
        ("22", "Check Viber viber.click endpoint"),
        ("23", "Build Signal / tel URI reference"),
        ("24", "Check Truecaller web path"),
        ("25", "Check Sync.me web path"),
        ("26", "Check Whitepages web path"),
        ("27", "Check YellowPages web path"),
        ("28", "Generate OSINT search query strings"),
        ("29", "Show international dialing format guide"),
        ("30", "Explain privacy & lookup limitations"),
    ]
    while True:
        clear_screen()
        header()
        print(paint("\n  PHONE NUMBER TOOLKIT (30 OPTIONS)", BOLD + MAGENTA))
        for code, desc in items:
            print(f"  {paint(f'[{code}]', CYAN)} {desc}")
        print(f"\n  {paint('[99]', YELLOW)} Phone sub-tool help info")
        print(f"  {paint('[00]', YELLOW)} Back to main menu")
        choice = input(paint("\n  shadow@phone  Select: ", GREEN)).strip()
        if choice == "00":
            return
        if choice == "99":
            clear_screen()
            header()
            print(paint("\n  PHONE TOOLKIT HELP INFO (99)", BOLD + CYAN))
            for k, v in PHONE_SUBTOOL_INFO.items():
                print(f"  {paint(f'[{k}]', GREEN)} {v}")
            pause()
            continue
        if choice in {f"{i:02}" for i in range(1, 31)}:
            clear_screen()
            header()
            run_phone_subtool(choice)
            pause()
        else:
            print(paint("  Invalid phone toolkit option.", RED))
            time.sleep(0.8)


def username_search() -> None:
    print(paint("\n  PUBLIC USERNAME CHECK (24 SITES)", BOLD + CYAN))
    username = input("  Username: ").strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", username):
        print(paint("  Use 1-40 letters, numbers, dots, underscores, or hyphens.", RED))
        return
    if not require_requests():
        return
    print(paint("  Checking public profile URLs (HTTP status alone is not proof of an account)...\n", DIM))
    found_summary: list[dict[str, Any]] = []
    for name, template in SOCIAL_SITES:
        url = template.format(urllib.parse.quote(username, safe="._-"))
        probe = _probe_url(name, url)
        color = GREEN if "HTTP 200 (public" in probe["status"] else YELLOW
        print(f"  {name:14} {paint(probe['status'], color)}  {url}")
        found_summary.append(probe)
    record_check("username_search", {"username": username, "results": found_summary})
    print(paint("\n  Verify each result manually; sites may rate-limit or serve generic pages.", YELLOW))


def safe_ip_diagnostics() -> None:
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
    except socket.gaierror as exc:
        print(paint(f"  DNS lookup failed: {exc}", YELLOW))
        return

    open_ports: list[int] = []
    print("\n  TCP reachability only (no login attempts):")
    for port in (22, 80, 443, 8080):
        try:
            with socket.create_connection((host, port), timeout=1.5):
                print(f"  {port}: {paint('OPEN', GREEN)}")
                open_ports.append(port)
        except OSError:
            print(f"  {port}: closed / filtered / no response")
    record_check("host_diagnostics", {"host": host, "addresses": addresses, "open_ports": open_ports})
    print(paint("  Basic connectivity check only; not a vulnerability scan.", YELLOW))


def usb_inventory() -> None:
    print(paint("\n  USB DEVICE INSPECTOR", BOLD + CYAN))
    if os.name == "nt":
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -like 'USB*'} | Select Status,Class,FriendlyName,InstanceId | Format-Table -AutoSize",
        ]
    elif sys.platform == "darwin":
        cmd = ["system_profiler", "SPUSBDataType"]
    else:
        cmd = ["lsusb"]

    if not shutil.which(cmd[0]):
        print(paint("  USB listing utility not found. On Kali/Debian: sudo apt install usbutils", YELLOW))
        return
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=12)
        output = (result.stdout or result.stderr or "No USB devices reported.")[:12000]
        print(output)
        if result.returncode == 0:
            record_check("usb_inventory", {"command": " ".join(cmd), "output_preview": output[:1000]})
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(paint(f"  USB inventory error: {exc}", RED))
    print(paint("  Inventory only: no device unlocking, password guessing, or modification.", DIM))


def copy_clipboard(value: str) -> bool:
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
    def do_GET(self) -> None:
        body = (
            b"<!doctype html><title>THE SHADOW</title>"
            b"<h1>THE SHADOW // LOCAL NODE</h1>"
            b"<p>Localhost server is running on this computer only.</p>"
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args: Any) -> None:
        pass


def localhost_server_tool() -> None:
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
    url = f"[http://127.0.0.1](http://127.0.0.1):{port}/"
    print(paint(f"\n  LOCAL LINK: {url}", GREEN + BOLD))
    print("  Bound to 127.0.0.1 only; not exposed to your network or the internet.")
    print("  Clipboard: " + ("copied" if copy_clipboard(url) else "not available — copy the URL above"))
    record_check("localhost_server", {"url": url, "port": port})
    try:
        input("\n  Press ENTER to stop the local server...")
    except (EOFError, KeyboardInterrupt):
        pass
    server.shutdown()
    server.server_close()
    LOCAL_SERVER = None
    print(paint("  Local server stopped.", DIM))


def security_dashboard() -> None:
    print(paint("\n  SECURITY DASHBOARD", BOLD + CYAN))
    print(f"  Authorized diagnostic/lookup checks completed this session: {SESSION_PENETRATION_COUNT}")
    print(f"  Buffered testable records in memory: {len(LAST_REPORT['records'])}")
    print("  This counter records authorized lookups and local diagnostics, not intrusions.")
    print(paint("  Exploitation or brute-force routines are not included.", YELLOW))


def _normalize_target_input(raw: str) -> str:
    s = raw.strip()
    if "://" in s:
        parsed = urllib.parse.urlparse(s)
        return parsed.hostname or s
    return s.split("/")[0].split(":")[0]


def run_net_subtool(sub_id: str) -> None:
    print(paint(f"\n  NETWORK & DEFENSIVE TOOL [{sub_id}]", BOLD + CYAN))
    if sub_id == "01":
        host = socket.gethostname()
        try:
            local_ip = socket.gethostbyname(host)
        except OSError:
            local_ip = "Unavailable"
        info = {"hostname": host, "local_ipv4_guess": local_ip, "pid": os.getpid()}
        show_json(info)
        record_check("net_host_info", info)
    elif sub_id == "02":
        domain = _normalize_target_input(input("  Domain (e.g. example.com): "))
        if not domain:
            return
        try:
            addrs = sorted({x[4][0] for x in socket.getaddrinfo(domain, None)})
            print("  Resolved addresses:", ", ".join(addrs) or "None")
            record_check("dns_lookup", {"domain": domain, "addresses": addrs})
        except socket.gaierror as exc:
            print(paint(f"  DNS error: {exc}", RED))
    elif sub_id == "03":
        ip_str = input("  IP address for PTR lookup: ").strip()
        try:
            ipaddress.ip_address(ip_str)
            ptr_name, _, _ = socket.gethostbyaddr(ip_str)
            print(f"  PTR Hostname: {paint(ptr_name, GREEN)}")
            record_check("ptr_lookup", {"ip": ip_str, "ptr": ptr_name})
        except (ValueError, socket.herror, OSError) as exc:
            print(paint(f"  PTR lookup failed: {exc}", YELLOW))
    elif sub_id == "04":
        url = input("  URL (e.g. [https://example.com](https://example.com)): ").strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        resp = safe_request(url)
        if resp is not None:
            hdrs = dict(resp.headers)
            print(f"  Status: {resp.status_code} | Final URL: {resp.url}")
            for h_key in ("Server", "Content-Type", "Strict-Transport-Security", "X-Frame-Options", "Content-Security-Policy"):
                if h_key in hdrs:
                    print(f"  {h_key}: {hdrs[h_key]}")
            record_check("http_headers", {"url": url, "status": resp.status_code, "headers": hdrs})
    elif sub_id == "05":
        import ssl

        host = _normalize_target_input(input("  TLS host (e.g. example.com): "))
        if not host:
            return
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=6) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    tls_info = {
                        "host": host,
                        "protocol": ssock.version(),
                        "cipher": ssock.cipher(),
                        "subject": cert.get("subject") if cert else None,
                        "issuer": cert.get("issuer") if cert else None,
                    }
                    show_json(tls_info)
                    record_check("tls_info", tls_info)
        except Exception as exc:
            print(paint(f"  TLS inspection error: {exc}", RED))
    elif sub_id == "06":
        host = _normalize_target_input(input("  Domain for /robots.txt: "))
        if host:
            resp = safe_request(f"https://{host}/robots.txt")
            if resp is not None:
                print(f"  Status: {resp.status_code}\n{(resp.text or '')[:1200]}")
                record_check("robots_txt", {"host": host, "status": resp.status_code})
    elif sub_id == "07":
        host = _normalize_target_input(input("  Domain for /.well-known/security.txt: "))
        if host:
            resp = safe_request(f"https://{host}/.well-known/security.txt")
            if resp is not None:
                print(f"  Status: {resp.status_code}\n{(resp.text or '')[:1200]}")
                record_check("security_txt", {"host": host, "status": resp.status_code})
    elif sub_id == "08":
        host = _normalize_target_input(input("  Authorized host/IP for common web ports: "))
        if not host:
            return
        ports = [21, 22, 25, 53, 80, 443, 8000, 8080, 8443]
        open_list = []
        for p in ports:
            try:
                with socket.create_connection((host, p), timeout=1.2):
                    print(f"  Port {p:4d}: {paint('OPEN', GREEN)}")
                    open_list.append(p)
            except OSError:
                print(f"  Port {p:4d}: closed/filtered")
        record_check("common_ports", {"host": host, "open_ports": open_list})
    elif sub_id == "09":
        cidr = input("  IPv4/IPv6 CIDR (e.g. 192.168.1.0/24): ").strip()
        try:
            net = ipaddress.ip_network(cidr, strict=False)
            info = {
                "network": str(net),
                "netmask": str(net.netmask),
                "broadcast": str(net.broadcast_address) if hasattr(net, "broadcast_address") else "N/A",
                "num_addresses": net.num_addresses,
                "is_private": net.is_private,
            }
            show_json(info)
            record_check("cidr_calc", info)
        except ValueError as exc:
            print(paint(f"  Invalid CIDR: {exc}", RED))
    elif sub_id == "10":
        ip_str = input("  IP address to classify: ").strip()
        try:
            ip_obj = ipaddress.ip_address(ip_str)
            info = {
                "ip": str(ip_obj),
                "version": ip_obj.version,
                "is_private": ip_obj.is_private,
                "is_global": ip_obj.is_global,
                "is_loopback": ip_obj.is_loopback,
                "is_multicast": ip_obj.is_multicast,
                "is_reserved": ip_obj.is_reserved,
            }
            show_json(info)
            record_check("ip_classify", info)
        except ValueError as exc:
            print(paint(f"  Invalid IP: {exc}", RED))
    elif sub_id == "11":
        domain = _normalize_target_input(input("  Domain for RDAP lookup: "))
        if domain:
            resp = safe_request(f"[https://rdap.verisign.com/com/v1/domain/](https://rdap.verisign.com/com/v1/domain/){urllib.parse.quote(domain)}")
            if resp is not None:
                print(f"  RDAP HTTP Status: {resp.status_code}")
                if resp.status_code == 200:
                    try:
                        data = resp.json()
                        summary = {
                            "ldhName": data.get("ldhName"),
                            "handle": data.get("handle"),
                            "status": data.get("status"),
                            "events": data.get("events"),
                        }
                        show_json(summary)
                        record_check("rdap_domain", summary)
                    except ValueError:
                        print((resp.text or "")[:800])
    elif sub_id == "12":
        raw_url = input("  Full URL to inspect: ").strip()
        parsed = urllib.parse.urlparse(raw_url)
        info = {
            "scheme": parsed.scheme,
            "netloc": parsed.netloc,
            "hostname": parsed.hostname,
            "port": parsed.port,
            "path": parsed.path,
            "query_params": urllib.parse.parse_qs(parsed.query),
            "fragment": parsed.fragment,
        }
        show_json(info)
        record_check("url_parse", info)
    elif sub_id == "13":
        mode = input("  Mode (enc / dec): ").strip().lower()
        txt = input("  Text: ")
        out = urllib.parse.quote(txt) if mode != "dec" else urllib.parse.unquote(txt)
        print("  Result:", paint(out, GREEN))
        record_check("url_codec", {"mode": mode, "output": out})
    elif sub_id == "14":
        mode = input("  Mode (enc / dec): ").strip().lower()
        txt = input("  Text: ")
        try:
            if mode == "dec":
                out = base64.b64decode(txt.encode("utf-8")).decode("utf-8", errors="replace")
            else:
                out = base64.b64encode(txt.encode("utf-8")).decode("ascii")
            print("  Result:", paint(out, GREEN))
            record_check("base64_codec", {"mode": mode, "output": out})
        except Exception as exc:
            print(paint(f"  Base64 error: {exc}", RED))
    elif sub_id == "15":
        mode = input("  Mode (enc / dec): ").strip().lower()
        txt = input("  Text: ")
        try:
            if mode == "dec":
                out = bytes.fromhex(txt.strip()).decode("utf-8", errors="replace")
            else:
                out = txt.encode("utf-8").hex()
            print("  Result:", paint(out, GREEN))
            record_check("hex_codec", {"mode": mode, "output": out})
        except Exception as exc:
            print(paint(f"  Hex error: {exc}", RED))
    elif sub_id in {"16", "17", "18", "19"}:
        alg_map = {"16": "md5", "17": "sha1", "18": "sha256", "19": "sha512"}
        alg = alg_map[sub_id]
        txt = input("  Text to hash: ")
        digest = hashlib.new(alg, txt.encode("utf-8")).hexdigest()
        print(f"  {alg.upper()}: {paint(digest, GREEN)}")
        record_check("hash_text", {"algorithm": alg, "digest": digest})
    elif sub_id == "20":
        path = input("  Local file path: ").strip()
        if not os.path.isfile(path):
            print(paint("  File not found.", RED))
            return
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        digest = h.hexdigest()
        print(f"  SHA-256 ({path}): {paint(digest, GREEN)}")
        record_check("file_sha256", {"path": path, "sha256": digest})
    elif sub_id == "21":
        val = str(uuid.uuid4())
        print(f"  UUIDv4: {paint(val, GREEN)}")
        record_check("uuid4", {"uuid4": val})
    elif sub_id == "22":
        raw_ts = input("  Unix epoch seconds (blank = now): ").strip()
        ts = float(raw_ts) if raw_ts else time.time()
        utc_str = datetime.fromtimestamp(ts, tz=dt_timezone.utc).isoformat()
        loc_str = datetime.fromtimestamp(ts).isoformat()
        info = {"epoch": ts, "utc": utc_str, "local": loc_str}
        show_json(info)
        record_check("epoch_convert", info)
    elif sub_id == "23":
        token = input("  Paste JWT token: ").strip()
        parts = token.split(".")
        if len(parts) < 2:
            print(paint("  Invalid JWT format.", RED))
            return
        def _b64_part(p: str) -> Any:
            rem = len(p) % 4
            if rem:
                p += "=" * (4 - rem)
            return json.loads(base64.urlsafe_b64decode(p.encode("utf-8")).decode("utf-8", errors="replace"))
        try:
            decoded = {"header": _b64_part(parts[0]), "payload": _b64_part(parts[1])}
            show_json(decoded)
            record_check("jwt_decode", decoded)
        except Exception as exc:
            print(paint(f"  JWT decode error: {exc}", RED))
    elif sub_id == "24":
        raw_json = input("  Paste JSON string: ").strip()
        try:
            parsed = json.loads(raw_json)
            print(json.dumps(parsed, indent=2, ensure_ascii=False))
            record_check("json_validate", {"valid": True})
        except json.JSONDecodeError as exc:
            print(paint(f"  Invalid JSON: {exc}", RED))
    elif sub_id == "25":
        pattern = input("  Regex pattern: ")
        sample = input("  Sample text: ")
        try:
            matches = re.findall(pattern, sample)
            print("  Matches:", paint(str(matches), GREEN))
            record_check("regex_test", {"pattern": pattern, "matches": matches})
        except re.error as exc:
            print(paint(f"  Regex error: {exc}", RED))
    elif sub_id == "26":
        import math

        pw = input("  Sample string to measure entropy (do not enter real passwords): ")
        pool = 0
        if any(c.islower() for c in pw):
            pool += 26
        if any(c.isupper() for c in pw):
            pool += 26
        if any(c.isdigit() for c in pw):
            pool += 10
        if any(not c.isalnum() for c in pw):
            pool += 32
        entropy = round(len(pw) * math.log2(pool), 2) if (pw and pool) else 0.0
        info = {"length": len(pw), "char_pool": pool, "estimated_entropy_bits": entropy}
        show_json(info)
        record_check("entropy_check", info)
    elif sub_id == "27":
        ua = input("  User-Agent string (blank = default script UA): ").strip() or f"TheShadow/{VERSION}"
        info = {"user_agent": ua, "length": len(ua), "is_bot_like": any(k in ua.lower() for k in ("bot", "curl", "python", "sqlmap", "nmap"))}
        show_json(info)
        record_check("ua_inspect", info)
    elif sub_id == "28":
        codes = {
            "200": "OK - Request succeeded",
            "301": "Moved Permanently - Redirect to new URL",
            "401": "Unauthorized - Authentication required",
            "403": "Forbidden - Access denied / WAF / bot block",
            "404": "Not Found - Resource does not exist",
            "429": "Too Many Requests - Rate limit triggered",
            "500": "Internal Server Error - Server fault",
        }
        show_json(codes)
        record_check("http_status_ref", codes)
    elif sub_id == "29":
        ports_ref = {
            "21": "FTP",
            "22": "SSH",
            "25": "SMTP",
            "53": "DNS",
            "80": "HTTP",
            "443": "HTTPS",
            "3306": "MySQL/MariaDB",
            "5432": "PostgreSQL",
            "8000/8080": "Alt HTTP / Dev server",
        }
        show_json(ports_ref)
        record_check("ports_ref", ports_ref)
    elif sub_id == "30":
        bins = ["python3", "curl", "nmap", "whois", "dig", "lsusb", "ip", "git"]
        status_map = {b: bool(shutil.which(b)) for b in bins}
        show_json(status_map)
        record_check("kali_env_check", status_map)
    elif sub_id == "31":
        export_testable_data()


def net_suite_menu() -> None:
    items = [
        ("01", "Hostname & local IP info"),
        ("02", "DNS A / AAAA lookup"),
        ("03", "Reverse DNS (PTR) lookup"),
        ("04", "HTTP / HTTPS response headers"),
        ("05", "TLS certificate & cipher info"),
        ("06", "Fetch /robots.txt"),
        ("07", "Fetch /.well-known/security.txt"),
        ("08", "Common web ports TCP check"),
        ("09", "CIDR subnet calculator"),
        ("10", "IPv4 / IPv6 classifier"),
        ("11", "RDAP domain registration lookup"),
        ("12", "URL structure parser"),
        ("13", "URL percent encoder / decoder"),
        ("14", "Base64 encoder / decoder"),
        ("15", "Hex encoder / decoder"),
        ("16", "MD5 hash generator"),
        ("17", "SHA-1 hash generator"),
        ("18", "SHA-256 hash generator"),
        ("19", "SHA-512 hash generator"),
        ("20", "Local file SHA-256 checksum"),
        ("21", "UUIDv4 generator"),
        ("22", "Unix epoch timestamp converter"),
        ("23", "JWT header/payload decoder"),
        ("24", "JSON validator & pretty-printer"),
        ("25", "Regex pattern tester"),
        ("26", "String entropy estimator"),
        ("27", "User-Agent inspector"),
        ("28", "HTTP status code reference"),
        ("29", "Common TCP/UDP ports reference"),
        ("30", "Kali / CLI binary availability check"),
        ("31", "Export testable JSON & CSV dataset"),
    ]
    while True:
        clear_screen()
        header()
        print(paint("\n  NETWORK & DEFENSIVE TOOLKIT (31 OPTIONS)", BOLD + MAGENTA))
        for code, desc in items:
            print(f"  {paint(f'[{code}]', CYAN)} {desc}")
        print(f"\n  {paint('[99]', YELLOW)} Network sub-tool help info")
        print(f"  {paint('[00]', YELLOW)} Back to main menu")
        choice = input(paint("\n  shadow@net  Select: ", GREEN)).strip()
        if choice == "00":
            return
        if choice == "99":
            clear_screen()
            header()
            print(paint("\n  NETWORK TOOLKIT HELP INFO (99)", BOLD + CYAN))
            for k, v in NET_SUBTOOL_INFO.items():
                print(f"  {paint(f'[{k}]', GREEN)} {v}")
            pause()
            continue
        if choice in {f"{i:02}" for i in range(1, 32)}:
            clear_screen()
            header()
            run_net_subtool(choice)
            pause()
        else:
            print(paint("  Invalid network toolkit option.", RED))
            time.sleep(0.8)


def help_info_99() -> None:
    print(paint("\n  HELP & INFO FOR EACH TOOL (99)", BOLD + CYAN))
    for code, desc in TOOL_DESCRIPTIONS.items():
        print(f"  {paint(f'[{code}]', GREEN)} {desc}")
    print(paint("\n  Phone Sub-Tools (01-30):", BOLD + MAGENTA))
    for k, v in PHONE_SUBTOOL_INFO.items():
        print(f"    {paint(k, CYAN)}: {v}")
    print(paint("\n  Network & Defensive Sub-Tools (01-31):", BOLD + MAGENTA))
    for k, v in NET_SUBTOOL_INFO.items():
        print(f"    {paint(k, CYAN)}: {v}")


def menu() -> None:
    options = [
        ("01", "IP address information lookup"),
        ("02", "Show your public IP address"),
        ("03", "Phone number toolkit (30 checks + public site URLs)"),
        ("04", "Public username profile checker (24 sites)"),
        ("05", "Export testable dataset (JSON + CSV)"),
        ("06", "Safe IP / host diagnostics"),
        ("07", "USB device inspector"),
        ("08", "Localhost server — start + copy local link"),
        ("09", "Security dashboard / diagnostic counter"),
        ("10", "Network & defensive suite (31 tools)"),
        ("99", "Help info for each tool & sub-tool"),
        ("00", "Exit The Shadow"),
    ]
    actions: dict[str, Callable[[], None]] = {
        "01": lookup_ip,
        "02": my_public_ip,
        "04": username_search,
        "05": export_testable_data,
        "06": safe_ip_diagnostics,
        "07": usb_inventory,
        "08": localhost_server_tool,
        "09": security_dashboard,
        "99": help_info_99,
    }
    while True:
        clear_screen()
        header()
        print(paint("\n  MAIN MENU // ECLIPSE", BOLD + MAGENTA))
        for number, label in options:
            color = YELLOW if number in ("99", "00") else CYAN
            print(f"  {paint(f'[{number}]', color)}  {label}")
        choice = input(paint("\n  shadow@kali  Select option: ", GREEN)).strip()
        if choice == "03":
            phone_menu()
        elif choice == "10":
            net_suite_menu()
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
    loading("Booting The Shadow", 1.5)
    menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(paint("\n\n  Interrupted. The Shadow is closing.\n", YELLOW))
