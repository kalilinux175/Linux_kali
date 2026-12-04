import re
from urllib.parse import urlparse
import requests

CLOUDFLARE_HOST_SUFFIXES = (
    ".pages.dev",
    ".workers.dev",
    ".trycloudflare.com",
)

OFFICIAL_FB_DOMAINS = {
    "facebook.com",
    "www.facebook.com",
    "m.facebook.com",
    "fb.watch",
    "www.fb.watch",
}

SUSPICIOUS_PAGE_PATTERNS = [
    (r"challenges\.cloudflare\.com/turnstile", "Embeds Cloudflare Turnstile challenge"),
    (r"navigator\.clipboard\.writeText", "Attempts to write text to clipboard (ClickFix risk)"),
    (r"(?:win\s*\+\s*r|powershell|mshta|cmd\.exe)", "Mentions Run dialog or shell commands"),
    (r"(?:live\s*stream|watch\s*live|exclusive\s*video)", "Contains livestream lure keywords"),
]


def analyze_url(url: str, timeout: int = 8) -> dict:
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    findings = []

    if not host:
        return {"url": url, "risk": "UNKNOWN", "findings": ["Invalid or missing hostname"]}

    # 1. Domain & hosting checks
    if host not in OFFICIAL_FB_DOMAINS:
        if "facebook" in host or "fb" in host.split("."):
            findings.append(f"Lookalike or non-official Facebook host: {host}")
        else:
            findings.append(f"External host not on official Facebook allowlist: {host}")

    if any(host.endswith(suffix) for suffix in CLOUDFLARE_HOST_SUFFIXES):
        findings.append(f"Hosted on free/ephemeral Cloudflare edge domain: {host}")

    if re.search(r"[^\x00-\x7F]", host):
        findings.append("Contains non-ASCII characters (potential homograph attack)")

    # 2. Fetch page metadata/content defensively (no JS execution)
    headers = {"User-Agent": "Mozilla/5.0 (Security-Link-Inspector/1.0)"}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        final_host = (urlparse(resp.url).hostname or "").lower()
        server_hdr = resp.headers.get("Server", "").lower()
        cf_ray = resp.headers.get("CF-RAY")

        if final_host and final_host != host and final_host not in OFFICIAL_FB_DOMAINS:
            findings.append(f"Redirects to non-official host: {final_host}")

        if cf_ray or "cloudflare" in server_hdr:
            findings.append("Response served through Cloudflare edge network")

        body = resp.text[:250_000]
        for pattern, description in SUSPICIOUS_PAGE_PATTERNS:
            if re.search(pattern, body, flags=re.IGNORECASE):
                findings.append(description)

    except requests.RequestException as exc:
        findings.append(f"Could not fetch URL content: {exc}")

    # 3. Simple risk rating
    high_risk_triggers = (
        "clipboard",
        "shell commands",
        "Lookalike",
        "ephemeral Cloudflare",
    )
    if any(any(k in f for k in high_risk_triggers) for f in findings):
        risk = "HIGH"
    elif findings:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "url": url,
        "risk": risk,
        "findings": findings,
    }


if __name__ == "__main__":
    test_url = input("Enter URL to inspect: ").strip()
    report = analyze_url(test_url)
    print(f"\nURL:  {report['url']}")
    print(f"Risk: {report['risk']}")
    for item in report["findings"]:
        print(f" - {item}")
