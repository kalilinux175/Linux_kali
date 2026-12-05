#!/usr/bin/env python3
"""
IMAGE SCANNER
Author: Elijah Atienza (CEO of TokemekiAi)
"""

import hashlib
import itertools
import math
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from PIL import ExifTags, Image, ImageStat
from rich import box
from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn
from rich.spinner import Spinner
from rich.table import Table
from rich.text import Text
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

console = Console()

WATCH_FOLDER = Path("imageveiw")
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
IP_REGEX = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b"
)

AUTHOR_INFO = {
    "name": "Elijah Atienza",
    "role": "CEO of TokemekiAi",
    "facebook_group": "https://www.facebook.com/groups/1838033610428997 (The Shadow Group)",
    "facebook_profile": "https://www.facebook.com/groups/1838033610428997/user/61597279555344",
    "youtube": "https://www.youtube.com/@Theshadow175",
    "tiktok": "https://www.tiktok.com/@theshadow.exe175",
    "github": "https://github.com/kalilinux175",
}

AUTHORIZATION_NOTICE = (
    "AUTHORIZED CYBERSECURITY & FORENSICS USE ONLY: Use IMAGE SCANNER strictly on "
    "images, systems, and files that you own or have explicit legal and organizational "
    "authorization to inspect. Unauthorized access, data extraction, or policy violations "
    "are prohibited."
)

KALI_DRAGON_ART = [
    "..............                                     ",
    "            ..,;:ccc,.                             ",
    "          ......''';lxO.                           ",
    ".....''''..........,:ld;                           ",
    "           .';;;:::;,,.x,                          ",
    "      ..'''.            0Xxoc:,.  ...              ",
    "  ....                ,ONkc;,;cokOdc',.            ",
    " .                   OMo           ':ddo.          ",
    "                    dMc               :OO;         ",
    "                    0M.                 .:o.       ",
    "                    ;Wd                            ",
    "                     ;XO,                          ",
    "                       ,d0Odlc;,..                 ",
    "                           ..',;:cdOOd::,.         ",
    "                                    .:d;.':;.      ",
    "                                       'd,  .'     ",
    "                                         ;l   ..   ",
    "                                          .o       ",
    "                                            c      ",
    "                                            .'     ",
    "                                             .     ",
]

LEFT_TOOLS = [
    ("01. Auto Folder Watch", "Monitors ./imageveiw for JPG/JPEG/PNG"),
    ("02. Hash Digest Engine", "Computes MD5, SHA-1 & SHA-256 hashes"),
    ("03. EXIF Device Info", "Reads Make, Model & Software tags"),
    ("04. Capture Timestamps", "Extracts original & digitized times"),
    ("05. GPS Coordinates", "Parses EXIF GPS & OpenStreetMap link"),
]

RIGHT_TOOLS = [
    ("06. IP Indicator Scan", "Checks metadata & chunks for IPv4 strings"),
    ("07. Pixel & RGB Stats", "Computes mean & std-dev across RGB"),
    ("08. Entropy & EOF Check", "Checks file/LSB entropy & trailing bytes"),
    ("09. exiftool Hook", "Runs external exiftool when installed"),
    ("10. binwalk Hook", "Scans embedded signatures via binwalk"),
]


def colorize_dragon(primary_color: str, accent_color: str, pulse_row: int | None = None) -> Text:
    """Renders the Kali dragon with a subtle vertical scanline shimmer."""
    text = Text()
    for idx, line in enumerate(KALI_DRAGON_ART):
        row_color = accent_color if pulse_row is not None and abs(idx - pulse_row) <= 1 else primary_color
        text.append(line + "\n", style=row_color)
    return text


def build_dragon_side_stage(
    border_color: str = "cyan",
    dragon_color: str = "bright_blue",
    accent_color: str = "bright_cyan",
    pulse_row: int | None = None,
    spinner_frame: str = "⠋",
) -> Align:
    """Places tools on the left and right sides with the Kali dragon centered in the middle."""
    stage = Table(
        box=box.DOUBLE_EDGE,
        border_style=border_color,
        show_header=True,
        header_style="bold magenta",
        padding=(0, 2),
    )
    stage.add_column("LEFT TOOLS", style="bold green", width=36)
    stage.add_column("KALI DRAGON CORE", justify="center", width=54)
    stage.add_column("RIGHT TOOLS", style="bold yellow", width=36)

    left_block = "\n".join(
        f"[bold white]{name}[/bold white]\n[dim]{desc}[/dim]" for name, desc in LEFT_TOOLS
    )
    right_block = "\n".join(
        f"[bold white]{name}[/bold white]\n[dim]{desc}[/dim]" for name, desc in RIGHT_TOOLS
    )

    dragon_rendered = colorize_dragon(dragon_color, accent_color, pulse_row=pulse_row)
    title_line = Text.from_markup(
        f"\n[bold cyan]{spinner_frame} IMAGE SCANNER v2.0[/bold cyan] "
        f"[bold white]—[/bold white] [bold bright_magenta]{AUTHOR_INFO['name']}[/bold bright_magenta]\n"
        f"[dim]{AUTHOR_INFO['role']} • Forensic & Stego Engine[/dim]"
    )

    center_group = Group(
        Align.center(dragon_rendered),
        Align.center(title_line),
    )

    stage.add_row(left_block, center_group, right_block)
    return Align.center(stage)


def print_banner_and_auth() -> None:
    borders = ["cyan", "bright_cyan", "bright_blue", "magenta", "bright_magenta", "cyan"]
    dragon_colors = ["blue", "bright_blue", "cyan", "bright_cyan", "bright_blue", "blue"]
    spinner_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    with Live(console=console, refresh_per_second=16, transient=True) as live:
        for step in range(28):
            b_col = borders[step % len(borders)]
            d_col = dragon_colors[step % len(dragon_colors)]
            a_col = "bright_white" if step % 4 == 0 else "bright_cyan"
            pulse_row = step % len(KALI_DRAGON_ART)
            sp_frame = spinner_frames[step % len(spinner_frames)]
            live.update(
                build_dragon_side_stage(
                    border_color=b_col,
                    dragon_color=d_col,
                    accent_color=a_col,
                    pulse_row=pulse_row,
                    spinner_frame=sp_frame,
                )
            )
            time.sleep(0.06)

    console.print(
        build_dragon_side_stage(
            border_color="bright_cyan",
            dragon_color="bright_blue",
            accent_color="cyan",
            pulse_row=None,
            spinner_frame="◆",
        )
    )

    community_panel = Panel(
        Align.center(
            f"[bold yellow]Facebook Group:[/bold yellow] {AUTHOR_INFO['facebook_group']}\n"
            f"[bold yellow]Facebook User:[/bold yellow]  {AUTHOR_INFO['facebook_profile']}\n"
            f"[bold yellow]YouTube:[/bold yellow]        {AUTHOR_INFO['youtube']}\n"
            f"[bold yellow]TikTok:[/bold yellow]         {AUTHOR_INFO['tiktok']}\n"
            f"[bold yellow]GitHub:[/bold yellow]         {AUTHOR_INFO['github']}"
        ),
        title="[bold cyan]COMMUNITY & AUTHOR CHANNELS[/bold cyan]",
        border_style="bright_blue",
        box=box.ROUNDED,
        padding=(0, 2),
        width=96,
    )
    console.print(Align.center(community_panel))

    auth_panel = Panel(
        Align.center(f"[white]{AUTHORIZATION_NOTICE}[/white]"),
        title="[bold red]AUTHORIZATION & COMPLIANCE NOTICE[/bold red]",
        border_style="red",
        box=box.HEAVY,
        padding=(0, 2),
        width=96,
    )
    console.print(Align.center(auth_panel))


def compute_hashes(file_path: Path) -> dict[str, str]:
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()

    with file_path.open("rb") as f:
        while chunk := f.read(65536):
            md5.update(chunk)
            sha1.update(chunk)
            sha256.update(chunk)

    return {
        "MD5": md5.hexdigest(),
        "SHA-1": sha1.hexdigest(),
        "SHA-256": sha256.hexdigest(),
    }


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    length = len(data)
    entropy = 0.0
    for count in freq:
        if count:
            p = count / length
            entropy -= p * math.log2(p)
    return round(entropy, 4)


def gps_to_decimal(coord, ref) -> float | None:
    try:
        degrees = float(coord[0])
        minutes = float(coord[1])
        seconds = float(coord[2])
        decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
        if ref in ("S", "W"):
            decimal = -decimal
        return round(decimal, 6)
    except Exception:
        return None


def parse_exif_and_location(img: Image.Image) -> dict:
    info = {
        "device_make": "Not found",
        "device_model": "Not found",
        "software": "Not found",
        "datetime_original": "Not found",
        "datetime_digitized": "Not found",
        "gps_coords": "Not embedded in EXIF",
        "maps_link": "N/A",
        "raw_exif_count": 0,
        "embedded_ips": [],
    }

    raw_items_text = []

    if img.info:
        for k, v in img.info.items():
            raw_items_text.append(f"{k}: {v}")

    exif_data = img.getexif()
    if exif_data:
        tag_map = {ExifTags.TAGS.get(k, k): v for k, v in exif_data.items()}
        info["raw_exif_count"] = len(tag_map)

        info["device_make"] = str(tag_map.get("Make", "Not found"))
        info["device_model"] = str(tag_map.get("Model", "Not found"))
        info["software"] = str(tag_map.get("Software", "Not found"))
        info["datetime_original"] = str(
            tag_map.get("DateTimeOriginal", tag_map.get("DateTime", "Not found"))
        )
        info["datetime_digitized"] = str(tag_map.get("DateTimeDigitized", "Not found"))

        for k, v in tag_map.items():
            raw_items_text.append(f"{k}: {v}")

        gps_ifd = exif_data.get_ifd(ExifTags.IFD.GPSInfo)
        if gps_ifd:
            gps_map = {ExifTags.GPSTAGS.get(k, k): v for k, v in gps_ifd.items()}
            lat = gps_to_decimal(gps_map.get("GPSLatitude"), gps_map.get("GPSLatitudeRef"))
            lon = gps_to_decimal(gps_map.get("GPSLongitude"), gps_map.get("GPSLongitudeRef"))
            if lat is not None and lon is not None:
                info["gps_coords"] = f"{lat}, {lon}"
                info["maps_link"] = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}"

    combined_text = "\n".join(raw_items_text)
    info["embedded_ips"] = sorted(set(IP_REGEX.findall(combined_text)))
    return info


def extract_rgb_sample(rgb_img: Image.Image, limit: int = 200000):
    """Uses Pillow's get_flattened_data() without deprecation warnings."""
    if hasattr(rgb_img, "get_flattened_data"):
        flat_iter = rgb_img.get_flattened_data()
    else:
        flat_iter = rgb_img.getdata()
    return list(itertools.islice(flat_iter, limit))


def analyze_pixels_and_stego(img: Image.Image, file_path: Path) -> dict:
    rgb = img.convert("RGB")
    stat = ImageStat.Stat(rgb)
    mean_rgb = [round(x, 2) for x in stat.mean]
    std_rgb = [round(x, 2) for x in stat.stddev]

    raw_bytes = file_path.read_bytes()
    file_entropy = shannon_entropy(raw_bytes)

    pixels = extract_rgb_sample(rgb, limit=200000)
    lsb_stream = bytes(((r & 1) << 2) | ((g & 1) << 1) | (b & 1) for r, g, b in pixels)
    lsb_entropy = shannon_entropy(lsb_stream)

    trailing_bytes = 0
    ext = file_path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        eoi_idx = raw_bytes.rfind(b"\xff\xd9")
        if eoi_idx != -1 and eoi_idx + 2 < len(raw_bytes):
            trailing_bytes = len(raw_bytes) - (eoi_idx + 2)
    elif ext == ".png":
        iend_idx = raw_bytes.rfind(b"IEND")
        if iend_idx != -1 and iend_idx + 8 < len(raw_bytes):
            trailing_bytes = len(raw_bytes) - (iend_idx + 8)

    return {
        "mean_rgb": mean_rgb,
        "std_rgb": std_rgb,
        "file_entropy": file_entropy,
        "lsb_entropy": lsb_entropy,
        "trailing_bytes": trailing_bytes,
    }


def run_optional_cli_tools(file_path: Path) -> dict[str, str]:
    results = {}

    if shutil.which("exiftool"):
        try:
            proc = subprocess.run(
                ["exiftool", "-s", "-s", "-s", str(file_path)],
                capture_output=True,
                text=True,
                timeout=8,
            )
            lines = proc.stdout.strip().splitlines()
            results["exiftool"] = f"Available ({len(lines)} tags parsed)"
        except Exception as exc:
            results["exiftool"] = f"Error: {exc}"
    else:
        results["exiftool"] = "Not installed (apt install exiftool)"

    if shutil.which("binwalk"):
        try:
            proc = subprocess.run(
                ["binwalk", str(file_path)],
                capture_output=True,
                text=True,
                timeout=10,
            )
            sig_lines = [
                ln
                for ln in proc.stdout.strip().splitlines()
                if ln and not ln.startswith(("DECIMAL", "HEXADECIMAL", "---"))
            ]
            results["binwalk"] = f"{len(sig_lines)} signature line(s) detected"
        except Exception as exc:
            results["binwalk"] = f"Error: {exc}"
    else:
        results["binwalk"] = "Not installed (apt install binwalk)"

    return results


def animate_scan_stages(file_name: str) -> None:
    """Displays an animated centered stage while scanning a target image."""
    stages = [
        ("Hashing file stream (MD5 / SHA-1 / SHA-256)", "cyan"),
        ("Parsing EXIF tags, timestamps & GPS coordinates", "bright_cyan"),
        ("Inspecting metadata & chunks for IPv4 strings", "bright_blue"),
        ("Calculating RGB stats, entropy & EOF trailing bytes", "magenta"),
        ("Checking external forensic tools (exiftool / binwalk)", "green"),
    ]

    with Live(console=console, refresh_per_second=12, transient=True) as live:
        for idx, (label, color) in enumerate(stages, start=1):
            for tick in range(4):
                bar_filled = (idx - 1) * 5 + (tick + 1)
                bar_total = len(stages) * 5
                meter = "█" * bar_filled + "░" * (bar_total - bar_filled)
                card = Panel(
                    Align.center(
                        Group(
                            Spinner("dots12", text=Text(f" {label}", style=f"bold {color}")),
                            Text(f"\n[{meter}] {int((bar_filled / bar_total) * 100)}%", style=f"bold {color}"),
                        )
                    ),
                    title=f"[bold white]SCANNING TARGET: {file_name}[/bold white]",
                    border_style=color,
                    box=box.DOUBLE,
                    width=76,
                    padding=(1, 2),
                )
                live.update(Align.center(card))
                time.sleep(0.06)


def scan_image(file_path: Path) -> None:
    if not file_path.exists() or not file_path.is_file():
        return

    time.sleep(0.25)
    console.print(Align.center(f"[bold cyan]═══ FORENSIC SCAN: {file_path.name} ═══[/bold cyan]"))
    animate_scan_stages(file_path.name)

    stat_info = file_path.stat()
    hashes = compute_hashes(file_path)
    stego_info = {
        "mean_rgb": [],
        "std_rgb": [],
        "file_entropy": 0.0,
        "lsb_entropy": 0.0,
        "trailing_bytes": 0,
    }
    meta_info = {
        "device_make": "Unknown",
        "device_model": "Unknown",
        "software": "Unknown",
        "datetime_original": "Unknown",
        "datetime_digitized": "Unknown",
        "gps_coords": "Unknown",
        "maps_link": "N/A",
        "raw_exif_count": 0,
        "embedded_ips": [],
    }
    img_format = "Unknown"
    img_mode = "Unknown"
    img_size = "Unknown"

    try:
        with Image.open(file_path) as img:
            img_format = img.format or file_path.suffix.upper().lstrip(".")
            img_mode = img.mode
            img_size = f"{img.width} x {img.height} px"
            meta_info = parse_exif_and_location(img)
            stego_info = analyze_pixels_and_stego(img, file_path)
    except Exception as exc:
        console.print(Align.center(f"[bold red][!] Pillow image parse warning:[/bold red] {exc}"))

    cli_tools = run_optional_cli_tools(file_path)

    table = Table(
        title=f"Forensic Report — {file_path.name}",
        box=box.ROUNDED,
        border_style="bright_blue",
        header_style="bold magenta",
        show_lines=True,
        width=96,
    )
    table.add_column("Category", style="bold cyan", no_wrap=True, width=26)
    table.add_column("Findings", style="white")

    table.add_row("File Path & Size", f"{file_path.resolve()} ({stat_info.st_size:,} bytes)")
    table.add_row("Format & Dimensions", f"{img_format} | Mode: {img_mode} | Resolution: {img_size}")
    table.add_row(
        "Filesystem Timestamps",
        f"Modified: {datetime.fromtimestamp(stat_info.st_mtime)} | Changed: {datetime.fromtimestamp(stat_info.st_ctime)}",
    )
    table.add_row(
        "EXIF Device & Software",
        f"Make: {meta_info['device_make']} | Model: {meta_info['device_model']} | Software: {meta_info['software']}",
    )
    table.add_row(
        "EXIF Capture Time",
        f"Original: {meta_info['datetime_original']} | Digitized: {meta_info['datetime_digitized']}",
    )
    table.add_row(
        "Location (GPS EXIF)",
        f"{meta_info['gps_coords']}"
        + (f"\nMap: {meta_info['maps_link']}" if meta_info["maps_link"] != "N/A" else ""),
    )
    ip_display = (
        ", ".join(meta_info["embedded_ips"])
        if meta_info["embedded_ips"]
        else "None found in metadata/chunks (cameras do not embed IP addresses by default)"
    )
    table.add_row("Embedded IP Indicators", ip_display)
    table.add_row(
        "Hashes",
        f"MD5:    {hashes['MD5']}\nSHA-1:  {hashes['SHA-1']}\nSHA-256:{hashes['SHA-256']}",
    )
    table.add_row(
        "Pixel & Stego Metrics",
        f"Mean RGB: {stego_info['mean_rgb']} | StdDev RGB: {stego_info['std_rgb']}\n"
        f"File Entropy: {stego_info['file_entropy']} / 8.0 | LSB Entropy: {stego_info['lsb_entropy']} / 8.0\n"
        f"Trailing Bytes After EOF/IEND: {stego_info['trailing_bytes']}",
    )
    table.add_row(
        "Kali CLI Integrations",
        "\n".join(f"{tool}: {status}" for tool, status in cli_tools.items()),
    )

    console.print(Align.center(table))
    console.print(
        Align.center(
            f"[dim]By {AUTHOR_INFO['name']} ({AUTHOR_INFO['role']}) — {AUTHOR_INFO['facebook_group']}[/dim]\n"
        )
    )


class ImageViewHandler(FileSystemEventHandler):
    def __init__(self) -> None:
        super().__init__()
        self._recent_scans: dict[str, float] = {}

    def _should_process(self, path_str: str) -> bool:
        p = Path(path_str)
        if p.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return False
        now = time.monotonic()
        last = self._recent_scans.get(str(p.resolve()), 0.0)
        if now - last < 1.5:
            return False
        self._recent_scans[str(p.resolve())] = now
        return True

    def on_created(self, event) -> None:
        if not event.is_directory and self._should_process(event.src_path):
            scan_image(Path(event.src_path))

    def on_moved(self, event) -> None:
        if not event.is_directory and self._should_process(event.dest_path):
            scan_image(Path(event.dest_path))


def main() -> None:
    print_banner_and_auth()

    WATCH_FOLDER.mkdir(parents=True, exist_ok=True)
    status_panel = Panel(
        Align.center(
            f"[bold green][+] Watching folder:[/bold green] [underline]{WATCH_FOLDER.resolve()}[/underline]\n"
            "[dim]Supported formats: JPG, JPEG, PNG • Drop or move files into ./imageveiw • Press Ctrl+C to stop[/dim]"
        ),
        title="[bold cyan]WATCHDOG DAEMON ACTIVE[/bold cyan]",
        border_style="green",
        box=box.ROUNDED,
        width=96,
    )
    console.print(Align.center(status_panel))

    existing = sorted(
        p
        for p in WATCH_FOLDER.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    for img_path in existing:
        scan_image(img_path)

    event_handler = ImageViewHandler()
    observer = Observer()
    observer.schedule(event_handler, str(WATCH_FOLDER), recursive=False)
    observer.start()

    try:
        with Live(console=console, refresh_per_second=6, transient=True) as watch_live:
            pulse_chars = ["◐", "◓", "◑", "◒"]
            idx = 0
            while True:
                ch = pulse_chars[idx % len(pulse_chars)]
                idx += 1
                watch_live.update(
                    Align.center(
                        Text(f" {ch} Monitoring {WATCH_FOLDER} for new images... ", style="bold cyan")
                    )
                )
                time.sleep(0.25)
    except KeyboardInterrupt:
        console.print(Align.center("\n[bold yellow][!] Stopping IMAGE SCANNER...[/bold yellow]"))
        observer.stop()
    observer.join()
    sys.exit(0)


if __name__ == "__main__":
    main()
