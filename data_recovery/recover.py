#!/usr/bin/env python3
"""
Kali Linux Recovery, Antivirus & Defensive Audit Workbench (v2.2.3.0)

Python web server providing:
- Kali dragon emblem in the center with glow/pulse controls
- Recovery, antivirus & defensive audit tools on the left and right sides
- Search/tag filtering, compact mode toggle, and live text/accent recoloring
- Live date & time, current location, and IP address in the top-right HUD
- Safe local antivirus/inventory scan runner on /api/scan and binary check on /api/tools
"""

import datetime
import http.server
import json
import os
import platform
import shutil
import socket
import socketserver
import subprocess
import sys
import urllib.parse

VERSION = "2.2.3.0"
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))
DEFAULT_LOCATION = os.environ.get("KALI_LOCATION", "Santa Ana, Taytay, Philippines")

AUDIT_BINARIES = [
    "clamscan",
    "freshclam",
    "rkhunter",
    "chkrootkit",
    "fsck",
    "cryptsetup",
    "testdisk",
    "photorec",
    "ddrescue",
    "john",
]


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


def get_installed_binaries() -> dict:
    return {name: shutil.which(name) is not None for name in AUDIT_BINARIES}


def run_safe_antivirus_check(target_path: str) -> dict:
    """Run a quick, non-destructive ClamAV / tool availability check on a safe target."""
    resolved = os.path.abspath(target_path or os.getcwd())
    forbidden_prefixes = ("/etc", "/root", "/boot", "/proc", "/sys", "/dev")
    if resolved == "/" or any(resolved == p or resolved.startswith(p + "/") for p in forbidden_prefixes):
        return {
            "ok": False,
            "version": VERSION,
            "target": resolved,
            "summary": "Blocked: pick a user or project directory instead of a protected system path.",
            "output": "",
        }

    if not os.path.exists(resolved):
        return {
            "ok": False,
            "version": VERSION,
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
                "version": VERSION,
                "target": resolved,
                "summary": "ClamAV scan finished (0 = clean, 1 = threats found).",
                "output": combined[-2500:] if combined else "No output returned.",
            }
        except Exception as exc:
            return {
                "ok": False,
                "version": VERSION,
                "target": resolved,
                "summary": f"ClamAV execution error: {exc}",
                "output": "",
            }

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
        f"[v{VERSION}] clamscan not installed. Install with: sudo apt update && sudo apt install -y clamav clamav-daemon",
        f"Inspected up to 500 files under: {resolved}",
        f"Total files counted: {file_count}",
        f"Executable files sample ({len(exec_files)}): " + (", ".join(exec_files) if exec_files else "none"),
    ]
    return {
        "ok": True,
        "version": VERSION,
        "target": resolved,
        "summary": "Static file inventory completed (ClamAV not installed).",
        "output": "\n".join(lines),
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Kali Linux Recovery, Antivirus &amp; Audit Workbench v2.2.3.0</title>
  <style>
    :root {
      --accent: #38bdf8;
      --text-primary: #e2e8f0;
      --text-muted: #94a3b8;
      --bg-dark: #070b14;
      --panel-bg: rgba(13, 20, 36, 0.88);
      --panel-border: rgba(148, 163, 184, 0.24);
      --card-pad: 0.85rem 1rem;
      --grid-gap: 1.25rem;
    }

    body.compact-mode {
      --card-pad: 0.62rem 0.8rem;
      --grid-gap: 0.85rem;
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
      display: flex;
      align-items: center;
      gap: 0.5rem;
      flex-wrap: wrap;
    }

    .ver-badge {
      font-size: 0.68rem;
      font-weight: 700;
      padding: 0.14rem 0.5rem;
      border-radius: 999px;
      background: rgba(56, 189, 248, 0.16);
      border: 1px solid var(--accent);
      color: var(--accent);
      letter-spacing: 0.05em;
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
      flex-wrap: wrap;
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

    .toolbar-strip {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
      padding: 0.7rem 1.5rem 0;
    }

    .filter-group {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
      flex: 1;
    }

    .search-input {
      min-width: 210px;
      max-width: 300px;
      flex: 1;
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 8px;
      color: var(--text-primary);
      font-size: 0.78rem;
      padding: 0.38rem 0.65rem;
    }

    .filter-pill {
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      color: var(--text-muted);
      border-radius: 999px;
      padding: 0.26rem 0.65rem;
      font-size: 0.72rem;
      font-weight: 600;
      cursor: pointer;
    }

    .filter-pill.active,
    .filter-pill:hover {
      border-color: var(--accent);
      color: var(--accent);
      background: rgba(56, 189, 248, 0.14);
    }

    .ui-controls-right {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .workbench-grid {
      flex: 1;
      display: grid;
      grid-template-columns: minmax(270px, 1fr) minmax(330px, 1.15fr) minmax(270px, 1fr);
      gap: var(--grid-gap);
      padding: 1rem 1.5rem 2rem;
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
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .tool-card {
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 12px;
      padding: var(--card-pad);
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
      min-width: 85px;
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
      gap: 0.9rem;
      padding: 1.1rem;
      background: var(--panel-bg);
      border: 1px solid var(--panel-border);
      border-radius: 16px;
    }

    @keyframes emblemPulse {
      0%, 100% {
        transform: scale(1);
        box-shadow: 0 0 28px rgba(56, 189, 248, 0.22);
      }
      50% {
        transform: scale(1.035);
        box-shadow: 0 0 42px rgba(56, 189, 248, 0.42);
      }
    }

    .kali-emblem-wrap {
      width: 176px;
      height: 176px;
      border-radius: 50%;
      display: grid;
      place-items: center;
      background: radial-gradient(circle, rgba(56, 189, 248, 0.2), rgba(15, 23, 42, 0.94) 72%);
      border: 2px solid var(--accent);
      box-shadow: 0 0 32px rgba(56, 189, 248, 0.24);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .kali-emblem-wrap.pulsing {
      animation: emblemPulse 3s ease-in-out infinite;
    }

    .emblem-controls {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.4rem;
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
      gap: 0.5rem;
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
      max-height: 170px;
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
      <h1>
        KALI LINUX RECOVERY, ANTIVIRUS &amp; AUDIT WORKBENCH
        <span class="ver-badge">v2.2.3.0</span>
      </h1>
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
          <button id="resetColorBtn" class="mini-btn" type="button" title="Reset to Sky Cyan">Reset</button>
        </div>
      </div>
    </div>
  </header>

  <div class="toolbar-strip">
    <div class="filter-group" role="group" aria-label="Tool filters">
      <input id="toolSearch" class="search-input" type="search" placeholder="Filter tools by name, tag, or command..." aria-label="Search tools" />
      <button class="filter-pill active" type="button" data-tag="ALL">All</button>
      <button class="filter-pill" type="button" data-tag="Antivirus">Antivirus</button>
      <button class="filter-pill" type="button" data-tag="Credentials">Credentials</button>
      <button class="filter-pill" type="button" data-tag="Boot">Boot</button>
      <button class="filter-pill" type="button" data-tag="Filesystem">Filesystem</button>
      <button class="filter-pill" type="button" data-tag="File Recovery">Recovery</button>
    </div>

    <div class="ui-controls-right">
      <button id="checkBinariesBtn" class="mini-btn" type="button">Check Host Binaries</button>
      <button id="compactToggleBtn" class="mini-btn" type="button">Compact Layout</button>
      <button id="clearLogBtn" class="mini-btn" type="button">Clear Log</button>
    </div>
  </div>

  <main class="workbench-grid">
    <section class="side-column" aria-label="Left Recovery and Antivirus Tools">
      <h2 class="column-heading">
        <span>Antivirus, Accounts &amp; Boot</span>
        <span id="leftCount">0</span>
      </h2>
      <div id="leftToolsList" class="side-column"></div>
    </section>

    <section class="center-stage" aria-label="Kali Emblem and Tool Inspector">
      <div id="kaliEmblemWrap" class="kali-emblem-wrap pulsing" title="Kali Linux Dragon Emblem v2.2.3.0">
        <svg viewBox="0 0 128 128" width="138" height="138" role="img" aria-label="Kali Dragon Logo">
          <defs>
            <linearGradient id="kaliGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="currentColor" stop-opacity="1" />
              <stop offset="55%" stop-color="currentColor" stop-opacity="0.82" />
              <stop offset="100%" stop-color="currentColor" stop-opacity="0.45" />
            </linearGradient>
          </defs>
          <circle cx="64" cy="64" r="58" fill="none" stroke="currentColor" stroke-width="1.8" stroke-dasharray="7 4" opacity="0.6" />
          <circle cx="64" cy="64" r="51" fill="none" stroke="currentColor" stroke-width="0.9" opacity="0.28" />
          <path
            fill="url(#kaliGrad)"
            d="M72 18c-9 4-15 12-17 21-8 1-15 5-20 12-5 8-6 18-3 26-7 3-12 9-15 16 8-1 15-3 21-8 1 7 6 12 12 15-1-6 0-11 4-16 5 5 13 9 21 9 10 0 19-5 25-14 4-7 5-15 3-23 5-3 10-9 12-15-5 1-11 1-16-1-2-8-8-14-15-17 2-6 7-11 13-13-5-2-10-2-15-1zM49 52a3.2 3.2 0 1 1 0 6.4 3.2 3.2 0 0 1 0-6.4z"
          />
          <text x="64" y="114" text-anchor="middle" fill="currentColor" font-size="11.5" font-weight="800" letter-spacing="3">KALI</text>
        </svg>
      </div>

      <div class="emblem-controls">
        <button id="togglePulseBtn" class="mini-btn" type="button">Pulse: ON</button>
        <button id="telemetryBtn" class="mini-btn" type="button">Host Telemetry</button>
      </div>

      <h2 class="center-title">Kali Recovery Hub</h2>
      <p class="center-sub">
        Select any antivirus, recovery, or audit tool on either side to inspect commands, run a safe folder check, or customize text and layout.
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
        <div id="outputLog" class="output-log">[v2.2.3.0] Ready. Click "Run AV Check" to scan a safe folder or "Preview Output" for sample output.</div>
        <div id="statusToast" class="status-toast"></div>
      </div>
    </section>

    <section class="side-column" aria-label="Right Disk and Forensic Tools">
      <h2 class="column-heading">
        <span>Disk, Filesystem &amp; Forensic</span>
        <span id="rightCount">0</span>
      </h2>
      <div id="rightToolsList" class="side-column"></div>
    </section>
  </main>

  <script>
    const DEFAULT_COLOR = "#38bdf8";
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
        cmd: "sudo awk -F: '($2 != \"*\" && $2 != \"!\") {print $1\":\"$2}' /etc/shadow",
        preview: "[AUDIT] root:$y$j9T$... (yescrypt) | kali:$y$j9T$... (yescrypt)"
      },
      {
        id: "unshadow-jtr",
        name: "Unshadow + John Audit Prep",
        tag: "Credentials",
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
        tag: "Boot",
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
        tag: "Filesystem",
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
        tag: "File Recovery",
        desc: "Clone a failing drive to an image file while recording bad sectors in a resumable mapfile.",
        cmd: "sudo ddrescue -f -n /dev/sdX ~/disk_image.img ~/ddrescue.mapfile",
        preview: "[DDRESCUE] Pass 1 complete; mapfile saved to ~/ddrescue.mapfile"
      },
      {
        id: "luks-unlock",
        name: "LUKS Encrypted Volume Check",
        tag: "Filesystem",
        desc: "Inspect LUKS headers and unlock an encrypted Kali partition for authorized data recovery.",
        cmd: "sudo cryptsetup luksDump /dev/sdXY && sudo cryptsetup open /dev/sdXY kali_recovery",
        preview: "[LUKS] Header verified; unlocked mapping at /dev/mapper/kali_recovery"
      },
      {
        id: "net-diag",
        name: "Network & Interface Recovery",
        tag: "Boot",
        desc: "Inspect network interfaces, routing table, DNS resolution, and restart NetworkManager.",
        cmd: "ip -br addr && ip route && sudo systemctl restart NetworkManager",
        preview: "[NET] Interfaces active; default route present; NetworkManager running"
      }
    ];

    const PRESET_COLORS = ["#38bdf8", "#4ade80", "#f472b6", "#facc15", "#e2e8f0", "#fb923c"];
    let swatchIdx = 0;
    let activeTag = "ALL";
    let selectedToolId = LEFT_TOOLS[0].id;
    let telemetryCache = null;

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

    function matchesFilter(tool, query) {
      const tagOk = activeTag === "ALL" || tool.tag === activeTag;
      if (!tagOk) return false;
      if (!query) return true;
      const hay = `${tool.name} ${tool.tag} ${tool.desc} ${tool.cmd}`.toLowerCase();
      return hay.includes(query);
    }

    function renderToolCard(tool) {
      const card = document.createElement("div");
      card.className = "tool-card" + (tool.id === selectedToolId ? " active" : "");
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

    function renderAllTools() {
      const query = document.getElementById("toolSearch").value.trim().toLowerCase();
      const leftFiltered = LEFT_TOOLS.filter((t) => matchesFilter(t, query));
      const rightFiltered = RIGHT_TOOLS.filter((t) => matchesFilter(t, query));

      const leftContainer = document.getElementById("leftToolsList");
      const rightContainer = document.getElementById("rightToolsList");
      leftContainer.innerHTML = "";
      rightContainer.innerHTML = "";

      leftFiltered.forEach((t) => leftContainer.appendChild(renderToolCard(t)));
      rightFiltered.forEach((t) => rightContainer.appendChild(renderToolCard(t)));

      document.getElementById("leftCount").textContent = String(leftFiltered.length);
      document.getElementById("rightCount").textContent = String(rightFiltered.length);

      if (!leftFiltered.length) {
        leftContainer.innerHTML = `<div class="tool-card"><p class="tool-desc">No matching tools on left pane.</p></div>`;
      }
      if (!rightFiltered.length) {
        rightContainer.innerHTML = `<div class="tool-card"><p class="tool-desc">No matching tools on right pane.</p></div>`;
      }
    }

    function selectTool(tool) {
      selectedToolId = tool.id;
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
          telemetryCache = data;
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

    async function checkHostBinaries() {
      const logEl = document.getElementById("outputLog");
      logEl.textContent = "Checking host security & recovery binaries...";
      try {
        const res = await fetch("/api/tools", { cache: "no-store" });
        const data = await res.json();
        const entries = Object.entries(data.binaries || {})
          .map(([bin, ok]) => `${ok ? "[INSTALLED]" : "[MISSING]  "} ${bin}`)
          .join("\n");
        logEl.textContent = `Workbench v${data.version} — Host Binary Check:\n\n${entries}`;
        document.getElementById("statusToast").textContent = "Host binary check complete";
      } catch (err) {
        logEl.textContent = `Binary check failed: ${err}`;
      }
    }

    function showHostTelemetry() {
      const d = telemetryCache || {};
      const lines = [
        `Workbench Version : v2.2.3.0`,
        `Location        : ${d.location || document.getElementById("locationDisplay").textContent}`,
        `IP Address      : ${d.ip || document.getElementById("ipInput").value}`,
        `Hostname        : ${d.hostname || "local"}`,
        `OS / Kernel     : ${d.os || navigator.platform}`,
        `UTC Timestamp   : ${d.timestamp_utc || new Date().toISOString()}`
      ];
      document.getElementById("outputLog").textContent = lines.join("\n");
      document.getElementById("statusToast").textContent = "Displayed host telemetry";
    }

    renderAllTools();
    selectTool(LEFT_TOOLS[0]);

    document.getElementById("toolSearch").addEventListener("input", renderAllTools);
    document.querySelectorAll(".filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        activeTag = pill.dataset.tag;
        document.querySelectorAll(".filter-pill").forEach((p) => p.classList.toggle("active", p === pill));
        renderAllTools();
      });
    });

    const colorPicker = document.getElementById("colorPicker");
    colorPicker.addEventListener("input", (e) => applyTextColor(e.target.value));
    document.querySelectorAll(".swatch").forEach((btn) => {
      btn.addEventListener("click", () => applyTextColor(btn.dataset.color));
    });
    document.getElementById("resetColorBtn").addEventListener("click", () => {
      applyTextColor(DEFAULT_COLOR);
      document.getElementById("statusToast").textContent = `Reset text color to ${DEFAULT_COLOR}`;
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

    document.getElementById("togglePulseBtn").addEventListener("click", (e) => {
      const wrap = document.getElementById("kaliEmblemWrap");
      const nowPulsing = wrap.classList.toggle("pulsing");
      e.currentTarget.textContent = `Pulse: ${nowPulsing ? "ON" : "OFF"}`;
      document.getElementById("statusToast").textContent = `Emblem pulse ${nowPulsing ? "enabled" : "paused"}`;
    });

    document.getElementById("telemetryBtn").addEventListener("click", showHostTelemetry);
    document.getElementById("checkBinariesBtn").addEventListener("click", checkHostBinaries);

    document.getElementById("compactToggleBtn").addEventListener("click", (e) => {
      const isCompact = document.body.classList.toggle("compact-mode");
      e.currentTarget.textContent = isCompact ? "Normal Layout" : "Compact Layout";
      document.getElementById("statusToast").textContent = `Switched to ${isCompact ? "compact" : "normal"} spacing`;
    });

    document.getElementById("clearLogBtn").addEventListener("click", () => {
      document.getElementById("outputLog").textContent = "";
      document.getElementById("statusToast").textContent = "Cleared output log";
    });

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
                    "version": VERSION,
                    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    "ip": self._client_ip(),
                    "location": DEFAULT_LOCATION,
                    "hostname": socket.gethostname(),
                    "os": f"{platform.system()} {platform.release()}",
                },
            )
            return

        if parsed.path == "/api/tools":
            self._send_json(
                200,
                {
                    "version": VERSION,
                    "binaries": get_installed_binaries(),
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
        print(
            f"Kali Recovery & Antivirus Workbench v{VERSION} running at "
            f"http://{HOST}:{PORT} (Location: {DEFAULT_LOCATION})"
        )
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down Kali Recovery Workbench...")
            httpd.server_close()


if __name__ == "__main__":
    main()
