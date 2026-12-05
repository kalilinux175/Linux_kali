#!/usr/bin/env python3
"""
IMAGE SCANNER (Manual Interactive Mode)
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
from rich.spinner import Spinner
from rich.table import Table
from rich.text import Text

console = Console()

WATCH_FOLDER = Path("imageveiw")
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
IP_REGEX = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b"
)

AUTHOR_INFO = {
    "name": "Elijah Atienza",
    "role": "CEO of TokemekiAi",
    "facebook_group": "https://www.facebook.com/groups/1838033610428997",
    "facebook_profile": "https://www.facebook.com/groups/1838033610428997/user/61597279555344",
    "youtube": "https://www.youtube.com/@Theshadow175",
    "tiktok": "https://www.tiktok.com/@theshadow.exe175",
    "github": "https://github.com/kalilinux175",
}

KALI_DRAGON = [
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

TERMS_AND_WARNINGS = (
    "[bold red]WARNING:[/bold red] Unauthorized scanning, extraction, or inspection of private, "
    "restricted, or third-party files without explicit permission may violate laws and policies.\n"
    "[bold yellow]TERMS & CONDITIONS:[/bold yellow] By running IMAGE SCANNER, you agree to use this "
    "tool strictly for lawful cybersecurity, forensic, or educational purposes on files you own "
    "or are authorized to examine. Provided AS-IS without warranty; the user bears full "
    "responsibility for compliance with applicable laws.\n"
    f"[bold cyan]AUTHORIZED BY:[/bold cyan] [bold white]{AUTHOR_INFO['name']}[/bold white], "
    f"CEO of [bold magenta]TokemekiAi[/bold magenta]."
)


def render_dragon(
    primary_style: str = "bold bright_blue",
    accent_style: str = "bold bright_cyan",
    scan_row: int | None = None,
) -> Text:
    art = Text()
    for idx, line in enumerate(KALI_DRAGON):
        row_style = accent_style if scan_row is not None and abs(idx - scan_row) <= 1 else primary_style
        art.append(line + "\n", style=row_style)
    return art


def build_header_panel(
    border_style: str = "bright_blue",
    primary_style: str = "bold bright_blue",
    accent_style: str = "bold bright_cyan",
    scan_row: int | None = None,
    badge: str = "◆",
) -> Align:
    content = Group(
        Align.center(render_dragon(primary_style, accent_style, scan_row=scan_row)),
        Align.center(
            Text.from_markup(
                f"\n[bold cyan]{badge} IMAGE SCANNER — MANUAL MODE {badge}[/bold cyan]\n"
                f"[bold white]Authorized by {AUTHOR_INFO['name']} (CEO of TokemekiAi)[/bold white]"
            )
        ),
    )
    panel = Panel(
        Align.center(content),
        title="[bold magenta]KALI FORENSIC ENGINE[/bold magenta]",
        border_style=border_style,
        box=box.DOUBLE_EDGE,
        width=84,
        padding=(0, 2),
    )
    return Align.center(panel)


def show_header() -> None:
    borders = ["cyan", "bright_cyan", "bright_blue", "magenta", "bright_magenta"]
    spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    with Live(console=console, refresh_per_second=16, transient=True) as live:
        for step in range(26):
            live.update(
                build_header_panel(
                    border_style=borders[step % len(borders)],
                    primary_style="bold bright_blue" if step % 2 == 0 else "bold blue",
                    accent_style="bold bright_white" if step % 5 == 0 else "bold bright_cyan",
                    scan_row=step % len(KALI_DRAGON),
                    badge=spinners[step % len(spinners)],
                )
            )
            time.sleep(0.055)

    console.print(
        build_header_panel(
            border_style="bright_cyan",
            primary_style="bold bright_blue",
            accent_style="bold cyan",
            scan_row=None,
            badge="◆",
        )
    )

    terms_panel = Panel(
        Align.center(Text.from_markup(TERMS_AND_WARNINGS)),
        title="[bold red]TERMS, CONDITIONS & AUTHORIZATION NOTICE[/bold red]",
        border_style="red",
        box=box.ROUNDED,
        width=92,
        padding=(0, 2),
    )
    console.print(Align.center(terms_panel))

    links_panel = Panel(
        Align.center(
            f"[bold yellow]GitHub:[/bold yellow] {AUTHOR_INFO['github']}  |  "
            f"[bold yellow]Facebook Group:[/bold yellow] {AUTHOR_INFO['facebook_group']}\n"
            f"[bold yellow]YouTube:[/bold yellow] {AUTHOR_INFO['youtube']}  |  "
            f"[bold yellow]TikTok:[/bold yellow] {AUTHOR_INFO['tiktok']}"
        ),
        title="[bold cyan]AUTHOR & TOKEMEKIAI CHANNELS[/bold cyan]",
        border_style="bright_blue",
        box=box.SIMPLE_HEAVY,
        width=92,
        padding=(0, 1),
    )
    console.print(Align.center(links_panel))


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
        "embedded_ips": [],
    }

    raw_items_text = []

    if img.info:
        for k, v in img.info.items():
            raw_items_text.append(f"{k}: {v}")

    exif_data = img.getexif()
    if exif_data:
        tag_map = {ExifTags.TAGS.get(k, k): v for k, v in exif_data.items()}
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
            results["exiftool"] = f"Available ({len(lines)} tags)"
        except Exception as exc:
            results["exiftool"] = f"Error: {exc}"
    else:
        results["exiftool"] = "Not installed"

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
            results["binwalk"] = f"{len(sig_lines)} signature line(s)"
        except Exception as exc:
            results["binwalk"] = f"Error: {exc}"
    else:
        results["binwalk"] = "Not installed"

    return results


def animate_scan(file_name: str) -> None:
    steps = [
        ("Computing MD5 / SHA-1 / SHA-256 hashes", "cyan"),
        ("Extracting EXIF tags, timestamps & GPS", "bright_cyan"),
        ("Scanning metadata & chunks for IPv4 strings", "bright_blue"),
        ("Calculating RGB stats, entropy & trailing bytes", "magenta"),
        ("Checking external Kali tools (exiftool / binwalk)", "green"),
    ]
    total_ticks = len(steps) * 3
    with Live(console=console, refresh_per_second=14, transient=True) as live:
        tick_num = 0
        for label, color in steps:
            for _ in range(3):
                tick_num += 1
                pct = int((tick_num / total_ticks) * 100)
                filled = int((tick_num / total_ticks) * 24)
                bar = "▰" * filled + "▱" * (24 - filled)
                card = Panel(
                    Align.center(
                        Group(
                            Spinner("dots12", text=Text(f" {label}", style=f"bold {color}")),
                            Text(f"\n{bar} {pct}%", style=f"bold {color}"),
                        )
                    ),
                    title=f"[bold white]SCANNING: {file_name}[/bold white]",
                    border_style=color,
                    box=box.DOUBLE,
                    width=64,
                    padding=(0, 2),
                )
                live.update(Align.center(card))
                time.sleep(0.05)


def scan_image(file_path: Path) -> None:
    if not file_path.exists() or not file_path.is_file():
        console.print(Align.center(f"[red]File not found: {file_path}[/red]"))
        return

    animate_scan(file_path.name)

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
        "device_make": "Not found",
        "device_model": "Not found",
        "software": "Not found",
        "datetime_original": "Not found",
        "datetime_digitized": "Not found",
        "gps_coords": "Not embedded in EXIF",
        "maps_link": "N/A",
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
        console.print(Align.center(f"[bold red][!] Parse error:[/bold red] {exc}"))

    cli_tools = run_optional_cli_tools(file_path)

    table = Table(
        title=f"Forensic Report — {file_path.name}",
        box=box.ROUNDED,
        border_style="bright_blue",
        header_style="bold magenta",
        show_lines=True,
        width=92,
    )
    table.add_column("Category", style="bold cyan", no_wrap=True, width=22)
    table.add_column("Findings", style="white")

    table.add_row("File & Size", f"{file_path.resolve()} ({stat_info.st_size:,} bytes)")
    table.add_row("Image Info", f"{img_format} | Mode: {img_mode} | Resolution: {img_size}")
    table.add_row(
        "Timestamps",
        f"Modified: {datetime.fromtimestamp(stat_info.st_mtime)} | Changed: {datetime.fromtimestamp(stat_info.st_ctime)}",
    )
    table.add_row(
        "Device / Software",
        f"Make: {meta_info['device_make']} | Model: {meta_info['device_model']} | Software: {meta_info['software']}",
    )
    table.add_row(
        "EXIF Time",
        f"Original: {meta_info['datetime_original']} | Digitized: {meta_info['datetime_digitized']}",
    )
    table.add_row(
        "GPS Location",
        f"{meta_info['gps_coords']}"
        + (f"\nMap: {meta_info['maps_link']}" if meta_info["maps_link"] != "N/A" else ""),
    )
    table.add_row(
        "IP Indicators",
        ", ".join(meta_info["embedded_ips"]) if meta_info["embedded_ips"] else "None found",
    )
    table.add_row(
        "Hashes",
        f"MD5:    {hashes['MD5']}\nSHA-1:  {hashes['SHA-1']}\nSHA-256:{hashes['SHA-256']}",
    )
    table.add_row(
        "RGB & Stego",
        f"Mean RGB: {stego_info['mean_rgb']} | StdDev: {stego_info['std_rgb']}\n"
        f"File Entropy: {stego_info['file_entropy']} / 8.0 | LSB Entropy: {stego_info['lsb_entropy']} / 8.0\n"
        f"Trailing Bytes: {stego_info['trailing_bytes']}",
    )
    table.add_row("Kali CLI Tools", " | ".join(f"{k}: {v}" for k, v in cli_tools.items()))

    console.print(Align.center(table))
    console.print(
        Align.center(
            f"[dim]Authorized by {AUTHOR_INFO['name']} (CEO of TokemekiAi)[/dim]\n"
        )
    )


def list_images(folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    return sorted(
        p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def display_image_picker(images: list[Path]) -> None:
    picker = Table(
        title=f"Available Images in ./{WATCH_FOLDER.name}",
        box=box.DOUBLE_EDGE,
        border_style="cyan",
        header_style="bold yellow",
        width=80,
    )
    picker.add_column("#", style="bold cyan", justify="right", width=4)
    picker.add_column("Filename", style="bold white")
    picker.add_column("Ext", style="bold magenta", justify="center", width=8)
    picker.add_column("Size", style="dim", justify="right", width=12)

    for idx, img_path in enumerate(images, start=1):
        size_kb = f"{img_path.stat().st_size / 1024:.1f} KB"
        picker.add_row(str(idx), img_path.name, img_path.suffix.lower(), size_kb)

    console.print(Align.center(picker))


def parse_selection(raw: str, count: int) -> list[int] | str:
    choice = raw.strip().lower()
    if choice in ("q", "quit", "exit"):
        return "quit"
    if choice in ("r", "refresh", "reload"):
        return "refresh"
    if choice in ("all", "*"):
        return list(range(count))

    selected: list[int] = []
    for token in choice.replace(";", ",").split(","):
        token = token.strip()
        if not token:
            continue
        if "-" in token:
            parts = token.split("-", 1)
            if parts[0].isdigit() and parts[1].isdigit():
                start, end = int(parts[0]), int(parts[1])
                step = 1 if start <= end else -1
                for num in range(start, end + step, step):
                    if 1 <= num <= count and (num - 1) not in selected:
                        selected.append(num - 1)
        elif token.isdigit():
            num = int(token)
            if 1 <= num <= count and (num - 1) not in selected:
                selected.append(num - 1)

    return selected if selected else "invalid"


def main() -> None:
    show_header()

    while True:
        images = list_images(WATCH_FOLDER)
        if not images:
            console.print(
                Align.center(
                    f"[yellow]No JPG/JPEG/PNG images in ./{WATCH_FOLDER.name}. "
                    "Add files, then press Enter to refresh or 'q' to quit.[/yellow]"
                )
            )
            cmd = console.input("[bold cyan]Action [Enter=refresh / q=quit]: [/bold cyan]").strip().lower()
            if cmd in ("q", "quit", "exit"):
                break
            continue

        display_image_picker(images)
        console.print(
            Align.center(
                "[dim]Pick one or more (e.g. [bold]1[/bold], [bold]1,2[/bold], [bold]1-3[/bold], "
                "[bold]all[/bold]) • [bold]r[/bold] to refresh • [bold]q[/bold] to quit[/dim]"
            )
        )
        raw = console.input("[bold green]Select image(s) to scan: [/bold green]")
        parsed = parse_selection(raw, len(images))

        if parsed == "quit":
            break
        if parsed == "refresh":
            continue
        if parsed == "invalid":
            console.print(Align.center("[bold red]Invalid selection. Try again.[/bold red]\n"))
            continue

        for idx in parsed:
            scan_image(images[idx])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print(Align.center("\n[bold yellow]Exited.[/bold yellow]"))
        sys.exit(0)
