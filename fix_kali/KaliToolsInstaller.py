#!/usr/bin/env python3
# ==============================================================================
# Kali Tools Installer
# Description: Interactive 3-Column TUI Cybersecurity Tools Installer & Launcher
#              (600+ Kali Ecosystem Catalog | 6 Core Categories x 10 Tools Each)
# Made By: Elijah Atienza | The CEO of tokemekiAi
# ==============================================================================

import datetime
import os
import re
import select
import shutil
import subprocess
import sys
import threading
import time

# ANSI Colors
GREEN = "\033[0;32m"
YELLOW = "\033[1;33m"
RED = "\033[0;31m"
BLUE = "\033[0;34m"
CYAN = "\033[0;36m"
MAGENTA = "\033[0;35m"
WHITE = "\033[1;37m"
BOLD = "\033[1m"
DIM = "\033[2m"
NC = "\033[0m"

ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(text: str) -> str:
    return ANSI_ESCAPE.sub("", text)


def get_term_width() -> int:
    return max(shutil.get_terminal_size((138, 36)).columns, 136)


def render_live_header_lines():
    now = datetime.datetime.now()
    live_dt = now.strftime("%a, %b %d, %Y | %I:%M:%S %p")
    title = "KALI TOOLS INSTALLER - CYBERSECURITY SUITE (600+ CATALOG)"
    subtitle = "Made by Elijah Atienza - The CEO of tokemekiAi"

    width = get_term_width()
    border = f"{CYAN}{'=' * width}{NC}"

    left_r1 = f" {BOLD}{WHITE}{title}{NC}"
    right_r1 = f"{BOLD}{GREEN}[ LIVE: {live_dt} ]{NC} "
    pad_r1 = max(1, width - len(strip_ansi(left_r1)) - len(strip_ansi(right_r1)))

    left_r2 = f" {BOLD}{YELLOW}{subtitle}{NC}"
    right_r2 = f"{CYAN}[ 6 Categories | 60 Core Tools | 600+ Kali Meta ]{NC} "
    pad_r2 = max(1, width - len(strip_ansi(left_r2)) - len(strip_ansi(right_r2)))

    return [
        border,
        f"{left_r1}{' ' * pad_r1}{right_r1}",
        f"{left_r2}{' ' * pad_r2}{right_r2}",
        border,
    ]


def print_live_header():
    for line in render_live_header_lines():
        print(line)


def update_top_right_clock_inplace():
    now = datetime.datetime.now()
    live_dt = now.strftime("%a, %b %d, %Y | %I:%M:%S %p")
    title = "KALI TOOLS INSTALLER - CYBERSECURITY SUITE (600+ CATALOG)"
    width = get_term_width()

    left_r1 = f" {BOLD}{WHITE}{title}{NC}"
    right_r1 = f"{BOLD}{GREEN}[ LIVE: {live_dt} ]{NC} "
    pad_r1 = max(1, width - len(strip_ansi(left_r1)) - len(strip_ansi(right_r1)))
    line_r1 = f"{left_r1}{' ' * pad_r1}{right_r1}"

    sys.stdout.write(f"\033[s\033[2;1H{line_r1}\033[u")
    sys.stdout.flush()


def live_input(prompt: str) -> str:
    sys.stdout.write(prompt)
    sys.stdout.flush()
    while True:
        ready, _, _ = select.select([sys.stdin], [], [], 1.0)
        if ready:
            return sys.stdin.readline().rstrip("\r\n")
        update_top_right_clock_inplace()


def print_tui_row(left_raw: str, center_raw: str, right_raw: str):
    left_w, center_w, right_w = 43, 45, 44
    l_pad = max(0, left_w - len(strip_ansi(left_raw)))
    c_pad = max(0, center_w - len(strip_ansi(center_raw)))
    r_pad = max(0, right_w - len(strip_ansi(right_raw)))
    print(
        f"{left_raw}{' ' * l_pad} {CYAN}|{NC} "
        f"{center_raw}{' ' * c_pad} {CYAN}|{NC} "
        f"{right_raw}{' ' * r_pad}"
    )


CATEGORIES = {
    "1": {
        "name": "Information Gathering & OSINT",
        "meta": "kali-tools-information-gathering",
        "tools": [
            ("nmap", "nmap", "nmap --version"),
            ("theHarvester", "theharvester", "theHarvester -h"),
            ("recon-ng", "recon-ng", "recon-ng --version"),
            ("maltego", "maltego", "which maltego"),
            ("amass", "amass", "amass -version"),
            ("sherlock", "sherlock", "sherlock --version"),
            ("dnsenum", "dnsenum", "which dnsenum"),
            ("fierce", "fierce", "fierce -h"),
            ("whatweb", "whatweb", "whatweb --version"),
            ("masscan", "masscan", "masscan --version"),
        ],
    },
    "2": {
        "name": "Vulnerability & Web Analysis",
        "meta": "kali-tools-web",
        "tools": [
            ("nikto", "nikto", "nikto -Version"),
            ("sqlmap", "sqlmap", "sqlmap --version"),
            ("burpsuite", "burpsuite", "which burpsuite"),
            ("owasp-zap", "zaproxy", "which zaproxy"),
            ("gobuster", "gobuster", "gobuster version"),
            ("dirb", "dirb", "which dirb"),
            ("ffuf", "ffuf", "ffuf -V"),
            ("wpscan", "wpscan", "wpscan --version"),
            ("nuclei", "nuclei", "nuclei -version"),
            ("wfuzz", "wfuzz", "wfuzz --version"),
        ],
    },
    "3": {
        "name": "Wireless & Radio Auditing",
        "meta": "kali-tools-wireless",
        "tools": [
            ("aircrack-ng", "aircrack-ng", "aircrack-ng --help"),
            ("wifite", "wifite", "wifite --help"),
            ("kismet", "kismet", "kismet --version"),
            ("reaver", "reaver", "which reaver"),
            ("bully", "bully", "which bully"),
            ("fern-wifi-cracker", "fern-wifi-cracker", "which fern-wifi-cracker"),
            ("macchanger", "macchanger", "macchanger --version"),
            ("pixiewps", "pixiewps", "which pixiewps"),
            ("mdk4", "mdk4", "which mdk4"),
            ("bettercap", "bettercap", "bettercap -version"),
        ],
    },
    "4": {
        "name": "Exploitation & Post-Exploitation",
        "meta": "kali-tools-exploitation",
        "tools": [
            ("metasploit-framework", "metasploit-framework", "msfconsole --version"),
            ("searchsploit", "exploitdb", "searchsploit -h"),
            ("beef-xss", "beef-xss", "which beef-xss"),
            ("setoolkit", "set", "which setoolkit"),
            ("netcat", "netcat-traditional", "nc -h"),
            ("socat", "socat", "socat -V"),
            ("proxychains4", "proxychains4", "which proxychains4"),
            ("impacket-scripts", "python3-impacket", "which impacket-smbserver"),
            ("evil-winrm", "evil-winrm", "evil-winrm -h"),
            ("mimikatz", "mimikatz", "which mimikatz"),
        ],
    },
    "5": {
        "name": "Password & Hash Cracking",
        "meta": "kali-tools-passwords",
        "tools": [
            ("hydra", "hydra", "hydra -h"),
            ("john", "john", "john --version"),
            ("hashcat", "hashcat", "hashcat --version"),
            ("medusa", "medusa", "medusa -V"),
            ("ophcrack", "ophcrack", "which ophcrack"),
            ("crunch", "crunch", "crunch -v"),
            ("cewl", "cewl", "cewl --version"),
            ("wordlists", "wordlists", "ls -lh /usr/share/wordlists"),
            ("ncrack", "ncrack", "ncrack --version"),
            ("hash-identifier", "hash-identifier", "which hash-identifier"),
        ],
    },
    "6": {
        "name": "Sniffing, Forensics & Reverse Eng.",
        "meta": "kali-tools-forensics",
        "tools": [
            ("wireshark", "wireshark", "wireshark --version"),
            ("tcpdump", "tcpdump", "tcpdump --version"),
            ("ettercap", "ettercap-text-only", "ettercap --version"),
            ("responder", "responder", "responder -h"),
            ("autopsy", "autopsy", "which autopsy"),
            ("binwalk", "binwalk", "binwalk --help"),
            ("exiftool", "libimage-exiftool-perl", "exiftool -ver"),
            ("radare2", "radare2", "r2 -v"),
            ("ghidra", "ghidra", "which ghidra"),
            ("sleuthkit", "sleuthkit", "fls -V"),
        ],
    },
}


def show_main_dashboard():
    os.system("clear")
    print_live_header()

    L = [
        f"{BOLD}{MAGENTA}[ 6 CORE CATEGORIES (10 TOOLS EACH) ]{NC}",
        f"{GREEN} 1){NC} Information Gathering & OSINT (10)",
        f"{GREEN} 2){NC} Vulnerability & Web Analysis (10)",
        f"{GREEN} 3){NC} Wireless & Radio Auditing (10)",
        f"{GREEN} 4){NC} Exploitation & Post-Exploit (10)",
        f"{GREEN} 5){NC} Password & Hash Cracking (10)",
        f"{GREEN} 6){NC} Sniffing, Forensics & RevEng (10)",
        "",
        f"{BOLD}{MAGENTA}[ FULL 600+ KALI CATALOG PACKAGES ]{NC}",
        f"{YELLOW} 7){NC} Install All 60 Featured Core Tools",
        f"{YELLOW} 8){NC} Install kali-linux-default (~150)",
        f"{YELLOW} 9){NC} Install kali-linux-large (~300)",
        f"{RED}10){NC} Install kali-linux-everything (600+)",
        "",
        f"{BOLD}{MAGENTA}[ QUICK LAUNCH & VERIFICATION ]{NC}",
        f"{CYAN}11){NC} Launch / Use Any Installed Tool",
        f"{CYAN}12){NC} Search Full 600+ APT Tool Catalog",
        "",
        "",
        "",
        "",
    ]

    C = [
        f"{BLUE}..............                               {NC}",
        f"{BLUE}            ..,;:ccc,.                       {NC}",
        f"{BLUE}          ......''';lxO.                     {NC}",
        f"{BLUE}.....''''..........,:ld;                     {NC}",
        f"{BLUE}           .';;;:::;,,.x,                    {NC}",
        f"{BLUE}      ..'''.            0Xxoc:,.  ...        {NC}",
        f"{BLUE}  ....                ,ONkc;,;cokOdc',.      {NC}",
        f"{BLUE} .                   OMo           ':ddo.    {NC}",
        f"{BLUE}                    dMc               :OO;   {NC}",
        f"{BLUE}                    0M.                 .:o  {NC}",
        f"{BLUE}                    ;Wd                      {NC}",
        f"{BLUE}                     ;XO,                    {NC}",
        f"{BLUE}                       ,d0Odlc;,..           {NC}",
        f"{BLUE}                           ..',;:cdOOd::,.   {NC}",
        f"{BLUE}                                    .:d;.':  {NC}",
        f"{BLUE}                                       'd,   {NC}",
        f"{BLUE}                                         ;l  {NC}",
        f"{BLUE}                                          .  {NC}",
        f"{BOLD}{CYAN}          K A L I   T O O L S                {NC}",
        f"{WHITE}      CYBERSECURITY INSTALLER SUITE          {NC}",
        f"{YELLOW}    Elijah Atienza | CEO of tokemekiAi       {NC}",
    ]

    R = [
        f"{BOLD}{MAGENTA}[ LIVE SYSTEM & CATALOG STATUS ]{NC}",
        f"{WHITE} Categories:{NC}  6 Modules x 10 Tools (60)",
        f"{WHITE} Full Suite:{NC}  600+ Official Kali Tools",
        f"{WHITE} Architecture:{NC} {os.uname().machine}",
        f"{WHITE} Privileges:{NC}  {'ROOT (Ready)' if os.geteuid() == 0 else 'USER (Run with sudo)'}",
        "",
        f"{BOLD}{MAGENTA}[ SYSTEM & REPO UTILITIES ]{NC}",
        f"{GREEN}13){NC} Refresh APT Repositories & Keys",
        f"{GREEN}14){NC} View Installed vs Missing (60 Core)",
        f"{GREEN}15){NC} Clean Downloaded APT Package Cache",
        "",
        f"{BOLD}{MAGENTA}[ CONTROLS & NAVIGATION ]{NC}",
        f"{CYAN} R){NC} Force Dashboard Redraw",
        f"{RED} 0){NC} Exit Kali Tools Installer",
        "",
        f"{DIM} Select 1-6 to open the 10-tool menu{NC}",
        f"{DIM} inside each cybersecurity category.{NC}",
        "",
        "",
        "",
        "",
    ]

    for i in range(len(C)):
        print_tui_row(L[i], C[i], R[i])

    width = get_term_width()
    print(f"{CYAN}{'=' * width}{NC}")
    print(f"{WHITE} Description:{NC} All-in-one Python cybersecurity tool installer & launcher for Kali Linux (6 categories x 10 tools + 600+ meta).")
    print(f"{YELLOW} Author:{NC}      Made by Elijah Atienza - The CEO of tokemekiAi")
    print(f"{CYAN}{'=' * width}{NC}")


def animated_download_and_install(display_name: str, pkg_name: str, launch_cmd: str):
    print(f"\n{CYAN}===================================================================={NC}")
    print(f"{BOLD}{WHITE} Target Tool:{NC} {GREEN}{display_name}{NC} ({pkg_name})")
    print(f"{CYAN}===================================================================={NC}")

    if os.geteuid() != 0:
        print(f"{RED}[!] Root privileges required to install packages. Re-run with: sudo python3 {sys.argv[0]}{NC}")
        return

    done_event = threading.Event()
    install_result = {"code": 0, "stderr": ""}

    def run_apt():
        proc = subprocess.run(
            ["apt-get", "install", "-y", pkg_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"},
        )
        install_result["code"] = proc.returncode
        install_result["stderr"] = proc.stderr
        done_event.set()

    thread = threading.Thread(target=run_apt, daemon=True)
    thread.start()

    spinner = ["|", "/", "-", "\\"]
    idx = 0
    progress = 0
    bar_len = 36

    while not done_event.is_set():
        if progress < 94:
            progress += 2
        filled = int(bar_len * progress / 100)
        bar = f"{GREEN}{'#' * filled}{DIM}{'-' * (bar_len - filled)}{NC}"
        now_str = datetime.datetime.now().strftime("%I:%M:%S %p")
        sys.stdout.write(
            f"\r {CYAN}[{spinner[idx % len(spinner)]}]{NC} Downloading & Installing {BOLD}{display_name}{NC} "
            f"[{bar}] {YELLOW}{progress:3d}%{NC} {DIM}({now_str}){NC}"
        )
        sys.stdout.flush()
        idx += 1
        time.sleep(0.15)

    thread.join()

    if install_result["code"] == 0:
        full_bar = f"{GREEN}{'#' * bar_len}{NC}"
        sys.stdout.write(
            f"\r {GREEN}[OK]{NC} Downloaded & Installed {BOLD}{display_name}{NC} "
            f"[{full_bar}] {GREEN}100%{NC}          \n"
        )
        sys.stdout.flush()
        print(f"{GREEN}[+] {display_name} is ready to use!{NC}")

        use_now = input(f"\n{YELLOW}[?] Do you want to launch/use '{display_name}' right now? [y/N]: {NC}").strip().lower()
        if use_now == "y":
            launch_tool_animation(display_name, launch_cmd)
    else:
        sys.stdout.write("\n")
        print(f"{RED}[!] Installation failed for {pkg_name}.{NC}")
        if install_result["stderr"]:
            print(f"{DIM}{install_result['stderr'].strip()[:300]}{NC}")


def launch_tool_animation(display_name: str, launch_cmd: str):
    steps = [
        "Initializing environment & dependencies...",
        "Loading cybersecurity modules...",
        f"Launching: {launch_cmd}",
    ]
    for step in steps:
        sys.stdout.write(f"\r {CYAN}[*]{NC} {step:<55}")
        sys.stdout.flush()
        time.sleep(0.35)
    print(f"\n{CYAN}--------------------------------------------------------------------{NC}")
    subprocess.run(launch_cmd, shell=True)
    print(f"{CYAN}--------------------------------------------------------------------{NC}")
    print(f"{GREEN}[+] Finished running {display_name}.{NC}")


def is_tool_installed(display_name: str, pkg_name: str) -> bool:
    if shutil.which(display_name):
        return True
    res = subprocess.run(
        ["dpkg", "-s", pkg_name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return res.returncode == 0


def open_category_menu(cat_id: str):
    cat = CATEGORIES[cat_id]
    while True:
        os.system("clear")
        print_live_header()
        print(f"\n {BOLD}{MAGENTA}CATEGORY 0{cat_id}: {cat['name'].upper()} (10 TOOLS){NC}")
        print(f" {DIM}Metapackage equivalent: {cat['meta']}{NC}")
        print(f" {CYAN}{'-' * 86}{NC}")

        for idx, (t_name, t_pkg, _) in enumerate(cat["tools"], start=1):
            installed = is_tool_installed(t_name, t_pkg)
            status = f"{GREEN}[INSTALLED]{NC}" if installed else f"{YELLOW}[AVAILABLE]{NC}"
            print(f"  {GREEN}{idx:2d}){NC} {BOLD}{WHITE}{t_name:<24}{NC} {DIM}(pkg: {t_pkg:<24}){NC} {status}")

        print(f" {CYAN}{'-' * 86}{NC}")
        print(f"  {YELLOW} A){NC} Install ALL 10 Tools in {cat['name']}")
        print(f"  {CYAN} B){NC} Back to Main Menu")
        print(f" {CYAN}{'-' * 86}{NC}")

        sub_choice = live_input(" Select tool [1-10], [A] Install All 10, or [B] Back: ").strip().lower()
        if sub_choice in ("b", "0"):
            break
        elif sub_choice == "a":
            for t_name, t_pkg, t_cmd in cat["tools"]:
                animated_download_and_install(t_name, t_pkg, t_cmd)
            input("\nPress [Enter] to continue...")
        elif sub_choice.isdigit() and 1 <= int(sub_choice) <= 10:
            t_name, t_pkg, t_cmd = cat["tools"][int(sub_choice) - 1]
            if is_tool_installed(t_name, t_pkg):
                print(f"\n{GREEN}[+] {t_name} is already installed!{NC}")
                act = input(f"{YELLOW}[?] [L]aunch/Use it now, [R]einstall, or [C]ancel? [L/r/c]: {NC}").strip().lower()
                if act in ("", "l"):
                    launch_tool_animation(t_name, t_cmd)
                elif act == "r":
                    animated_download_and_install(t_name, t_pkg, t_cmd)
            else:
                animated_download_and_install(t_name, t_pkg, t_cmd)
            input("\nPress [Enter] to continue...")
        else:
            print(f"{RED}[!] Invalid selection.{NC}")
            time.sleep(0.8)


def install_all_60_featured():
    print(f"\n{BOLD}{YELLOW}=== Installing All 60 Featured Tools Across 6 Categories ==={NC}")
    for cat_id in sorted(CATEGORIES.keys()):
        cat = CATEGORIES[cat_id]
        print(f"\n{MAGENTA}>>> Category {cat_id}: {cat['name']}{NC}")
        for t_name, t_pkg, t_cmd in cat["tools"]:
            animated_download_and_install(t_name, t_pkg, t_cmd)
    input("\nPress [Enter] to return to the main menu...")


def search_600_catalog():
    os.system("clear")
    print_live_header()
    term = live_input(f"\n{CYAN}[?] Enter keyword to search across all 600+ Kali packages (e.g. wifi, dns, proxy, forensic): {NC}").strip()
    if not term:
        return
    print(f"\n{YELLOW}[*] Searching Kali APT repository for '{term}'...{NC}\n")
    subprocess.run(["apt-cache", "search", term])
    pkg_to_install = input(f"\n{GREEN}[?] Type exact package name to install with animation (or Enter to skip): {NC}").strip()
    if pkg_to_install:
        animated_download_and_install(pkg_to_install, pkg_to_install, f"which {pkg_to_install}")
    input("\nPress [Enter] to return to the main menu...")


def launch_custom_tool():
    os.system("clear")
    print_live_header()
    cmd = live_input(f"\n{CYAN}[?] Enter tool name or command to launch/use (e.g. nmap, sqlmap, hydra, msfconsole): {NC}").strip()
    if not cmd:
        return
    binary = cmd.split()[0]
    if shutil.which(binary):
        launch_tool_animation(binary, cmd)
    else:
        print(f"{RED}[!] '{binary}' is not installed yet.{NC}")
        ans = input(f"{YELLOW}[?] Attempt to download & install '{binary}' now? [y/N]: {NC}").strip().lower()
        if ans == "y":
            animated_download_and_install(binary, binary, cmd)
    input("\nPress [Enter] to return to the main menu...")


def audit_60_tools():
    os.system("clear")
    print_live_header()
    print(f"\n{BOLD}{CYAN}--- Installed vs Missing Audit (60 Core Tools Across 6 Categories) ---{NC}\n")
    installed_count = 0
    for cat_id in sorted(CATEGORIES.keys()):
        cat = CATEGORIES[cat_id]
        print(f"{BOLD}{MAGENTA}[{cat_id}] {cat['name']}{NC}")
        row_items = []
        for t_name, t_pkg, _ in cat["tools"]:
            if is_tool_installed(t_name, t_pkg):
                installed_count += 1
                row_items.append(f"{GREEN}+ {t_name}{NC}")
            else:
                row_items.append(f"{DIM}- {t_name}{NC}")
        print("   " + "  |  ".join(row_items[:5]))
        print("   " + "  |  ".join(row_items[5:]))
        print("")
    print(f"{BOLD}{WHITE}Summary:{NC} {GREEN}{installed_count}/60{NC} core featured tools currently installed.")
    input("\nPress [Enter] to return to the main menu...")


def main():
    while True:
        show_main_dashboard()
        choice = live_input(" Select an option [0-15]: ").strip().lower()

        if choice in CATEGORIES:
            open_category_menu(choice)
        elif choice == "7":
            install_all_60_featured()
        elif choice == "8":
            animated_download_and_install("Kali Linux Default (~150 Tools)", "kali-linux-default", "nmap --version")
            input("\nPress [Enter] to return to the main menu...")
        elif choice == "9":
            animated_download_and_install("Kali Linux Large (~300 Tools)", "kali-linux-large", "nmap --version")
            input("\nPress [Enter] to return to the main menu...")
        elif choice == "10":
            animated_download_and_install("Kali Linux Everything (All 600+ Tools)", "kali-linux-everything", "nmap --version")
            input("\nPress [Enter] to return to the main menu...")
        elif choice == "11":
            launch_custom_tool()
        elif choice == "12":
            search_600_catalog()
        elif choice == "13":
            if os.geteuid() == 0:
                print(f"\n{YELLOW}[*] Updating Kali APT package lists...{NC}")
                subprocess.run(["apt-get", "update", "--fix-missing"])
                print(f"{GREEN}[+] Repositories refreshed.{NC}")
            else:
                print(f"{RED}[!] Run with sudo to update APT repositories.{NC}")
            input("\nPress [Enter] to return to the main menu...")
        elif choice == "14":
            audit_60_tools()
        elif choice == "15":
            if os.geteuid() == 0:
                subprocess.run(["apt-get", "clean"])
                print(f"{GREEN}[+] APT package cache cleaned.{NC}")
            else:
                print(f"{RED}[!] Run with sudo to clean APT cache.{NC}")
            input("\nPress [Enter] to return to the main menu...")
        elif choice == "r" or choice == "":
            continue
        elif choice == "0":
            print(f"{GREEN}Exiting Kali Tools Installer (Made by Elijah Atienza - CEO of tokemekiAi).{NC}")
            break
        else:
            print(f"{RED}[!] Invalid option. Choose 0-15.{NC}")
            time.sleep(0.8)


if __name__ == "__main__":
    main()
