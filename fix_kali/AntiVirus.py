#!/usr/bin/env python3
"""
VirusScanner v1.0.0.9
Owner & CEO: Elijah Atienza (TokemekiAi)
Community: The Shadow Group
"""

import os
import sys
import time
import math
import json
import stat
import hashlib
import re
from datetime import datetime
from pathlib import Path

# Make sure box/check characters don't crash legacy Windows consoles
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

# Enable ANSI escape sequences on Windows terminals
if os.name == 'nt':
    os.system('color')

# ANSI Color Codes
GREEN = '\033[92m'
BRIGHT_GREEN = '\033[1;92m'
DARK_GREEN = '\033[32m'
CYAN = '\033[96m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[0;34m'
MAGENTA = '\033[95m'
WHITE = '\033[97m'
GRAY = '\033[90m'
BOLD = '\033[1m'
RESET = '\033[0m'

ANSI_RE = re.compile(r'\033\[[0-9;]*m')

# Only offer deletion when the risk score reaches this value
DELETE_PROMPT_THRESHOLD = 30

# ASCII Art Components
LEFT_PANEL = [
    f"{BRIGHT_GREEN}     .---.     {RESET}",
    f"{BRIGHT_GREEN}    /     \\    {RESET}",
    f"{BRIGHT_GREEN}   | () () |   {RESET}",
    f"{BRIGHT_GREEN}    \\  ^  /    {RESET}",
    f"{BRIGHT_GREEN}     |||||     {RESET}",
    f"{GREEN}  [VIRUS-L]    {RESET}",
    f"{CYAN}---------------{RESET}",
    f"{WHITE}[+] MD5/SHA256 {RESET}",
    f"{WHITE}[+] ENTROPY    {RESET}",
    f"{WHITE}[+] HEURISTICS {RESET}",
    f"{WHITE}[+] ANON-DATA  {RESET}",
    f"{WHITE}[+] MAGIC-HDR  {RESET}",
    f"{WHITE}[+] IOC/URL/IP {RESET}",
    f"{WHITE}[+] HEX-VIEWER {RESET}",
]

# Kali dragon: raw art (no color codes), colored + padded below
_KALI_RAW = [
    "..............",
    "            ..,;:ccc,.",
    "          ......''';lxO.",
    ".....''''..........,:ld;",
    "           .';;;:::;,,.x,",
    "      ..'''.            0Xxoc:,.  ...",
    "  ....                ,ONkc;,;cokOdc',.",
    " .                   OMo           ':ddo.",
    "                    dMc               :OO;",
    "                    0M.                 .:o.",
    "                    ;Wd",
    "                     ;XO,",
    "                       ,d0Odlc;,..",
    "                           ..',;:cdOOd::,.",
    "                                    .:d;.':;.",
    "                                       'd,  .'",
    "                                         ;l   ..",
    "                                          .o",
    "                                            c",
    "                                            .'",
    "                                             .",
]
_KALI_WIDTH = max(len(line) for line in _KALI_RAW)
CENTER_KALI_LOGO = [f"{BLUE}{line.ljust(_KALI_WIDTH)}{RESET}" for line in _KALI_RAW]

RIGHT_PANEL = [
    f"{BRIGHT_GREEN}     .---.     {RESET}",
    f"{BRIGHT_GREEN}    /     \\    {RESET}",
    f"{BRIGHT_GREEN}   | () () |   {RESET}",
    f"{BRIGHT_GREEN}    \\  ^  /    {RESET}",
    f"{BRIGHT_GREEN}     |||||     {RESET}",
    f"{GREEN}  [VIRUS-R]    {RESET}",
    f"{CYAN}---------------{RESET}",
    f"{WHITE}[+] PE / ELF   {RESET}",
    f"{WHITE}[+] SHELLCODE  {RESET}",
    f"{WHITE}[+] OBFUSCATE  {RESET}",
    f"{WHITE}[+] BASE64-DET {RESET}",
    f"{WHITE}[+] PERM-AUDIT {RESET}",
    f"{WHITE}[+] JSON-LOG   {RESET}",
    f"{WHITE}[+] SAFE-PURGE {RESET}",
]


def visible_len(text: str) -> int:
    """Length of a string ignoring ANSI color codes."""
    return len(ANSI_RE.sub('', text))


def pad_visible(text: str, width: int) -> str:
    """Pad to a visible width, ignoring ANSI color codes."""
    return text + ' ' * max(0, width - visible_len(text))


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    clear_screen()
    print(f"{GRAY}{'=' * 84}{RESET}")
    print(f"{BOLD}{CYAN}   VIRUSSCANNER {YELLOW}v1.0.0.9{CYAN} | MULTI-TOOL INDIVIDUAL FILE & ANONYMOUS DATA ENGINE{RESET}")
    print(f"{GRAY}{'=' * 84}{RESET}\n")

    # Pad each panel to its own widest visible line so columns always align
    left_w = max(visible_len(s) for s in LEFT_PANEL)
    center_w = max(visible_len(s) for s in CENTER_KALI_LOGO)
    right_w = max(visible_len(s) for s in RIGHT_PANEL)
    max_lines = max(len(LEFT_PANEL), len(CENTER_KALI_LOGO), len(RIGHT_PANEL))

    def panel_line(panel, width, i):
        # Vertically center a shorter panel next to the taller dragon
        offset = (max_lines - len(panel)) // 2
        idx = i - offset
        text = panel[idx] if 0 <= idx < len(panel) else ""
        return pad_visible(text, width)

    for i in range(max_lines):
        left = panel_line(LEFT_PANEL, left_w, i)
        center = panel_line(CENTER_KALI_LOGO, center_w, i)
        right = panel_line(RIGHT_PANEL, right_w, i)
        print(f" {left}  {center}  {right}")

    print(f"\n{GRAY}{'=' * 84}{RESET}")
    print(f"{BOLD}{WHITE}  OWNER & CEO    : {BRIGHT_GREEN}Elijah Atienza{WHITE} ({CYAN}TokemekiAi{WHITE}){RESET}")
    print(f"{BOLD}{WHITE}  COMMUNITY      : {CYAN}The Shadow Group{RESET}")
    print(f"{GRAY}{'-' * 84}{RESET}")
    print(f"{WHITE}  Facebook Group : {CYAN}https://www.facebook.com/groups/1838033610428997{RESET}")
    print(f"{WHITE}  Owner Facebook : {CYAN}https://www.facebook.com/groups/1838033610428997/user/61597279555344{RESET}")
    print(f"{WHITE}  YouTube        : {CYAN}https://www.youtube.com/@Theshadow175{RESET}")
    print(f"{WHITE}  TikTok         : {CYAN}https://www.tiktok.com/@theshadow.exe175{RESET}")
    print(f"{WHITE}  GitHub         : {CYAN}https://github.com/kalilinux175{RESET}")
    print(f"{GRAY}{'-' * 84}{RESET}")
    print(f"{YELLOW}  [CYBERSECURITY AUTHORIZATION & LICENSE NOTICE]{RESET}")
    print(f"{GRAY}  Licensed under TokemekiAi Security Defense Framework (TSDF-1.0).{RESET}")
    print(f"{GRAY}  Authorized for defensive file auditing, malware triage, and local system hygiene.{RESET}")
    print(f"{GRAY}  Unauthorized scanning, tampering, or deletion on systems without explicit{RESET}")
    print(f"{GRAY}  owner authorization is strictly prohibited.{RESET}")
    print(f"{GRAY}{'=' * 84}{RESET}\n")


def animate_boot():
    modules = [
        "Initializing TokemekiAi Multi-Tool Core",
        "Loading Cryptographic Hashers (MD5 / SHA-1 / SHA-256)",
        "Calibrating Shannon Entropy & Obfuscation Detectors",
        "Mounting Anonymous Artifact & Temp File Scanners",
        "Loading Magic-Byte, IOC/URL/IP & Hex Inspection Tools",
        "Activating Interactive Safe-Purge Confirmation Guard"
    ]
    spinner = ['|', '/', '-', '\\']
    for mod in modules:
        for i in range(10):
            sys.stdout.write(f"\r{CYAN}[{spinner[i % 4]}]{RESET} {mod}... {BRIGHT_GREEN}{int((i + 1) / 10 * 100)}%{RESET}")
            sys.stdout.flush()
            time.sleep(0.025)
        print(f"\r{BRIGHT_GREEN}[✓]{RESET} {mod}... {BRIGHT_GREEN}READY{RESET}   ")
    print()


def animate_scan_bar(task_name, duration=0.45):
    width = 28
    steps = 18
    for i in range(steps + 1):
        filled = int(width * i / steps)
        bar = '█' * filled + '░' * (width - filled)
        percent = int(100 * i / steps)
        sys.stdout.write(f"\r{CYAN}[TOOL-RUN]{RESET} {task_name:<28} [{BRIGHT_GREEN}{bar}{RESET}] {percent:3d}%")
        sys.stdout.flush()
        time.sleep(duration / steps)
    print()


def calculate_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    byte_counts = [0] * 256
    for byte in data:
        byte_counts[byte] += 1
    entropy = 0.0
    length = len(data)
    for count in byte_counts:
        if count > 0:
            p = count / length
            entropy -= p * math.log2(p)
    return entropy


def get_file_hashes(file_path: Path):
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):
            md5.update(chunk)
            sha1.update(chunk)
            sha256.update(chunk)
    return md5.hexdigest(), sha1.hexdigest(), sha256.hexdigest()


def detect_magic_header(data: bytes) -> str:
    if not data:
        return "Empty / 0-Byte File"
    if data.startswith(b'MZ'):
        return "Windows PE / DOS Executable (MZ)"
    if data.startswith(b'\x7fELF'):
        return "Linux / Unix ELF Binary"
    if data.startswith(b'PK\x03\x04'):
        return "ZIP / Archive / Office Open XML (PK)"
    if data.startswith(b'%PDF-'):
        return "PDF Document (%PDF)"
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return "PNG Image"
    if data.startswith(b'\xff\xd8\xff'):
        return "JPEG Image"
    if data.startswith(b'#!'):
        return "Script Shebang (#!)"
    return "Raw / Text / Unrecognized Header"


def is_known_compressed(data: bytes) -> bool:
    """Formats that are legitimately high-entropy (avoid false positives)."""
    return data.startswith((b'PK\x03\x04', b'%PDF-', b'\x89PNG\r\n\x1a\n', b'\xff\xd8\xff'))


def hex_preview(data: bytes, max_bytes: int = 64) -> str:
    lines = []
    chunk = data[:max_bytes]
    for offset in range(0, len(chunk), 16):
        row = chunk[offset:offset + 16]
        hex_part = ' '.join(f"{b:02x}" for b in row).ljust(47)
        ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in row)
        lines.append(f"   {GRAY}{offset:04x}:{RESET} {CYAN}{hex_part}{RESET}  {WHITE}|{ascii_part}|{RESET}")
    return '\n'.join(lines) if lines else f"   {GRAY}(No bytes to display){RESET}"


def extract_iocs(data: bytes):
    """Return (urls, ips, base64_total, base64_samples)."""
    text_sample = data.decode('utf-8', errors='ignore')

    urls = sorted({u.rstrip('.,;') for u in re.findall(r'https?://[^\s\'"<>()]+', text_sample)})[:5]

    # Only keep valid IPv4 addresses (each octet 0-255)
    ips = set()
    for candidate in re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text_sample):
        if all(0 <= int(octet) <= 255 for octet in candidate.split('.')):
            ips.add(candidate)
    ips = sorted(ips)[:5]

    b64_all = re.findall(r'[A-Za-z0-9+/]{40,}={0,2}', text_sample)
    return urls, ips, len(b64_all), b64_all[:3]


def analyze_file(file_path: Path):
    findings = []
    risk_score = 0

    try:
        st = file_path.stat()
        file_size = st.st_size
        modified_str = datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        mode_octal = oct(stat.S_IMODE(st.st_mode))
        with open(file_path, 'rb') as f:
            sample_data = f.read(1024 * 512)  # Read up to 512KB for analysis
    except Exception as e:
        print(f"{RED}[ERROR] Could not read file: {e}{RESET}")
        return

    print(f"\n{BOLD}{WHITE}Target File :{RESET} {CYAN}{file_path.resolve()}{RESET}")
    print(f"{BOLD}{WHITE}File Size   :{RESET} {file_size:,} bytes | {BOLD}{WHITE}Modified:{RESET} {modified_str} | {BOLD}{WHITE}Mode:{RESET} {mode_octal}\n")

    # Tool 1: Hashes
    animate_scan_bar("1. Cryptographic Checksums", 0.35)
    try:
        md5_h, sha1_h, sha256_h = get_file_hashes(file_path)
    except Exception as e:
        print(f"{RED}[ERROR] Could not hash file: {e}{RESET}")
        return

    # Tool 2: Magic Header
    animate_scan_bar("2. Magic-Byte Header ID", 0.35)
    magic_type = detect_magic_header(sample_data)

    # Tool 3: Entropy
    animate_scan_bar("3. Shannon Entropy Analyzer", 0.35)
    entropy = calculate_entropy(sample_data)
    if entropy > 7.2 and not is_known_compressed(sample_data):
        findings.append(f"High Entropy ({entropy:.2f}/8.00) - Possible packed, encrypted, or compressed payload")
        risk_score += 35

    # Tool 4: Anonymous & Temporary Data Detector
    animate_scan_bar("4. Anonymous Data Detector", 0.35)
    anon_extensions = {
        '.tmp', '.temp', '.dmp', '.dump', '.bak', '.old',
        '.enc', '.locked', '.crypt', '.dat', '.bin', '.swp'
    }
    name_lower = file_path.name.lower()
    suffix_lower = file_path.suffix.lower()

    if file_size == 0:
        findings.append("Zero-byte empty/orphaned file detected")
        risk_score += 20

    if suffix_lower in anon_extensions:
        findings.append(f"Anonymous/Temporary or raw binary extension detected ({suffix_lower})")
        risk_score += 30

    if re.match(r'^(tmp|temp|anon|dump|data|unknown|untitled|_[a-z0-9]{6,})', name_lower):
        findings.append("Filename matches anonymous/auto-generated temporary artifact pattern")
        risk_score += 25

    # Tool 5: Extension Masquerading & Header Mismatch
    animate_scan_bar("5. Masquerade & Header Audit", 0.35)
    if re.search(r'\.(pdf|doc|docx|jpg|png|txt|xlsx)\.(exe|bat|cmd|ps1|vbs|scr|js)$', name_lower):
        findings.append("CRITICAL: Double-extension masquerading detected (document disguised as executable)")
        risk_score += 70

    pe_extensions = {'.exe', '.dll', '.sys', '.scr', '.ocx', '.cpl', '.drv', '.efi', '.mui'}
    if sample_data.startswith(b'MZ') and suffix_lower not in pe_extensions:
        findings.append("CRITICAL: Windows PE executable header (MZ) hidden inside a non-executable extension")
        risk_score += 65

    if sample_data.startswith(b'\x7fELF') and suffix_lower in {'.txt', '.jpg', '.png', '.pdf', '.doc'}:
        findings.append("CRITICAL: Linux ELF binary header hidden inside a non-executable file extension")
        risk_score += 65

    # Tool 6: Heuristic Pattern Scan
    animate_scan_bar("6. Heuristic Signature Scan", 0.4)
    suspicious_patterns = [
        (rb'powershell[^\r\n]{0,200}-enc', "Encoded PowerShell execution command detected", 50),
        (rb'cmd\.exe\s*/c', "Embedded Windows command shell execution string", 40),
        (rb'eval\(base64_decode', "Obfuscated script/payload decoder pattern detected", 50),
        (rb'VirtualAlloc|WriteProcessMemory|CreateRemoteThread', "Suspicious process-injection API strings", 55),
        (rb'/bin/sh\s*-i|bash\s*-i', "Interactive reverse-shell command pattern detected", 55),
        (rb'X5O!P%@AP\[4\\PZX54\(P\^\)7CC\)7\}\$EICAR', "EICAR Standard Anti-Virus Test Signature detected", 75),
    ]

    for pattern, description, score_add in suspicious_patterns:
        if re.search(pattern, sample_data, re.IGNORECASE):
            findings.append(description)
            risk_score += score_add

    # Tool 7: IOC & Base64 Extractor
    animate_scan_bar("7. IOC, URL, IP & Base64 Scan", 0.35)
    urls, ips, b64_count, _b64_samples = extract_iocs(sample_data)
    if urls:
        findings.append(f"Embedded URLs found ({len(urls)}): {', '.join(urls[:3])}")
        risk_score += 15
    if ips:
        findings.append(f"Embedded IPv4 addresses found ({len(ips)}): {', '.join(ips[:3])}")
        risk_score += 15
    if b64_count:
        findings.append(f"Long Base64 strings detected ({b64_count} block(s) >= 40 chars)")
        risk_score += 20

    # Tool 8: Permission Audit
    animate_scan_bar("8. File Permission Audit", 0.3)
    if os.name != 'nt' and (st.st_mode & stat.S_IWOTH):
        findings.append("World-writable file permission detected (others can modify this file)")
        risk_score += 15

    # Display Report
    print(f"\n{GRAY}{'=' * 84}{RESET}")
    print(f"{BOLD}{CYAN}  VIRUSSCANNER v1.0.0.9 - INDIVIDUAL FILE REPORT{RESET}")
    print(f"{GRAY}{'=' * 84}{RESET}")
    print(f"  {WHITE}Header  :{RESET} {MAGENTA}{magic_type}{RESET}")
    print(f"  {WHITE}MD5     :{RESET} {GRAY}{md5_h}{RESET}")
    print(f"  {WHITE}SHA-1   :{RESET} {GRAY}{sha1_h}{RESET}")
    print(f"  {WHITE}SHA-256 :{RESET} {GRAY}{sha256_h}{RESET}")
    print(f"  {WHITE}Entropy :{RESET} {YELLOW}{entropy:.4f}{RESET} / 8.0000")

    if risk_score >= 50:
        status = f"{RED}{BOLD}HIGH RISK / THREAT OR ANONYMOUS ARTIFACT DETECTED (Score: {risk_score}){RESET}"
    elif risk_score > 0:
        status = f"{YELLOW}{BOLD}SUSPICIOUS / ANONYMOUS DATA FLAGGED (Score: {risk_score}){RESET}"
    else:
        status = f"{BRIGHT_GREEN}{BOLD}CLEAN - NO THREATS OR ANONYMOUS ARTIFACTS DETECTED (Score: 0){RESET}"

    print(f"  {WHITE}Verdict :{RESET} {status}\n")

    print(f"  {CYAN}{BOLD}Hex & ASCII Header Preview (First 64 Bytes):{RESET}")
    print(hex_preview(sample_data))
    print()

    if findings:
        print(f"  {YELLOW}{BOLD}Detailed Findings ({len(findings)}):{RESET}")
        for idx, item in enumerate(findings, 1):
            print(f"   {RED}[{idx}]{RESET} {item}")
    else:
        print(f"  {BRIGHT_GREEN}[✓] File passed all multi-tool checks cleanly.{RESET}")

    # Optional JSON Report Export
    save_json = input(f"\n{WHITE}Export scan report to JSON file? (y/N): {RESET}").strip().lower()
    if save_json in ('y', 'yes'):
        report_data = {
            "scanner": "VirusScanner v1.0.0.9",
            "owner": "Elijah Atienza",
            "organization": "TokemekiAi",
            "community": "The Shadow Group",
            "scanned_at": datetime.now().isoformat(),
            "file": str(file_path.resolve()),
            "size_bytes": file_size,
            "magic_header": magic_type,
            "entropy": round(entropy, 4),
            "risk_score": risk_score,
            "hashes": {"md5": md5_h, "sha1": sha1_h, "sha256": sha256_h},
            "iocs": {"urls": urls, "ips": ips, "base64_count": b64_count},
            "findings": findings,
        }
        report_name = f"virusscanner_report_{file_path.name}.json"
        try:
            with open(report_name, 'w', encoding='utf-8') as rf:
                json.dump(report_data, rf, indent=2)
            print(f"{BRIGHT_GREEN}[✓] JSON report saved to '{report_name}'.{RESET}")
        except Exception as e:
            print(f"{RED}[✗] Could not save report: {e}{RESET}")

    # Interactive Confirmation before Deletion
    if findings and risk_score >= DELETE_PROMPT_THRESHOLD:
        print(f"\n{GRAY}{'-' * 84}{RESET}")
        confirm = input(f"{YELLOW}{BOLD}[!] Threat/Anonymous data flagged. Confirm automatic deletion of '{file_path.name}'? (y/N): {RESET}").strip().lower()
        if confirm in ('y', 'yes'):
            try:
                os.remove(file_path)
                print(f"{BRIGHT_GREEN}[✓] CONFIRMED: '{file_path.name}' has been permanently deleted.{RESET}")
            except Exception as e:
                print(f"{RED}[✗] Deletion failed: {e}{RESET}")
        else:
            print(f"{CYAN}[i] Deletion aborted by user. File was kept intact.{RESET}")

    print(f"{GRAY}{'=' * 84}{RESET}\n")


def main():
    print_banner()
    animate_boot()

    while True:
        print(f"{CYAN}[1]{RESET} Scan a specific file (8-Tool Deep Scan + JSON Export + Auto-Delete Prompt)")
        print(f"{CYAN}[2]{RESET} Show Banner, Kali/Virus Layout & Authorization Info")
        print(f"{CYAN}[3]{RESET} Exit VirusScanner")
        choice = input(f"\n{BRIGHT_GREEN}VirusScanner@TokemekiAi:~# {RESET}").strip()

        if choice == '1':
            raw_path = input(f"\n{WHITE}Enter the exact path to the individual file to scan: {RESET}").strip().strip('"').strip("'")
            if not raw_path:
                print(f"{YELLOW}[!] No path entered.{RESET}\n")
                continue
            target = Path(raw_path).expanduser()
            if not target.exists():
                print(f"{RED}[!] Error: File not found at '{raw_path}'. Please check the path.{RESET}\n")
            elif target.is_dir():
                print(f"{YELLOW}[!] '{raw_path}' is a directory. Please enter an individual file path.{RESET}\n")
            else:
                analyze_file(target)
        elif choice == '2':
            print_banner()
        elif choice == '3':
            print(f"\n{CYAN}Shutting down VirusScanner v1.0.0.9... Stay secure!{RESET}")
            break
        else:
            print(f"{RED}[!] Invalid option. Choose 1, 2, or 3.{RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{YELLOW}[!] Scan interrupted by user. Exiting safely...{RESET}")
        sys.exit(0)