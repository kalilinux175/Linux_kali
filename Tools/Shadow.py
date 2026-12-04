#!/usr/bin/env python3
"""
THE SHADOW — privacy-respecting cybersecurity & OSINT terminal toolkit
Made By: Elijah Atienza
Company: tokemekiai
Stand: CEO

Performs lookups against public information services, DNS/HTTP endpoints,
and public profile URLs. Phone analysis is metadata-only. Network geolocation
is approximate and does not perform covert device or GPS tracking.
"""

from __future__ import annotations

import concurrent.futures
import ipaddress
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.parse
from datetime import datetime, timezone as dt_timezone
from pathlib import Path
from typing import Any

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
VERSION = "2.5"
CREATOR = "Elijah Atienza"
COMPANY = "tokemekiai"
STAND = "CEO"
TIMEOUT = 10
EXPORT_DIR = Path("shadow_reports")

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

SOCIAL_SITES: list[tuple[str, str]] = [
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

SESSION_FINDINGS: list[dict[str, Any]] = []


def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"


def paint(text: str, color: str) -> str:
    return f"{color}{text}{RESET}" if supports_color() else text


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def measure_rtt_ms(host: str = "1.1.1.1", port: int = 443, timeout: float = 2.5) -> float | None:
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return round((time.perf_counter() - start) * 1000, 1)
    except OSError:
        return None


def animate_bar(message: str = "Initializing modules", duration: float = 1.4) -> None:
    frames = ["⣾", "⣽", "⣻", "⢿", "⡿", "⣟", "⣯", "⣷"]
    bars = ["[=-----]", "[==----]", "[===---]", "[====--]", "[=====-]", "[======]"]
    end = time.monotonic() + duration
    step = 0
    while time.monotonic() < end:
        spinner = paint(frames[step % len(frames)], CYAN)
        meter = paint(bars[step % len(bars)], MAGENTA)
        print(f"\r  {spinner} {message:<30} {meter}", end="", flush=True)
        time.sleep(0.09)
        step += 1
    print("\r" + " " * 68 + "\r", end="", flush=True)


def record_finding(module: str, target: str, data: dict[str, Any]) -> None:
    SESSION_FINDINGS.append({
        "timestamp_utc": datetime.now(dt_timezone.utc).isoformat(),
        "module": module,
        "target": target,
        "data": data,
    })


def save_report_file(payload: Any, prefix: str = "shadow_scan") -> Path:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = EXPORT_DIR / f"{prefix}_{stamp}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def header() -> None:
    rtt = measure_rtt_ms()
    rtt_label = f"{rtt} ms" if rtt is not None else "offline/timeout"
    rtt_color = GREEN if rtt is not None and rtt < 120 else YELLOW if rtt is not None else RED

    arch = r"""
                     /\
                    /  \
                   / /\ \
                  / ____ \
                 /_/    \_\
    """
    print(paint(arch, CYAN))
    print(paint("  T H E   S H A D O W  //  CYBER & OSINT CONSOLE", BOLD + WHITE))
    print(paint(f"  Made By: {CREATOR}  |  Company: {COMPANY}  |  Stand: {STAND}", BLUE))
    print(
        paint(f"  v{VERSION}", MAGENTA)
        + paint(f"  •  {datetime.now():%Y-%m-%d %H:%M:%S}", DIM)
        + paint("  •  RTT: ", DIM)
        + paint(rtt_label, rtt_color)
        + paint(f"  •  Findings: {len(SESSION_FINDINGS)}", CYAN)
    )
    print(paint("  " + "═" * 68, CYAN))


def pause() -> None:
    input(paint("\n  Press ENTER to return to menu...", DIM))


def require_requests() -> bool:
    if requests is None:
        print(paint("  Missing dependency: requests. Install with: pip install requests", RED))
        return False
    return True


def safe_request(url: str, timeout: int = TIMEOUT) -> Any:
    if not require_requests():
        return None
    try:
        response = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": f"TheShadow/{VERSION} (public OSINT & security research)"},
        )
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        print(paint(f"  Network/API error: {exc}", RED))
        return None


def print_kv_table(rows: list[tuple[str, Any]], label_width: int = 28) -> None:
    for key, value in rows:
        display = "N/A" if value in (None, "", []) else value
        print(f"  {paint(key + ':', GREEN):{label_width + 9}} {display}")


def fetch_ip_profile(target_ip: str) -> dict[str, Any] | None:
    response = safe_request(f"https://ipwho.is/{urllib.parse.quote(target_ip, safe=':')}")
    if not response:
        return None
    data = response.json()
    if not data.get("success", False):
        print(paint(f"  Lookup failed: {data.get('message', 'Unknown API error')}", RED))
        return None
    try:
        rev_dns = socket.gethostbyaddr(target_ip)[0]
    except OSError:
        rev_dns = "No PTR record"
    data["_reverse_dns"] = rev_dns
    return data


def lookup_ip() -> None:
    print(paint("\n  IP ADDRESS & NETWORK RECON", BOLD + CYAN))
    target = input("  Enter an IP address (blank = your public IP): ").strip()
    if not target:
        response = safe_request("https://api.ipify.org?format=json")
        if not response:
            return
        target = response.json().get("ip", "")
        print(f"  Detected public IP: {paint(target, GREEN)}")

    try:
        parsed = ipaddress.ip_address(target)
    except ValueError:
        print(paint("  Invalid IPv4 or IPv6 address.", RED))
        return

    if parsed.is_private or parsed.is_loopback or parsed.is_link_local:
        print(paint("  Private/local/loopback address; public geolocation is unavailable.", YELLOW))
        return

    animate_bar(f"Querying {target}", 0.9)
    data = fetch_ip_profile(target)
    if not data:
        return

    connection = data.get("connection") or {}
    tz = data.get("timezone") or {}
    lat = data.get("latitude")
    lon = data.get("longitude")
    rows = [
        ("IP Address", data.get("ip")),
        ("Version / Type", data.get("type")),
        ("Reverse DNS (PTR)", data.get("_reverse_dns")),
        ("Country", f"{data.get('country')} ({data.get('country_code')})"),
        ("Region / City", f"{data.get('region')} / {data.get('city')}"),
        ("Postal Code", data.get("postal")),
        ("Approx. Coordinates", f"{lat}, {lon}"),
        ("ISP", connection.get("isp")),
        ("Organization", connection.get("org")),
        ("ASN", connection.get("asn")),
        ("Timezone", f"{tz.get('id')} ({tz.get('utc')})"),
        ("Map Link", f"https://www.google.com/maps?q={lat},{lon}" if lat is not None and lon is not None else "N/A"),
    ]
    print_kv_table(rows)
    record_finding("ip_recon", target, data)
    print(paint("\n  Note: IP geolocation is approximate (network/POP level), not live GPS or subscriber identity.", YELLOW))


def my_public_ip() -> None:
    print(paint("\n  PUBLIC IP & LIVE EDGE CHECK", BOLD + CYAN))
    response = safe_request("https://api.ipify.org?format=json")
    if not response:
        return
    ip = response.json().get("ip", "Unknown")
    rtt = measure_rtt_ms()
    print(f"  Public IP : {paint(ip, GREEN)}")
    print(f"  Edge RTT  : {paint(f'{rtt} ms' if rtt is not None else 'Timeout', CYAN)}")
    record_finding("public_ip", ip, {"ip": ip, "rtt_ms": rtt})


def live_approx_location_monitor() -> None:
    """
    Periodic snapshot monitor for public IP, latency, and approximate network location.
    Does NOT track devices or fetch private/live GPS coordinates of third parties.
    """
    print(paint("\n  LIVE APPROXIMATE NETWORK LOCATION & TELEMETRY", BOLD + CYAN))
    print("  Streams periodic public IP + network latency + approximate IP city/coordinates.")
    try:
        samples = int(input("  Number of snapshots (1–10, default 3): ").strip() or "3")
        interval = float(input("  Seconds between snapshots (1–10, default 2): ").strip() or "2")
    except ValueError:
        print(paint("  Enter valid numbers.", RED))
        return

    samples = max(1, min(samples, 10))
    interval = max(1.0, min(interval, 10.0))
    snapshots: list[dict[str, Any]] = []

    print(paint("  Press Ctrl+C to stop early.\n", DIM))
    try:
        for idx in range(1, samples + 1):
            rtt = measure_rtt_ms()
            ip_resp = safe_request("https://api.ipify.org?format=json")
            ip_val = ip_resp.json().get("ip") if ip_resp else None
            geo = fetch_ip_profile(ip_val) if ip_val else None
            city = geo.get("city") if geo else "Unknown"
            country = geo.get("country_code") if geo else "??"
            coords = f"{geo.get('latitude')}, {geo.get('longitude')}" if geo else "N/A"
            ts = datetime.now().strftime("%H:%M:%S")
            print(
                f"  [{paint(f'{idx}/{samples}', CYAN)}] {paint(ts, DIM)}  "
                f"IP: {paint(str(ip_val), GREEN)}  "
                f"Loc (approx): {paint(f'{city}, {country} ({coords})', WHITE)}  "
                f"RTT: {paint(f'{rtt} ms' if rtt is not None else 'N/A', YELLOW)}"
            )
            snapshots.append({
                "sample": idx,
                "time": ts,
                "ip": ip_val,
                "city": city,
                "country_code": country,
                "approx_coordinates": coords,
                "rtt_ms": rtt,
            })
            if idx < samples:
                time.sleep(interval)
    except KeyboardInterrupt:
        print(paint("\n  Stream stopped by user.", YELLOW))

    if snapshots:
        record_finding("live_approx_location", snapshots[-1].get("ip") or "unknown", {"snapshots": snapshots})
        print(paint("\n  Disclaimer: Approximate network geolocation only; not physical device/GPS tracking.", YELLOW))


def domain_security_scan() -> None:
    print(paint("\n  DOMAIN, DNS & TLS SECURITY CHECK", BOLD + CYAN))
    raw = input("  Enter domain (e.g. example.com): ").strip().lower()
    domain = re.sub(r"^https?://", "", raw).split("/")[0].strip()
    if not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", domain):
        print(paint("  Enter a valid domain name.", RED))
        return

    animate_bar(f"Inspecting {domain}", 1.0)
    record_types = ["A", "AAAA", "MX", "NS", "TXT"]
    dns_summary: dict[str, list[str]] = {}

    for rtype in record_types:
        resp = safe_request(f"https://dns.google/resolve?name={urllib.parse.quote(domain)}&type={rtype}")
        values: list[str] = []
        if resp:
            answers = resp.json().get("Answer") or []
            values = [ans.get("data", "") for ans in answers if ans.get("data")]
        dns_summary[rtype] = values

    cert_count = 0
    crt_resp = safe_request(f"https://crt.sh/?q={urllib.parse.quote(domain)}&output=json", timeout=12)
    if crt_resp:
        try:
            certs = crt_resp.json()
            if isinstance(certs, list):
                cert_count = len(certs)
        except ValueError:
            cert_count = 0

    tls_info: dict[str, Any] = {}
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                tls_info = {
                    "protocol": ssock.version(),
                    "not_after": cert.get("notAfter"),
                    "subject_cn": next(
                        (item[0][1] for item in cert.get("subject", []) if item and item[0][0] == "commonName"),
                        "N/A",
                    ),
                }
    except OSError as exc:
        tls_info = {"error": str(exc)}

    sec_headers: dict[str, str] = {}
    hdr_resp = safe_request(f"https://{domain}", timeout=8)
    if hdr_resp:
        interesting = [
            "strict-transport-security",
            "content-security-policy",
            "x-frame-options",
            "x-content-type-options",
            "referrer-policy",
        ]
        for h in interesting:
            sec_headers[h] = hdr_resp.headers.get(h, "Missing")

    print_kv_table([
        ("Domain", domain),
        ("A (IPv4)", ", ".join(dns_summary["A"]) or "None"),
        ("AAAA (IPv6)", ", ".join(dns_summary["AAAA"]) or "None"),
        ("MX Records", ", ".join(dns_summary["MX"]) or "None"),
        ("NS Records", ", ".join(dns_summary["NS"]) or "None"),
        ("TXT Count", len(dns_summary["TXT"])),
        ("TLS Protocol", tls_info.get("protocol", tls_info.get("error", "N/A"))),
        ("Cert Expires", tls_info.get("not_after", "N/A")),
        ("CT Log Entries", cert_count),
    ])

    if sec_headers:
        print(paint("\n  HTTP Security Headers:", BOLD + MAGENTA))
        for k, v in sec_headers.items():
            color = GREEN if v != "Missing" else YELLOW
            print(f"  {k:28} {paint(v, color)}")

    result_obj = {
        "domain": domain,
        "dns": dns_summary,
        "tls": tls_info,
        "ct_entries": cert_count,
        "security_headers": sec_headers,
    }
    record_finding("domain_recon", domain, result_obj)


def phone_analysis(selected: int | None = None) -> None:
    print(paint("\n  PHONE NUMBER INTELLIGENCE — METADATA ONLY", BOLD + CYAN))
    if phonenumbers is None:
        print(paint("  Missing dependency: phonenumbers. Install with: pip install phonenumbers", RED))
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
        ("13. Time-zone possibilities", ", ".join(pn_timezone.time_zones_for_number(number)) or "Not available"),
        ("14. National significant number", str(number.national_number)),
        ("15. Extension", number.extension or "None"),
        ("16. Dialable internationally", str(phonenumbers.can_be_internationally_dialled(number))),
        (
            "17. Geographically assigned",
            str(phonenumbers.is_number_geographical(number))
            if hasattr(phonenumbers, "is_number_geographical")
            else "Not exposed by this library version",
        ),
    ]

    if selected is None:
        print_kv_table(details, label_width=36)
        record_finding("phone_metadata_full", e164, dict(details))
    elif 0 <= selected < len(details):
        label, value = details[selected]
        print_kv_table([(label, value)], label_width=36)
        record_finding("phone_metadata_single", e164, {label: value})

    print(paint("\n  Privacy note: numbering-plan metadata only; no subscriber identity or live device tracking.", YELLOW))


def _check_single_site(name: str, template: str, quoted_user: str) -> dict[str, Any]:
    url = template.format(quoted_user)
    if requests is None:
        return {"site": name, "url": url, "status": "Error", "code": None}
    try:
        resp = requests.get(
            url,
            timeout=8,
            allow_redirects=True,
            headers={"User-Agent": f"TheShadow/{VERSION}"},
        )
        status = "URL responds (200)" if resp.status_code == 200 else f"HTTP {resp.status_code}"
        return {"site": name, "url": url, "status": status, "code": resp.status_code}
    except requests.RequestException:
        return {"site": name, "url": url, "status": "No response / blocked", "code": None}


def username_search() -> None:
    print(paint("\n  CONCURRENT PUBLIC USERNAME CHECK", BOLD + CYAN))
    username = input("  Username: ").strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", username):
        print(paint("  Use 1–40 letters, numbers, dots, underscores, or hyphens.", RED))
        return
    if not require_requests():
        return

    quoted = urllib.parse.quote(username, safe="._-")
    animate_bar(f"Scanning {len(SOCIAL_SITES)} platforms", 0.7)
    results: list[dict[str, Any]] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(_check_single_site, name, tpl, quoted) for name, tpl in SOCIAL_SITES]
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())

    order_map = {name: idx for idx, (name, _) in enumerate(SOCIAL_SITES)}
    results.sort(key=lambda r: order_map.get(r["site"], 999))

    for item in results:
        code = item["code"]
        color = GREEN if code == 200 else YELLOW if code is not None else DIM
        print(f"  {item['site']:14} {paint(item['status'], color):30} {item['url']}")

    record_finding("username_scan", username, {"results": results})
    print(paint("\n  Verify manually: HTTP 200 can include soft-404 or generic profile pages.", YELLOW))


def phone_menu() -> None:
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
    while True:
        clear_screen()
        header()
        print(paint("\n  PHONE NUMBER TOOLKIT", BOLD + MAGENTA))
        for item in items:
            print(f"  {paint(item, WHITE)}")
        print(f"\n  {paint('00  Back to main menu', YELLOW)}")
        choice = input(paint("\n  Select: ", CYAN)).strip()
        if choice == "00":
            return
        if choice == "15":
            print("\n  A phone number alone cannot reliably reveal live GPS location,")
            print("  home address, subscriber identity, messages, call logs, or device state.")
            pause()
        elif choice == "01":
            phone_analysis()
            pause()
        elif choice in {f"{i:02}" for i in range(2, 15)}:
            phone_analysis(selected=int(choice) - 1)
            pause()
        else:
            print(paint("  Invalid selection.", RED))
            time.sleep(0.7)


def export_session() -> None:
    print(paint("\n  SESSION REPORT EXPORT", BOLD + CYAN))
    if not SESSION_FINDINGS:
        print(paint("  No findings recorded in this session yet.", YELLOW))
        return
    out_path = save_report_file(
        {
            "app": APP_NAME,
            "version": VERSION,
            "creator": CREATOR,
            "company": COMPANY,
            "exported_at_utc": datetime.now(dt_timezone.utc).isoformat(),
            "findings_count": len(SESSION_FINDINGS),
            "findings": SESSION_FINDINGS,
        },
        prefix="the_shadow_session",
    )
    print(f"  Saved {paint(str(len(SESSION_FINDINGS)), GREEN)} finding(s) to: {paint(str(out_path), CYAN)}")


def menu() -> None:
    options = [
        ("01", "IP address & network recon (geo, PTR, ASN)"),
        ("02", "Show your public IP & network RTT"),
        ("03", "Phone number toolkit (15 options / 17 checks)"),
        ("04", "Concurrent username profile checker (15 sites)"),
        ("05", "Domain, DNS, TLS & security header recon"),
        ("06", "Live approximate network location & RTT monitor"),
        ("07", "Export session findings to JSON"),
        ("00", "Exit The Shadow"),
    ]
    while True:
        clear_screen()
        header()
        print(paint("\n  MAIN MENU", BOLD + MAGENTA))
        for num, label in options:
            print(f"  {paint(f'[{num}]', CYAN)}  {label}")
        choice = input(paint("\n  shadow@tokemekiai  Select option: ", GREEN)).strip()
        if choice == "01":
            clear_screen(); header(); lookup_ip(); pause()
        elif choice == "02":
            clear_screen(); header(); my_public_ip(); pause()
        elif choice == "03":
            phone_menu()
        elif choice == "04":
            clear_screen(); header(); username_search(); pause()
        elif choice == "05":
            clear_screen(); header(); domain_security_scan(); pause()
        elif choice == "06":
            clear_screen(); header(); live_approx_location_monitor(); pause()
        elif choice == "07":
            clear_screen(); header(); export_session(); pause()
        elif choice == "00":
            print(paint("\n  Closing The Shadow. Stay safe.\n", CYAN))
            break
        else:
            print(paint("  Invalid option.", RED))
            time.sleep(0.7)


def main() -> None:
    animate_bar("Booting The Shadow", 1.5)
    menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(paint("\n\n  Interrupted. The Shadow is closing.\n", YELLOW))

  
