#!/usr/bin/env python3
"""
Kali Linux Recovery, Antivirus & Defensive Audit Workbench (Python Web Server)

Fixes syntax/escaping bugs in earlier drafts, adds an Antivirus & Malware Scanner
tool (ClamAV / rkhunter / chkrootkit) + safe local scan runner on /api/scan,
and keeps:
- Kali dragon emblem in the center
- Recovery & audit tools on the left and right sides
- Live date & time, current location, and IP address in the top-right corner
- Live text recoloring via color picker and preset swatches
"""

import datetime
import html
import http.server
import json
import os
import shutil
import socket
import socketserver
import subprocess
import sys
import urllib.parse

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))
DEFAULT_LOCATION = os.environ.get("KALI_LOCATION", "Santa Ana, Taytay, Philippines")


def detect_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(0.5)
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"


def run_safe_antivirus_check(target_path: str) -> dict:
    """Run a quick, non-destructive ClamAV / tool availability check on a safe target."""
    resolved = os.path.abspath(target_path or os.getcwd())
    # Block scanning sensitive system directories via the web UI
    forbidden_prefixes = ("/etc", "/root", "/boot", "/proc", "/sys", "/dev")
    if resolved == "/" or any(resolved == p or resolved.startswith(p + "/") for p in forbidden_prefixes):
        return {
            "ok": False,
            "target": resolved,
            "summary": "Blocked: pick a user or project directory instead of a protected system path.",
            "output": "",
        }

    if not os.path.exists(resolved):
        return {
            "ok": False,
            "target": resolved,
            "summary": "Target path does not exist.",
            "output": "",
        }

    clamscan = shutil.which("clamscan")
    if clamscan:
        try:
            proc = subprocess.run(
                [clamscan, "-r", "--infected", resolved],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            combined = (proc.stdout + "\n" + proc.stderr).strip()
            return {
                "ok": proc.returncode in (0, 1),
                "target": resolved,
                "summary": "ClamAV scan finished (0 = clean, 1 = threats found).",
                "output": combined[-2500:] if combined else "No output returned.",
            }
        except Exception as exc:
            return {
                "ok": False,
                "target": resolved,
                "summary": f"ClamAV execution error: {exc}",
                "output": "",
            }

    # Fallback when clamscan is not installed: count files & check executable permissions
    file_count = 0
    exec_files = []
    for root_dir, _, files in os.walk(resolved):
        for fname in files:
            file_count += 1
            fpath = os.path.join(root_dir, fname)
            if os.access(fpath, os.X_OK) and len(exec_files) < 15:
                exec_files.append(fpath)
            if file_count >= 500:
                break
        if file_count >= 500:
            break

    lines = [
        "clamscan not installed. Install with: sudo apt update && sudo apt install -y clamav clamav-daemon",
        f"Inspected up to 500 files under: {resolved}",
        f"Total files counted: {file_count}",
        f"Executable files sample ({len(exec_files)}): " + (", ".join(exec_files) if exec_files else "none"),
    ]
    return {
        "ok": True,
        "target": resolved,
        "summary": "Static file inventory completed (ClamAV not installed).",
        "output": "\n".join(lines),
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Kali Linux Recovery, Antivirus & Audit Workbench</title>
  <style>
    :root {
      --accent: #38bdf8;
      --text-primary: #e2e8f0;
      --text-muted: #94a3b8;
      --bg-dark: #070b14;
      --panel-bg: rgba(13, 20, 36, 0.88);
      --panel-border: rgba(148, 163, 184, 0.24);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      min-height: 100vh;
      background:
        radial-gradient(circle at 50% 42%, rgba(56, 189, 248, 0.14), transparent 55%),
        radial-gradient(circle at 15% 15%, rgba(139, 92, 246, 0.10), transparent 45%),
        var(--bg-dark);
      color: var(--text-primary);
      font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
      display: flex;
      flex-direction: column;
      overflow-x: hidden;
    }

    .top-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 1rem;
      padding: 1rem 1.5rem;
      border-bottom: 1px solid var(--panel-border);
      background: rgba(8, 13, 25, 0.88);
      backdrop-filter: blur(10px);
    }

    .brand-title h1 {
      font-size: 1.15rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      color: var(--accent);
    }

    .brand-title p {
      font-size: 0.8rem;
      color: var(--text-muted);
      margin-top: 0.15rem;
    }

    .top-right-hud {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.75rem;
      margin-left: auto;
    }

    .hud-box {
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 10px;
      padding: 0.55rem 0.85rem;
      font-size: 0.78rem;
      line-height: 1.35;
      min-width: 170px;
    }

    .hud-label {
      font-size: 0.65rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      display: block;
    }

    .hud-value {
      font-weight: 600;
      color: var(--text-primary);
      font-variant-numeric: tabular-nums;
    }

    .ip-row {
      display: flex;
      align-items: center;
      gap: 0.35rem;
      margin-top: 0.1rem;
    }

    .ip-input {
      width: 116px;
      background: rgba(15, 23, 42, 0.92);
      border: 1px solid var(--panel-border);
      border-radius: 5px;
      color: var(--accent);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.76rem;
      padding: 0.15rem 0.35rem;
    }

    .mini-btn {
      background: rgba(56, 189, 248, 0.14);
      border: 1px solid rgba(56, 189, 248, 0.4);
      color: var(--accent);
      border-radius: 5px;
      padding: 0.18rem 0.45rem;
      font-size: 0.7rem;
      cursor: pointer;
      font-weight: 600;
    }

    .mini-btn:hover {
      background: rgba(56, 189, 248, 0.25);
    }

    .color-box {
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 10px;
      padding: 0.55rem 0.8rem;
    }

    .color-controls {
      display: flex;
      align-items: center;
      gap: 0.4rem;
    }

    input[type="color"] {
      width: 28px;
      height: 24px;
      border: none;
      background: transparent;
      cursor: pointer;
    }

    .swatch {
      width: 18px;
      height: 18px;
      border-radius: 50%;
      border: 1px solid rgba(255, 255, 255, 0.35);
      cursor: pointer;
    }

    .workbench-grid {
      flex: 1;
      display: grid;
      grid-template-columns: minmax(270px, 1fr) minmax(320px, 1.15fr) minmax(270px, 1fr);
      gap: 1.25rem;
      padding: 1.25rem 1.5rem 2rem;
      align-items: start;
    }

    @media (max-width: 1050px) {
      .workbench-grid {
        grid-template-columns: 1fr;
      }
    }

    .side-column {
      display: flex;
      flex-direction: column;
      gap: 0.85rem;
    }

    .column-heading {
      font-size: 0.82rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--accent);
      padding-bottom: 0.35rem;
      border-bottom: 1px solid var(--panel-border);
    }

    .tool-card {
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 12px;
      padding: 0.85rem 1rem;
      transition: transform 0.15s ease, border-color 0.15s ease;
    }

    .tool-card:hover {
      transform: translateY(-1px);
      border-color: var(--accent);
    }

    .tool-card.active {
      border-color: var(--accent);
      box-shadow: 0 0 0 1px var(--accent);
    }

    .tool-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
    }

    .tool-title {
      font-size: 0.92rem;
      font-weight: 700;
      color: var(--text-primary);
    }

    .tool-tag {
      font-size: 0.66rem;
      padding: 0.12rem 0.45rem;
      border-radius: 999px;
      background: rgba(56, 189, 248, 0.14);
      color: var(--accent);
      border: 1px solid rgba(56, 189, 248, 0.35);
      white-space: nowrap;
    }

    .tool-desc {
      font-size: 0.78rem;
      color: var(--text-muted);
      margin: 0.35rem 0 0.6rem;
      line-height: 1.4;
    }

    .cmd-strip {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.4rem;
      background: rgba(2, 6, 23, 0.88);
      border: 1px solid rgba(148, 163, 184, 0.18);
      border-radius: 7px;
      padding: 0.4rem 0.55rem;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.73rem;
      color: var(--accent);
      overflow-x: auto;
    }

    .tool-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      margin-top: 0.55rem;
    }

    .action-btn {
      flex: 1;
      min-width: 90px;
      background: rgba(56, 189, 248, 0.12);
      border: 1px solid rgba(56, 189, 248, 0.38);
      color: var(--text-primary);
      border-radius: 7px;
      padding: 0.38rem 0.6rem;
      font-size: 0.75rem;
      font-weight: 600;
      cursor: pointer;
    }

    .action-btn:hover {
      background: rgba(56, 189, 248, 0.24);
      color: var(--accent);
    }

    .center-stage {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: 1rem;
      padding: 1rem;
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 16px;
    }

    .kali-emblem-wrap {
      width: 170px;
      height: 170px;
      border-radius: 50%;
      display: grid;
      place-items: center;
      background: radial-gradient(circle, rgba(56, 189, 248, 0.18), rgba(15, 23, 42, 0.92) 72%);
      border: 2px solid var(--accent);
      box-shadow: 0 0 32px rgba(56, 189, 248, 0.22);
    }

    .center-title {
      font-size: 1.25rem;
      font-weight: 800;
      color: var(--accent);
    }

    .center-sub {
      font-size: 0.82rem;
      color: var(--text-muted);
      max-width: 420px;
      line-height: 1.45;
    }

    .inspector-panel {
      width: 100%;
      text-align: left;
      background: rgba(2, 6, 23, 0.88);
      border: 1px solid var(--panel-border);
      border-radius: 12px;
      padding: 0.9rem 1rem;
    }

    .inspector-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.45rem;
    }

    .inspector-title {
      font-size: 0.9rem;
      font-weight: 700;
      color: var(--accent);
    }

    .inspector-body {
      font-size: 0.8rem;
      color: var(--text-primary);
      line-height: 1.5;
      margin-bottom: 0.6rem;
    }

    .inspector-cmd {
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid rgba(148, 163, 184, 0.25);
      border-radius: 8px;
      padding: 0.55rem 0.7rem;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.76rem;
      color: var(--accent);
      white-space: pre-wrap;
      word-break: break-all;
    }

    .scan-box {
      margin-top: 0.65rem;
      display: flex;
      gap: 0.4rem;
    }

    .scan-input {
      flex: 1;
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid var(--panel-border);
      border-radius: 7px;
      color: var(--text-primary);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.75rem;
      padding: 0.35rem 0.55rem;
    }

    .output-log {
      margin-top: 0.55rem;
      background: rgba(2, 6, 23, 0.95);
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 8px;
      padding: 0.5rem 0.65rem;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.73rem;
      color: var(--accent);
      white-space: pre-wrap;
      max-height: 160px;
      overflow-y: auto;
    }

    .status-toast {
      font-size: 0.75rem;
      color: var(--accent);
      margin-top: 0.45rem;
      min-height: 1.1rem;
    }
  </style>
</head>
<body>
  <header class="top-bar">
    <div class="brand-title">
      <h1>KALI LINUX RECOVERY, ANTIVIRUS &amp; AUDIT WORKBENCH</h1>
      <p>Authorized system recovery, antivirus scanning, hash/account audit &amp; disk repair</p>
    </div>

    <div class="top-right-hud">
      <div class="hud-box">
        <span class="hud-label">Date &amp; Time</span>
        <div id="clockDisplay" class="hud-value">Loading...</div>
      </div>

      <div class="hud-box">
        <span class="hud-label">Current Location</span>
        <div id="locationDisplay" class="hud-value">Santa Ana, Taytay, Philippines</div>
      </div>

      <div class="hud-box">
        <span class="hud-label">IP Address</span>
        <div class="ip-row">
          <input id="ipInput" class="ip-input" type="text" value="Detecting..." aria-label="IP Address" />
          <button id="refreshIpBtn" class="mini-btn" type="button" title="Refresh IP">Refresh</button>
          <button id="copyIpBtn" class="mini-btn" type="button" title="Copy IP">Copy</button>
        </div>
      </div>

      <div class="color-box">
        <span class="hud-label">Text &amp; Accent Color</span>
        <div class="color-controls">
          <input id="colorPicker" type="color" value="#38bdf8" aria-label="Choose text color" />
          <button class="swatch" type="button" data-color="#38bdf8" style="background:#38bdf8" title="Sky Cyan"></button>
          <button class="swatch" type="button" data-color="#4ade80" style="background:#4ade80" title="Terminal Green"></button>
          <button class="swatch" type="button" data-color="#f472b6" style="background:#f472b6" title="Neon Pink"></button>
          <button class="swatch" type="button" data-color="#facc15" style="background:#facc15" title="Amber Gold"></button>
          <button class="swatch" type="button" data-color="#e2e8f0" style="background:#e2e8f0" title="Crisp Silver"></button>
        </div>
      </div>
    </div>
  </header>

  <main class="workbench-grid">
    <section class="side-column" aria-label="Left Recovery and Antivirus Tools">
      <h2 class="column-heading">Antivirus, Accounts &amp; Boot</h2>
      <div id="leftToolsList"></div>
    </section>

    <section class="center-stage" aria-label="Kali Emblem and Tool Inspector">
      <div class="kali-emblem-wrap" title="Kali Linux Emblem">
        <svg viewBox="0 0 120 120" width="128" height="128" role="img" aria-label="Kali Dragon Logo">
          <defs>
            <linearGradient id="kaliGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="currentColor" stop-opacity="1" />
              <stop offset="100%" stop-color="currentColor" stop-opacity="0.55" />
            </linearGradient>
          </defs>
          <circle cx="60" cy="60" r="54" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="6 4" opacity="0.55" />
          <path
            fill="url(#kaliGrad)"
            d="M68 18c-8 4-14 11-16 19-7 1-14 5-18 11-5 7-6 16-3 24-6 3-11 8-14 14 7-1 14-3 19-7 1 6 5 11 11 14-1-5 0-10 3-14 5 5 12 8 19 8 9 0 18-5 23-13 4-6 5-14 3-21 5-3 9-8 11-14-5 1-10 1-15-1-2-7-7-13-14-16 2-5 6-10 12-12-5-2-10-2-14-1zM46 50a3 3 0 1 1 0 6 3 3 0 0 1 0-6z"
          />
          <text x="60" y="109" text-anchor="middle" fill="currentColor" font-size="11" font-weight="800" letter-spacing="2.5">KALI</text>
        </svg>
      </div>

      <h2 class="center-title">Kali Recovery Hub</h2>
      <p class="center-sub">
        Select any antivirus, recovery, or audit tool on either side to inspect commands, run a safe folder check, or recolor text.
      </p>

      <div class="inspector-panel">
        <div class="inspector-top">
          <span id="inspectorTitle" class="inspector-title">ClamAV Antivirus &amp; Signature Scan</span>
          <button id="copyInspectorBtn" class="mini-btn" type="button">Copy Command</button>
        </div>
        <p id="inspectorBody" class="inspector-body">
          Update ClamAV malware signatures with freshclam and scan directories or mounted partitions for known threats.
        </p>
        <div id="inspectorCmd" class="inspector-cmd">sudo freshclam && sudo clamscan -r --infected /home</div>

        <div class="scan-box">
          <input id="scanPathInput" class="scan-input" type="text" value="." aria-label="Folder path to scan" />
          <button id="runAvScanBtn" class="mini-btn" type="button">Run AV Check</button>
        </div>

        <div class="tool-actions">
          <button id="simulateBtn" class="action-btn" type="button">Preview Output</button>
          <button id="recolorAllBtn" class="action-btn" type="button">Cycle Text Color</button>
        </div>
        <div id="outputLog" class="output-log">Ready. Click "Run AV Check" to scan a safe folder or "Preview Output" for sample output.</div>
        <div id="statusToast" class="status-toast"></div>
      </div>
    </section>

    <section class="side-column" aria-label="Right Disk and Forensic Tools">
      <h2 class="column-heading">Disk, Filesystem &amp; Forensic</h2>
      <div id="rightToolsList"></div>
    </section>
  </main>

  <script>
    const LEFT_TOOLS = [
      {
        id: "clamav-scan",
        name: "ClamAV Antivirus & Signature Scan",
        tag: "Antivirus",
        desc: "Update virus definitions with freshclam and scan files or mounted disks for malware signatures.",
        cmd: "sudo freshclam && sudo clamscan -r --infected /home",
        preview: "[AV] ClamAV database up to date | 0 infected files found in /home"
      },
      {
        id: "rootkit-audit",
        name: "Rootkit & Integrity Check (rkhunter)",
        tag: "Antivirus",
        desc: "Check binaries, hidden files, and system startup hooks for rootkit indicators using rkhunter.",
        cmd: "sudo rkhunter --update && sudo rkhunter --check --skip-keypress",
        preview: "[RKHUNTER] System checks complete: 0 rootkit warnings detected"
      },
      {
        id: "shadow-export",
        name: "Shadow & Passwd Hash Audit",
        tag: "Credentials",
        desc: "Inspect local accounts from /etc/passwd and password hash entries from /etc/shadow on authorized systems.",
        cmd: "sudo awk -F: '($2 != "*" && $2 != "!") {print $1":"$2}' /etc/shadow",
        preview: "[AUDIT] root:$y$j9T$... (yescrypt) | kali:$y$j9T$... (yescrypt)"
      },
      {
        id: "unshadow-jtr",
        name: "Unshadow + John Audit Prep",
        tag: "Hash Audit",
        desc: "Combine /etc/passwd and /etc/shadow with unshadow into a restricted file for authorized password audits.",
        cmd: "sudo unshadow /etc/passwd /etc/shadow > ~/authorized_hashes.txt && chmod 600 ~/authorized_hashes.txt",
        preview: "[OK] Exported combined hashes to ~/authorized_hashes.txt (permissions 0600)"
      },
      {
        id: "grub-repair",
        name: "GRUB2 & EFI Boot Repair",
        tag: "Boot",
        desc: "Reinstall GRUB2 on EFI or BIOS systems after a kernel or bootloader update breaks startup.",
        cmd: "sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=kali && sudo update-grub",
        preview: "[BOOT] Installing for x86_64-efi platform. Installation finished. No error reported."
      },
      {
        id: "apt-dpkg-fix",
        name: "APT & DPKG Broken Package Fix",
        tag: "Packages",
        desc: "Clear stale package locks, finish pending dpkg configurations, and fix broken dependencies.",
        cmd: "sudo rm -f /var/lib/dpkg/lock* /var/cache/apt/archives/lock && sudo dpkg --configure -a && sudo apt --fix-broken install -y",
        preview: "[APT] Stale locks removed; package database healthy."
      }
    ];

    const RIGHT_TOOLS = [
      {
        id: "fsck-check",
        name: "Filesystem Integrity (fsck)",
        tag: "Filesystem",
        desc: "Check and repair ext4/filesystem errors on unmounted partitions after power loss or forced reboot.",
        cmd: "sudo fsck -f -y /dev/sdXY",
        preview: "[FSCK] /dev/sdXY: clean, 148290/2048000 files, 1984210/8192000 blocks"
      },
      {
        id: "testdisk-part",
        name: "TestDisk Partition Recovery",
        tag: "Partitions",
        desc: "Scan storage devices for lost partitions, rebuild partition tables, and restore boot sectors.",
        cmd: "sudo testdisk /log /dev/sdX",
        preview: "[TESTDISK] Scanning drive geometry for lost Linux/EFI partition headers..."
      },
      {
        id: "photorec-carve",
        name: "PhotoRec File Carving",
        tag: "File Recovery",
        desc: "Recover deleted documents, archives, and media from unallocated space into a separate target folder.",
        cmd: "mkdir -p ~/recovered_files && sudo photorec /d ~/recovered_files /dev/sdX",
        preview: "[PHOTOREC] Writing carved files to ~/recovered_files"
      },
      {
        id: "ddrescue-clone",
        name: "GNU ddrescue Disk Imaging",
        tag: "Cloning",
        desc: "Clone a failing drive to an image file while recording bad sectors in a resumable mapfile.",
        cmd: "sudo ddrescue -f -n /dev/sdX ~/disk_image.img ~/ddrescue.mapfile",
        preview: "[DDRESCUE] Pass 1 complete; mapfile saved to ~/ddrescue.mapfile"
      },
      {
        id: "luks-unlock",
        name: "LUKS Encrypted Volume Check",
        tag: "Encryption",
        desc: "Inspect LUKS headers and unlock an encrypted Kali partition for authorized data recovery.",
        cmd: "sudo cryptsetup luksDump /dev/sdXY && sudo cryptsetup open /dev/sdXY kali_recovery",
        preview: "[LUKS] Header verified; unlocked mapping at /dev/mapper/kali_recovery"
      },
      {
        id: "net-diag",
        name: "Network & Interface Recovery",
        tag: "Network",
        desc: "Inspect network interfaces, routing table, DNS resolution, and restart NetworkManager.",
        cmd: "ip -br addr && ip route && sudo systemctl restart NetworkManager",
        preview: "[NET] Interfaces active; default route present; NetworkManager running"
      }
    ];

    const PRESET_COLORS = ["#38bdf8", "#4ade80", "#f472b6", "#facc15", "#e2e8f0", "#fb923c"];
    let swatchIdx = 0;

    function escapeHtml(str) {
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function applyTextColor(hex) {
      document.documentElement.style.setProperty("--accent", hex);
      document.documentElement.style.setProperty("--text-primary", hex);
      document.getElementById("colorPicker").value = hex;
      try {
        localStorage.setItem("kali_workbench_color", hex);
      } catch (_) {}
    }

    function renderToolCard(tool) {
      const card = document.createElement("div");
      card.className = "tool-card";
      card.dataset.toolId = tool.id;
      card.innerHTML = `
        <div class="tool-header">
          <span class="tool-title">${escapeHtml(tool.name)}</span>
          <span class="tool-tag">${escapeHtml(tool.tag)}</span>
        </div>
        <p class="tool-desc">${escapeHtml(tool.desc)}</p>
        <div class="cmd-strip">
          <code>${escapeHtml(tool.cmd)}</code>
        </div>
        <div class="tool-actions">
          <button class="action-btn select-btn" type="button">Inspect</button>
          <button class="action-btn copy-btn" type="button">Copy</button>
        </div>
      `;

      card.querySelector(".select-btn").addEventListener("click", () => selectTool(tool));
      card.querySelector(".copy-btn").addEventListener("click", () => {
        selectTool(tool);
        copyText(tool.cmd, `Copied command for ${tool.name}`);
      });
      return card;
    }

    function selectTool(tool) {
      document.querySelectorAll(".tool-card").forEach((el) => {
        el.classList.toggle("active", el.dataset.toolId === tool.id);
      });
      document.getElementById("inspectorTitle").textContent = tool.name;
      document.getElementById("inspectorBody").textContent = tool.desc;
      document.getElementById("inspectorCmd").textContent = tool.cmd;
      document.getElementById("simulateBtn").dataset.preview = tool.preview;
      document.getElementById("statusToast").textContent = `Selected: ${tool.name}`;
    }

    function copyText(text, msg) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).catch(() => {});
      }
      document.getElementById("statusToast").textContent = msg;
    }

    function updateClock() {
      const now = new Date();
      const formatted = now.toLocaleString(undefined, {
        weekday: "short",
        year: "numeric",
        month: "short",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit"
      });
      document.getElementById("clockDisplay").textContent = formatted;
    }

    async function fetchIpAddress() {
      const ipInput = document.getElementById("ipInput");
      ipInput.value = "Checking...";
      try {
        const res = await fetch("/api/telemetry", { cache: "no-store" });
        if (res.ok) {
          const data = await res.json();
          if (data.ip) ipInput.value = data.ip;
          if (data.location) document.getElementById("locationDisplay").textContent = data.location;
          return;
        }
      } catch (_) {}
      ipInput.value = "127.0.0.1";
    }

    async function runAvCheck() {
      const target = document.getElementById("scanPathInput").value.trim() || ".";
      const logEl = document.getElementById("outputLog");
      logEl.textContent = `Scanning ${target}...`;
      try {
        const url = `/api/scan?path=${encodeURIComponent(target)}`;
        const res = await fetch(url, { cache: "no-store" });
        const data = await res.json();
        logEl.textContent = `${data.summary}
Target: ${data.target}

${data.output || ""}`;
      } catch (err) {
        logEl.textContent = `Scan request failed: ${err}`;
      }
    }

    const leftContainer = document.getElementById("leftToolsList");
    const rightContainer = document.getElementById("rightToolsList");
    LEFT_TOOLS.forEach((t) => leftContainer.appendChild(renderToolCard(t)));
    RIGHT_TOOLS.forEach((t) => rightContainer.appendChild(renderToolCard(t)));
    selectTool(LEFT_TOOLS[0]);

    const colorPicker = document.getElementById("colorPicker");
    colorPicker.addEventListener("input", (e) => applyTextColor(e.target.value));
    document.querySelectorAll(".swatch").forEach((btn) => {
      btn.addEventListener("click", () => applyTextColor(btn.dataset.color));
    });
    document.getElementById("recolorAllBtn").addEventListener("click", () => {
      swatchIdx = (swatchIdx + 1) % PRESET_COLORS.length;
      applyTextColor(PRESET_COLORS[swatchIdx]);
      document.getElementById("statusToast").textContent = `Recolored text to ${PRESET_COLORS[swatchIdx]}`;
    });

    try {
      const saved = localStorage.getItem("kali_workbench_color");
      if (saved) applyTextColor(saved);
    } catch (_) {}

    document.getElementById("copyInspectorBtn").addEventListener("click", () => {
      const cmd = document.getElementById("inspectorCmd").textContent;
      copyText(cmd, "Copied command to clipboard");
    });

    document.getElementById("simulateBtn").addEventListener("click", (e) => {
      const preview = e.currentTarget.dataset.preview || "";
      document.getElementById("outputLog").textContent = preview;
      document.getElementById("statusToast").textContent = "Displayed sample preview";
    });

    document.getElementById("runAvScanBtn").addEventListener("click", runAvCheck);
    document.getElementById("refreshIpBtn").addEventListener("click", fetchIpAddress);
    document.getElementById("copyIpBtn").addEventListener("click", () => {
      const val = document.getElementById("ipInput").value;
      copyText(val, `Copied IP: ${val}`);
    });

    updateClock();
    setInterval(updateClock, 1000);
    fetchIpAddress();
  </script>
</body>
</html>
"""


class KaliWorkbenchHandler(http.server.BaseHTTPRequestHandler):
    def _client_ip(self) -> str:
        forwarded = self.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
        if self.client_address and self.client_address[0] not in ("127.0.0.1", "::1"):
            return self.client_address[0]
        return detect_local_ip()

    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/telemetry":
            self._send_json(
                200,
                {
                    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    "ip": self._client_ip(),
                    "location": DEFAULT_LOCATION,
                },
            )
            return

        if parsed.path == "/api/scan":
            qs = urllib.parse.parse_qs(parsed.query)
            target = qs.get("path", ["."])[0]
            result = run_safe_antivirus_check(target)
            self._send_json(200, result)
            return

        body = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        sys.stdout.write(f"[{self.log_date_time_string()}] {self.client_address[0]} - {format % args}\n")
        sys.stdout.flush()


class ReusableThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    with ReusableThreadingHTTPServer((HOST, PORT), KaliWorkbenchHandler) as httpd:
        print(f"Kali Recovery & Antivirus Workbench running at http://{HOST}:{PORT} (Location: {DEFAULT_LOCATION})")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down Kali Recovery Workbench...")
            httpd.server_close()


if __name__ == "__main__":
    main()
