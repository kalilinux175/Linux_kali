#!/usr/bin/env python3
"""
USB SCANNER v1.0.0.1 - KALI LINUX USB & SECURITY MULTI-TOOLKIT
Author: The Shadow Group (kalilinux175)
Platform: Kali Linux
"""

import os
import sys
import time
import shutil
import hashlib
import subprocess
from datetime import datetime

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.columns import Columns
    from rich.align import Align
    from rich.text import Text
    from rich.prompt import Prompt, Confirm
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    from rich import box
except ImportError:
    print("[!] Missing 'rich'. Install it with: sudo apt install python3-rich")
    sys.exit(1)

console = Console()

APP_NAME = "USB SCANNER"
APP_VERSION = "1.0.0.1"

BLUE = "\033[0;34m"
CYAN = "\033[0;36m"
NC = "\033[0m"

KALI_DRAGON = [
    f"{BLUE}..............                                     {NC}",
    f"{BLUE}            ..,;:ccc,.                             {NC}",
    f"{BLUE}          ......''';lxO.                           {NC}",
    f"{BLUE}.....''''..........,:ld;                           {NC}",
    f"{BLUE}           .';;;:::;,,.x,                          {NC}",
    f"{BLUE}      ..'''.            0Xxoc:,.  ...              {NC}",
    f"{BLUE}  ....                ,ONkc;,;cokOdc',.            {NC}",
    f"{BLUE} .                   OMo           ':ddo.          {NC}",
    f"{BLUE}                    dMc               :OO;         {NC}",
    f"{BLUE}                    0M.                 .:o.       {NC}",
    f"{BLUE}                    ;Wd                            {NC}",
    f"{BLUE}                     ;XO,                          {NC}",
    f"{BLUE}                       ,d0Odlc;,..                 {NC}",
    f"{BLUE}                           ..',;:cdOOd::,.         {NC}",
    f"{BLUE}                                    .:d;.':;.      {NC}",
    f"{BLUE}                                       'd,  .'     {NC}",
    f"{BLUE}                                         ;l   ..   {NC}",
    f"{BLUE}                                          .o       {NC}",
    f"{BLUE}                                            c      {NC}",
    f"{BLUE}                                            .'     {NC}",
    f"{BLUE}                                             .     {NC}",
]

COMMUNITY_LINKS = {
    "Facebook Group": "https://www.facebook.com/groups/1838033610428997 (The Shadow Group)",
    "Facebook Profile": "https://www.facebook.com/groups/1838033610428997/user/61597279555344",
    "YouTube Channel": "https://www.youtube.com/@Theshadow175",
    "TikTok": "https://www.tiktok.com/@theshadow.exe175",
    "GitHub": "https://github.com/kalilinux175",
}

TOOLS_LEFT = [
    ("01", "Quick USB Format (FAT32)", "Clean & reformat USB to FAT32"),
    ("02", "USB Format (exFAT)", "Large-file USB reformat"),
    ("03", "USB Format (NTFS)", "Windows/cross-OS USB format"),
    ("04", "Full Zero-Wipe", "Overwrite USB sectors with zeros"),
    ("05", "Secure Wipe (shred)", "Multi-pass sanitized wipe"),
    ("06", "Partition Table Reset", "Create fresh GPT or MBR label"),
    ("07", "Antivirus Scan (ClamAV)", "Scan USB/path for malware"),
    ("08", "Autorun & Shortcut Hunt", "Detect autorun.inf & suspicious .lnk"),
    ("09", "Hidden File Uncover", "Find hidden & dot-prefixed files"),
    ("10", "Large File Analyzer", "List largest files on target path"),
]

TOOLS_RIGHT = [
    ("11", "File Hash Generator", "SHA-256 / MD5 integrity checksums"),
    ("12", "Hash Comparator", "Verify file against known hash"),
    ("13", "Live USB Detector", "List connected block & USB devices"),
    ("14", "Mount / Unmount Helper", "Safely mount or unmount USB"),
    ("15", "Read/Write Speed Test", "Benchmark sequential R/W speed"),
    ("16", "SMART Health Check", "Inspect drive health attributes"),
    ("17", "Bad Block Scan", "Non-destructive block check"),
    ("18", "Partition & FS Inspector", "View partition layout & UUIDs"),
    ("19", "Forensic Disk Image", "Create raw .dd image + hash"),
    ("20", "Socials & License Info", "Links, credits & license terms"),
]

ALL_TOOLS = {code: (name, desc) for code, name, desc in (TOOLS_LEFT + TOOLS_RIGHT)}


def play_boot_animation() -> None:
    console.clear()
    with Progress(
        SpinnerColumn(spinner_name="dots12", style="bold cyan"),
        TextColumn("[bold white]{task.description}[/bold white]"),
        BarColumn(bar_width=32, complete_style="bold red", finished_style="bold green"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("Initializing USB SCANNER v1.0.0.1...", total=100)
        steps = [
            ("Loading Kali Linux block subsystem hooks...", 25),
            ("Checking disk, forensic & AV utilities...", 55),
            ("Building 20-tool center-logo console...", 80),
            ("Ready for authorization verification...", 100),
        ]
        for label, target in steps:
            progress.update(task, description=label)
            while progress.tasks[0].completed < target:
                progress.advance(task, 5)
                time.sleep(0.03)


def show_authorization_license() -> bool:
    console.clear()
    license_text = (
        "[bold yellow]CYBERSECURITY AUTHORIZATION & LEGAL LICENSE AGREEMENT[/bold yellow]\n\n"
        "1. [bold white]Authorized Use Only:[/bold white] This tool is provided strictly for authorized "
        "system administration, USB maintenance, malware inspection, digital forensics, and "
        "defensive security testing on devices and media you own or have explicit written "
        "authorization to examine or modify.\n"
        "2. [bold white]Prohibited Actions:[/bold white] You must not use this software to damage data, "
        "bypass access controls without permission, inspect unauthorized third-party drives, "
        "or violate local, national, or international laws.\n"
        "3. [bold white]Destructive Operation Warning:[/bold white] Formatting, zero-wiping, shredding, "
        "and resetting partition tables permanently erase data on the selected target.\n"
        "4. [bold white]No Warranty / Liability:[/bold white] Provided 'AS IS' under educational/defensive "
        "authorization terms without warranty of any kind. The author and The Shadow Group are "
        "not liable for data loss or misuse.\n\n"
        "[bold cyan]Community & Channels:[/bold cyan]\n"
        f"  • Facebook Group : {COMMUNITY_LINKS['Facebook Group']}\n"
        f"  • Facebook User  : {COMMUNITY_LINKS['Facebook Profile']}\n"
        f"  • YouTube        : {COMMUNITY_LINKS['YouTube Channel']}\n"
        f"  • TikTok         : {COMMUNITY_LINKS['TikTok']}\n"
        f"  • GitHub         : {COMMUNITY_LINKS['GitHub']}"
    )
    console.print(
        Panel(
            license_text,
            title=f"[bold red]{APP_NAME} v{APP_VERSION} — AUTHORIZATION LICENSE[/bold red]",
            border_style="bold cyan",
            box=box.DOUBLE,
            padding=(1, 2),
        )
    )
    accepted = Confirm.ask(
        "\n[bold green]Do you accept this Cybersecurity Authorization License and confirm authorized use?[/bold green]",
        default=False,
    )
    if not accepted:
        console.print("\n[bold red][!] Authorization declined. Exiting USB SCANNER.[/bold red]")
        return False

    with console.status("[bold green]Authorization accepted. Loading main interface...[/bold green]", spinner="line"):
        time.sleep(0.6)
    return True


def run_cmd(cmd: list[str], timeout: int = 300) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except FileNotFoundError:
        return 127, "", f"Command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", "Command timed out."
    except Exception as exc:
        return 1, "", str(exc)


def list_block_devices() -> list[dict]:
    rc, out, _ = run_cmd(["lsblk", "-J", "-o", "NAME,PATH,TRAN,SIZE,FSTYPE,MOUNTPOINT,MODEL,RM"])
    devices = []
    if rc == 0 and out:
        import json
        try:
            data = json.loads(out)
            for blk in data.get("blockdevices", []):
                devices.append({
                    "name": blk.get("name", ""),
                    "path": blk.get("path", ""),
                    "tran": blk.get("tran") or ("usb" if blk.get("rm") else "internal"),
                    "size": blk.get("size", "?"),
                    "fstype": blk.get("fstype") or "-",
                    "mountpoint": blk.get("mountpoint") or "-",
                    "model": (blk.get("model") or "Unknown").strip(),
                    "rm": bool(blk.get("rm")),
                })
        except Exception:
            pass
    return devices


def print_devices_table(devices: list[dict]) -> None:
    tbl = Table(title="Detected Block & USB Devices", box=box.SIMPLE_HEAVY, border_style="cyan")
    tbl.add_column("Device", style="bold yellow")
    tbl.add_column("Transport", style="magenta")
    tbl.add_column("Removable", justify="center")
    tbl.add_column("Size", style="green")
    tbl.add_column("FS", style="white")
    tbl.add_column("Mountpoint", style="dim")
    tbl.add_column("Model", style="bold white")
    for d in devices:
        tbl.add_row(
            d["path"],
            str(d["tran"]),
            "YES" if d["rm"] else "NO",
            d["size"],
            d["fstype"],
            d["mountpoint"],
            d["model"],
        )
    console.print(tbl)


def is_protected_system_disk(dev_path: str) -> bool:
    protected_prefixes = ("/dev/nvme0n1",)
    if dev_path in protected_prefixes:
        return True
    rc, out, _ = run_cmd(["findmnt", "-n", "-o", "SOURCE", "/"])
    if rc == 0 and out:
        base = out.rstrip("0123456789p")
        if dev_path == base or dev_path == out:
            return True
    return False


def select_usb_target(require_removable_warning: bool = True) -> str | None:
    devices = list_block_devices()
    if not devices:
        console.print("[red][!] Could not list block devices.[/red]")
        return None
    print_devices_table(devices)

    usb_candidates = [d for d in devices if d["tran"] == "usb" or d["rm"]]
    if usb_candidates:
        hint = ", ".join(d["path"] for d in usb_candidates)
        console.print(f"[green][i] Detected removable/USB candidates: {hint}[/green]")
    else:
        console.print("[yellow][!] No removable/USB disk auto-flagged. Verify device path carefully.[/yellow]")

    dev = Prompt.ask("Enter target device path (e.g., /dev/sdb) or 'q' to cancel").strip()
    if dev.lower() == "q":
        return None
    if not dev.startswith("/dev/") or not os.path.exists(dev):
        console.print(f"[red][!] Invalid or non-existent device: {dev}[/red]")
        return None

    if is_protected_system_disk(dev):
        console.print(f"[bold red][!] SAFETY LOCK: {dev} appears to be a system/root disk![/bold red]")
        override = Confirm.ask("Override safety lock? (ONLY do this if 100% certain)", default=False)
        if not override:
            return None

    if require_removable_warning:
        matched = next((d for d in devices if d["path"] == dev), None)
        if matched and not matched["rm"] and matched["tran"] != "usb":
            console.print(f"[bold yellow][!] Warning: {dev} is not marked as removable/USB.[/bold yellow]")
            if not Confirm.ask("Continue anyway?", default=False):
                return None

    return dev


def unmount_partitions(dev_path: str) -> bool:
    rc, out, _ = run_cmd(["lsblk", "-ln", "-o", "PATH,MOUNTPOINT", dev_path])
    if rc != 0:
        return False
    for line in out.splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[1].strip():
            mnt = parts[1].strip()
            console.print(f"[yellow][*] Unmounting {parts[0]} ({mnt})...[/yellow]")
            urc, _, _ = run_cmd(["umount", parts[0]])
            if urc != 0:
                run_cmd(["umount", "-l", parts[0]])
    return True


def require_root() -> bool:
    if os.geteuid() != 0:
        console.print("[bold red][!] Root privileges required. Run with: sudo python3 usb_scanner.py[/bold red]")
        return False
    return True


def format_usb(fs_type: str) -> None:
    if not require_root():
        return
    dev = select_usb_target()
    if not dev:
        return
    label = Prompt.ask("Enter volume label (max 11 chars for FAT32)", default="SHADOW_USB")[:11]
    console.print(
        Panel(
            f"[bold red]WARNING: ALL DATA ON {dev} WILL BE DESTROYED![/bold red]\n"
            f"Filesystem: [bold cyan]{fs_type.upper()}[/bold cyan] | Label: [bold white]{label}[/bold white]",
            border_style="red",
        )
    )
    if not Confirm.ask(f"Type YES to format {dev} as {fs_type.upper()}?", default=False):
        console.print("[yellow][*] Cancelled.[/yellow]")
        return

    with console.status(f"[bold cyan]Preparing and formatting {dev} ({fs_type})...[/bold cyan]", spinner="dots"):
        unmount_partitions(dev)
        run_cmd(["wipefs", "-a", dev])
        run_cmd(["parted", "-s", dev, "mklabel", "msdos"])
        run_cmd(["parted", "-s", dev, "mkpart", "primary", "1MiB", "100%"])
        time.sleep(1)

    part = f"{dev}1" if not dev[-1].isdigit() else f"{dev}p1"
    if not os.path.exists(part):
        part = dev

    mkfs_map = {
        "fat32": ["mkfs.vfat", "-F", "32", "-n", label, part],
        "exfat": ["mkfs.exfat", "-n", label, part],
        "ntfs": ["mkfs.ntfs", "-f", "-L", label, part],
    }
    cmd = mkfs_map[fs_type]
    with console.status(f"[bold green]Running {' '.join(cmd)}...[/bold green]", spinner="bouncingBar"):
        rc, out, err = run_cmd(cmd, timeout=600)

    if rc == 0:
        console.print(f"[bold green][+] Successfully formatted {part} as {fs_type.upper()}![/bold green]")
    else:
        console.print(f"[bold red][!] Format failed:[/bold red] {err or out}")


def zero_wipe_usb() -> None:
    if not require_root():
        return
    dev = select_usb_target()
    if not dev:
        return
    console.print(f"[bold red][!] DESTRUCTIVE ZERO-WIPE on {dev}. Every byte will be overwritten with 0x00.[/bold red]")
    if not Confirm.ask(f"Confirm full zero-wipe of {dev}?", default=False):
        return
    unmount_partitions(dev)
    cmd = ["dd", "if=/dev/zero", f"of={dev}", "bs=4M", "conv=fsync", "status=progress"]
    console.print(f"[cyan][*] Executing: {' '.join(cmd)}[/cyan]")
    proc = subprocess.run(cmd)
    if proc.returncode == 0:
        console.print(f"[bold green][+] Zero-wipe complete on {dev}.[/bold green]")
    else:
        console.print("[bold yellow][!] Zero-wipe exited with non-zero status (often normal at end of disk).[/bold yellow]")


def shred_wipe_usb() -> None:
    if not require_root():
        return
    dev = select_usb_target()
    if not dev:
        return
    passes = Prompt.ask("Number of overwrite passes", default="3")
    if not Confirm.ask(f"[bold red]Shred {dev} ({passes} passes)? Data cannot be recovered.[/bold red]", default=False):
        return
    unmount_partitions(dev)
    cmd = ["shred", "-v", "-n", passes, "-z", dev]
    console.print(f"[cyan][*] Running {' '.join(cmd)}...[/cyan]")
    proc = subprocess.run(cmd)
    console.print("[bold green][+] Shred operation finished.[/bold green]" if proc.returncode == 0 else "[red][!] Shred failed.[/red]")


def reset_partition_table() -> None:
    if not require_root():
        return
    dev = select_usb_target()
    if not dev:
        return
    table_type = Prompt.ask("Partition table type", choices=["gpt", "msdos"], default="gpt")
    if not Confirm.ask(f"Reset partition table on {dev} to {table_type.upper()}?", default=False):
        return
    unmount_partitions(dev)
    with console.status("[bold cyan]Writing new partition table...[/bold cyan]", spinner="dots"):
        run_cmd(["wipefs", "-a", dev])
        rc, out, err = run_cmd(["parted", "-s", dev, "mklabel", table_type])
    if rc == 0:
        console.print(f"[bold green][+] Created fresh {table_type.upper()} partition table on {dev}.[/bold green]")
    else:
        console.print(f"[bold red][!] Failed:[/bold red] {err or out}")


def scan_antivirus() -> None:
    target = Prompt.ask("Enter directory or mounted USB path to scan for viruses", default="/media")
    if not os.path.exists(target):
        console.print(f"[red][!] Path not found: {target}[/red]")
        return
    if shutil.which("clamscan") is None:
        console.print("[yellow][!] 'clamscan' not installed. Install with: sudo apt install clamav[/yellow]")
        return
    recursive = Confirm.ask("Scan subdirectories recursively?", default=True)
    cmd = ["clamscan", "--infected", "--bell"]
    if recursive:
        cmd.append("-r")
    cmd.append(target)
    console.print(f"[cyan][*] Scanning {target} with ClamAV...[/cyan]")
    proc = subprocess.run(cmd)
    console.print(f"[bold green][+] Scan finished (exit code {proc.returncode}: 0=clean, 1=infected found).[/bold green]")


def scan_autorun_shortcuts() -> None:
    target = Prompt.ask("Enter mounted USB / folder path to audit", default="/media")
    if not os.path.exists(target):
        console.print(f"[red][!] Path not found: {target}[/red]")
        return
    suspicious_exts = (".lnk", ".scr", ".pif", ".vbs", ".vbe", ".js", ".jse", ".bat", ".cmd", ".ps1")
    findings = []
    with console.status("[bold cyan]Hunting autorun.inf and suspicious scripts/shortcuts...[/bold cyan]", spinner="line"):
        for root, _, files in os.walk(target):
            for fname in files:
                low = fname.lower()
                fpath = os.path.join(root, fname)
                if low == "autorun.inf" or any(low.endswith(ext) for ext in suspicious_exts):
                    findings.append(fpath)
    if findings:
        tbl = Table(title="Suspicious Files Detected", box=box.SIMPLE, border_style="red")
        tbl.add_column("File Path", style="bold yellow")
        for f in findings[:100]:
            tbl.add_row(f)
        console.print(tbl)
        console.print(f"[bold red][!] Total suspicious items found: {len(findings)}[/bold red]")
    else:
        console.print("[bold green][+] No autorun.inf or suspicious shortcut/script extensions found.[/bold green]")


def uncover_hidden_files() -> None:
    target = Prompt.ask("Enter directory or mounted USB path to inspect for hidden files", default="/media")
    if not os.path.exists(target):
        console.print(f"[red][!] Path not found: {target}[/red]")
        return
    hidden_items = []
    for root, dirs, files in os.walk(target):
        for name in dirs + files:
            if name.startswith("."):
                hidden_items.append(os.path.join(root, name))
    console.print(f"[bold cyan][i] Found {len(hidden_items)} dot-prefixed hidden entries.[/bold cyan]")
    for item in hidden_items[:50]:
        console.print(f"  [dim]•[/dim] {item}")


def analyze_large_files() -> None:
    target = Prompt.ask("Enter directory or mounted USB path", default="/media")
    if not os.path.exists(target):
        console.print(f"[red][!] Path not found: {target}[/red]")
        return
    entries = []
    for root, _, files in os.walk(target):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                sz = os.path.getsize(fpath)
                entries.append((sz, fpath))
            except OSError:
                pass
    entries.sort(reverse=True, key=lambda x: x[0])
    tbl = Table(title="Top 15 Largest Files", box=box.SIMPLE, border_style="cyan")
    tbl.add_column("Size (MB)", justify="right", style="green")
    tbl.add_column("Path", style="white")
    for sz, fpath in entries[:15]:
        tbl.add_row(f"{sz / (1024 * 1024):.2f}", fpath)
    console.print(tbl)


def hash_file_tool() -> None:
    fpath = Prompt.ask("Enter full file path to hash").strip()
    if not os.path.isfile(fpath):
        console.print("[red][!] File does not exist.[/red]")
        return
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    with console.status("[bold cyan]Computing MD5 and SHA-256 hashes...[/bold cyan]", spinner="dots"):
        with open(fpath, "rb") as f:
            while chunk := f.read(1024 * 1024):
                md5.update(chunk)
                sha256.update(chunk)
    console.print(f"[bold white]File   :[/bold white] {fpath}")
    console.print(f"[bold green]MD5    :[/bold green] {md5.hexdigest()}")
    console.print(f"[bold cyan]SHA256 :[/bold cyan] {sha256.hexdigest()}")


def compare_hash_tool() -> None:
    fpath = Prompt.ask("Enter file path").strip()
    expected = Prompt.ask("Enter expected SHA-256 or MD5 hash").strip().lower()
    if not os.path.isfile(fpath):
        console.print("[red][!] File does not exist.[/red]")
        return
    algo = hashlib.sha256() if len(expected) == 64 else hashlib.md5()
    with open(fpath, "rb") as f:
        while chunk := f.read(1024 * 1024):
            algo.update(chunk)
    actual = algo.hexdigest().lower()
    if actual == expected:
        console.print("[bold green][+] MATCH: File hash matches expected value![/bold green]")
    else:
        console.print(f"[bold red][!] MISMATCH![/bold red]\nActual  : {actual}\nExpected: {expected}")


def mount_unmount_helper() -> None:
    if not require_root():
        return
    action = Prompt.ask("Choose action", choices=["mount", "unmount"], default="mount")
    if action == "mount":
        part = Prompt.ask("Enter partition path (e.g., /dev/sdb1)").strip()
        mnt = Prompt.ask("Enter mount point", default="/mnt/usb_shadow").strip()
        os.makedirs(mnt, exist_ok=True)
        rc, out, err = run_cmd(["mount", part, mnt])
        console.print(f"[bold green][+] Mounted {part} at {mnt}[/bold green]" if rc == 0 else f"[red][!] {err or out}[/red]")
    else:
        target = Prompt.ask("Enter partition or mount point to unmount").strip()
        rc, out, err = run_cmd(["umount", target])
        console.print(f"[bold green][+] Unmounted {target}[/bold green]" if rc == 0 else f"[red][!] {err or out}[/red]")


def speed_test_tool() -> None:
    if not require_root():
        return
    mnt = Prompt.ask("Enter mounted USB directory for speed test", default="/mnt/usb_shadow").strip()
    if not os.path.isdir(mnt):
        console.print("[red][!] Directory does not exist.[/red]")
        return
    test_file = os.path.join(mnt, ".shadow_speedtest.bin")
    size_mb = int(Prompt.ask("Test file size in MB", default="128"))
    with console.status(f"[bold cyan]Writing {size_mb} MB test file...[/bold cyan]", spinner="dots"):
        t0 = time.perf_counter()
        rc_w, _, err_w = run_cmd(["dd", "if=/dev/zero", f"of={test_file}", "bs=1M", f"count={size_mb}", "conv=fsync"])
        t1 = time.perf_counter()
    if rc_w != 0:
        console.print(f"[red][!] Write test failed: {err_w}[/red]")
        return
    w_speed = size_mb / max(t1 - t0, 0.001)

    with console.status("[bold green]Reading test file back...[/bold green]", spinner="dots"):
        run_cmd(["sh", "-c", "sync && echo 3 > /proc/sys/vm/drop_caches"])
        r0 = time.perf_counter()
        rc_r, _, err_r = run_cmd(["dd", f"if={test_file}", "of=/dev/null", "bs=1M"])
        r1 = time.perf_counter()
    try:
        os.remove(test_file)
    except OSError:
        pass
    r_speed = size_mb / max(r1 - r0, 0.001) if rc_r == 0 else 0.0
    console.print(f"[bold green]Write Speed:[/bold green] {w_speed:.2f} MB/s | [bold cyan]Read Speed:[/bold cyan] {r_speed:.2f} MB/s")


def smart_health_check() -> None:
    if not require_root():
        return
    dev = select_usb_target(require_removable_warning=False)
    if not dev:
        return
    rc, out, err = run_cmd(["smartctl", "-H", "-i", dev])
    if rc == 127:
        console.print("[yellow][!] 'smartctl' not installed. Install with: sudo apt install smartmontools[/yellow]")
        return
    console.print(Panel(out or err or "No SMART data available.", title=f"SMART Info — {dev}", border_style="cyan"))


def bad_blocks_scan() -> None:
    if not require_root():
        return
    dev = select_usb_target()
    if not dev:
        return
    if not Confirm.ask(f"Run non-destructive read-only badblocks scan on {dev}?", default=True):
        return
    unmount_partitions(dev)
    console.print(f"[cyan][*] Running badblocks -sv {dev}...[/cyan]")
    proc = subprocess.run(["badblocks", "-sv", dev])
    console.print("[bold green][+] Badblocks scan completed.[/bold green]" if proc.returncode == 0 else "[yellow][!] Badblocks exited with warnings/errors.[/yellow]")


def inspect_partitions() -> None:
    rc, out, err = run_cmd(["blkid"])
    rc2, out2, _ = run_cmd(["lsblk", "-o", "NAME,FSTYPE,FSVER,LABEL,UUID,MOUNTPOINT,SIZE"])
    console.print(Panel(out2 or out or err, title="Partition & Filesystem Inspector", border_style="cyan"))


def forensic_disk_image() -> None:
    if not require_root():
        return
    dev = select_usb_target()
    if not dev:
        return
    out_dir = Prompt.ask("Output folder for forensic image", default="/tmp/forensics")
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    img_path = os.path.join(out_dir, f"usb_image_{ts}.dd")
    unmount_partitions(dev)
    console.print(f"[cyan][*] Creating forensic image {img_path} from {dev}...[/cyan]")
    proc = subprocess.run(["dd", f"if={dev}", f"of={img_path}", "bs=4M", "conv=noerror,sync", "status=progress"])
    if proc.returncode == 0 and os.path.exists(img_path):
        h = hashlib.sha256()
        with open(img_path, "rb") as f:
            while chunk := f.read(1024 * 1024):
                h.update(chunk)
        digest = h.hexdigest()
        with open(f"{img_path}.sha256", "w") as hf:
            hf.write(f"{digest}  {os.path.basename(img_path)}\n")
        console.print(f"[bold green][+] Image saved:[/bold green] {img_path}\n[bold cyan]SHA-256:[/bold cyan] {digest}")
    else:
        console.print("[bold red][!] Forensic image failed.[/bold red]")


def show_socials_and_license() -> None:
    lines = [
        f"[bold cyan]{APP_NAME}[/bold cyan] — Version [bold yellow]{APP_VERSION}[/bold yellow]",
        "",
        "[bold white]Official Links & Community:[/bold white]",
        f"  • Facebook Group : {COMMUNITY_LINKS['Facebook Group']}",
        f"  • Facebook User  : {COMMUNITY_LINKS['Facebook Profile']}",
        f"  • YouTube Channel: {COMMUNITY_LINKS['YouTube Channel']}",
        f"  • TikTok         : {COMMUNITY_LINKS['TikTok']}",
        f"  • GitHub         : {COMMUNITY_LINKS['GitHub']}",
        "",
        "[bold yellow]Authorization License Reminder:[/bold yellow]",
        "  Use exclusively on authorized systems and media in compliance with applicable laws.",
    ]
    console.print(Panel("\n".join(lines), title="About, Links & License", border_style="bold green", box=box.ROUNDED))


def build_tool_table(title: str, items: list[tuple[str, str, str]], border: str) -> Table:
    tbl = Table(title=title, box=box.SIMPLE_HEAVY, border_style=border, expand=True)
    tbl.add_column("#", style="bold yellow", width=4)
    tbl.add_column("Tool", style="bold white")
    tbl.add_column("Function", style="dim")
    for code, name, desc in items:
        tbl.add_row(code, name, desc)
    return tbl


def render_dashboard() -> None:
    console.clear()
    header = Panel(
        Align.center(
            f"[bold red]{APP_NAME}[/bold red] [bold white]v{APP_VERSION}[/bold white]  |  "
            f"[bold cyan]Kali Linux Edition[/bold cyan]  |  "
            f"[bold green]The Shadow Group[/bold green]"
        ),
        border_style="bold red",
        box=box.DOUBLE,
    )
    console.print(header)

    dragon_renderable = Text.from_ansi("\n".join(KALI_DRAGON))
    footer_label = Text.from_ansi(
        f"\n{CYAN}        KALI LINUX // SHADOW CORE{NC}\n"
        f"\033[0;31m     USB SCANNER v1.0.0.1 (20 TOOLS){NC}"
    )
    center_content = Text.assemble(dragon_renderable, footer_label)

    left_panel = build_tool_table("USB WIPE & SCAN (01–10)", TOOLS_LEFT, "cyan")
    center_panel = Panel(
        Align.center(center_content, vertical="middle"),
        title="[bold cyan]CENTER CORE[/bold cyan]",
        border_style="bold cyan",
        box=box.ROUNDED,
        padding=(1, 1),
    )
    right_panel = build_tool_table("FORENSICS & DISK (11–20)", TOOLS_RIGHT, "red")

    console.print(Columns([left_panel, center_panel, right_panel], equal=False, expand=True))
    console.print(
        "[dim]Enter tool number [01-20] (or 1-20), 'l' to list USB devices, 'a' for socials/license, or 'q' to quit.[/dim]"
    )


def dispatch_tool(choice: str) -> bool:
    normalized = choice.strip().lower()
    if normalized in ("q", "quit", "exit"):
        return False
    if normalized in ("l", "list", "usb"):
        print_devices_table(list_block_devices())
        Prompt.ask("\nPress Enter to return to menu", default="")
        return True
    if normalized in ("a", "about", "links", "license"):
        show_socials_and_license()
        Prompt.ask("\nPress Enter to return to menu", default="")
        return True

    if normalized.isdigit():
        normalized = normalized.zfill(2)

    if normalized not in ALL_TOOLS:
        console.print(f"[bold red][!] Invalid selection '{choice}'. Choose 01–20, l, a, or q.[/bold red]")
        time.sleep(1.0)
        return True

    console.clear()
    name, desc = ALL_TOOLS[normalized]
    console.print(Panel(f"[bold cyan]Tool {normalized}: {name}[/bold cyan] — [white]{desc}[/white]", border_style="cyan"))

    actions = {
        "01": lambda: format_usb("fat32"),
        "02": lambda: format_usb("exfat"),
        "03": lambda: format_usb("ntfs"),
        "04": zero_wipe_usb,
        "05": shred_wipe_usb,
        "06": reset_partition_table,
        "07": scan_antivirus,
        "08": scan_autorun_shortcuts,
        "09": uncover_hidden_files,
        "10": analyze_large_files,
        "11": hash_file_tool,
        "12": compare_hash_tool,
        "13": lambda: print_devices_table(list_block_devices()),
        "14": mount_unmount_helper,
        "15": speed_test_tool,
        "16": smart_health_check,
        "17": bad_blocks_scan,
        "18": inspect_partitions,
        "19": forensic_disk_image,
        "20": show_socials_and_license,
    }
    actions[normalized]()
    Prompt.ask("\n[bold cyan]Press Enter to return to USB SCANNER v1.0.0.1...[/bold cyan]", default="")
    return True


def main() -> None:
    play_boot_animation()
    if not show_authorization_license():
        sys.exit(0)

    while True:
        render_dashboard()
        choice = Prompt.ask("[bold red]Shadow@Kali[/bold red][bold white]:[/bold white][bold cyan]~[/bold cyan]$ ")
        if not dispatch_tool(choice):
            console.print("[bold cyan][*] Exiting USB SCANNER v1.0.0.1. Stay authorized![/bold cyan]")
            break


if __name__ == "__main__":
    main()
