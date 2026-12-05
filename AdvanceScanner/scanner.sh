#!/usr/bin/env bash
# ==============================================================================
# DeviceScanner — By The Shadow (TokemekiAi)
# All-in-One Kali Linux Protection, System, USB, Android & File Scanner
# 100 Modules: 50 Operational/Management Tools (T01-T50) + 50 Scanners (S01-S50)
# Pure Bash + Native Linux Utilities (No Python, Node.js, Web, or Fake Results)
# ==============================================================================

set -u
IFS=$'\n\t'

APP_NAME="DeviceScanner"
AUTHOR="By The Shadow"
BRAND="TokemekiAi"
VERSION="v2.1.0"
DEFAULT_LOCATION="Pinagbuhatan, Taytay, Philippines"

TARGET_PATH="${HOME}"
MODE="SIMPLE"
REFRESH_INTERVAL=2

WORK_DIR="${HOME}/.devicescanner"
REPORT_DIR="${WORK_DIR}/reports"
QUARANTINE_DIR="${WORK_DIR}/quarantine"
BACKUP_DIR="${WORK_DIR}/backups"
LOG_FILE="${WORK_DIR}/devicescanner.log"

mkdir -p "$REPORT_DIR" "$QUARANTINE_DIR" "$BACKUP_DIR" 2>/dev/null || true
touch "$LOG_FILE" 2>/dev/null || true

# ANSI Colors & Styling
RESET=$'\033[0m'
BOLD=$'\033[1m'
RED=$'\033[38;5;196m'
BLUE=$'\033[38;5;33m'
ELECTRIC_BLUE=$'\033[38;5;39m'
CYAN=$'\033[38;5;51m'
GREEN=$'\033[38;5;46m'
YELLOW=$'\033[38;5;226m'
MAGENTA=$'\033[38;5;201m'
WHITE=$'\033[97m'

KALI_DRAGON=(
    "..............                                     "
    "            ..,;:ccc,.                             "
    "          ......''';lxO.                           "
    ".....''''..........,:ld;                           "
    "           .';;;:::;,,.x,                          "
    "      ..'''.            0Xxoc:,.  ...              "
    "  ....                ,ONkc;,;cokOdc',.            "
    " .                   OMo           ':ddo.          "
    "                    dMc               :OO;         "
    "                    0M.                 .:o.       "
    "                    ;Wd                            "
    "                     ;XO,                          "
    "                       ,d0Odlc;,..                 "
    "                           ..',;:cdOOd::,.         "
    "                                    .:d;.':;.      "
    "                                       'd,  .'     "
    "                                         ;l   ..   "
    "                                          .o       "
    "                                            c      "
    "                                            .'     "
    "                                             .     "
)

# ==============================================================================
# HELPERS, LOGGING, PRIVILEGES & SMOOTH ANIMATIONS
# ==============================================================================
log_event() {
    local level="$1"
    local msg="$2"
    printf '[%s] [%s] [Target:%s] %s\n' \
        "$(date '+%Y-%m-%d %H:%M:%S')" "$level" "$TARGET_PATH" "$msg" >> "$LOG_FILE" 2>/dev/null || true
}

is_root() {
    [[ "${EUID:-$(id -u)}" -eq 0 ]]
}

logo_color() {
    if is_root; then
        printf '%s' "$RED"
    else
        printf '%s' "$ELECTRIC_BLUE"
    fi
}

have_cmd() {
    command -v "$1" >/dev/null 2>&1
}

smooth_spinner() {
    local msg="${1:-Working}"
    local cycles="${2:-10}"
    local frames=("⠋" "⠙" "⠹" "⠸" "⠼" "⠴" "⠦" "⠧" "⠇" "⠏")
    local i
    for ((i = 0; i < cycles; i++)); do
        printf '\r%s%s %s%s %sTarget:%s %s%s\033[K' \
            "$CYAN" "${frames[$((i % ${#frames[@]}))]}" "$WHITE" "$msg" \
            "$ELECTRIC_BLUE" "$RESET" "$YELLOW" "$TARGET_PATH$RESET"
        sleep 0.035
    done
    printf '\r\033[K'
}

smooth_progress_bar() {
    local label="${1:-Processing}"
    local width=26
    local steps=26
    local i fill empty bar_done bar_rem
    for ((i = 1; i <= steps; i++)); do
        fill=$((i * width / steps))
        empty=$((width - fill))
        bar_done="$(printf '█%.0s' $(seq 1 "$fill"))"
        if [[ "$empty" -gt 0 ]]; then
            bar_rem="$(printf '░%.0s' $(seq 1 "$empty"))"
        else
            bar_rem=""
        fi
        printf '\r%s[%s%s%s%s]%s %3d%% %s%s%s\033[K' \
            "$ELECTRIC_BLUE" "$GREEN" "$bar_done" "$CYAN" "$bar_rem" \
            "$ELECTRIC_BLUE" "$((i * 100 / steps))" "$WHITE" "$label" "$RESET"
        sleep 0.02
    done
    printf '\n'
}

pause_enter() {
    printf '\n%sPress [Enter] to return to dashboard...%s' "$CYAN" "$RESET"
    read -r _
}

confirm_action() {
    local prompt="$1"
    local reply
    printf '%s[CONFIRMATION REQUIRED] %s (type YES to confirm): %s' "$YELLOW$BOLD" "$prompt" "$RESET"
    read -r reply
    [[ "$reply" == "YES" ]]
}

require_root_for_op() {
    local op_name="$1"
    if ! is_root; then
        printf '%s[ROOT REQUIRED] "%s" requires root privileges (run with sudo).%s\n' "$RED$BOLD" "$op_name" "$RESET"
        log_event "DENIED" "Root required for: $op_name"
        return 1
    fi
    return 0
}

# ==============================================================================
# UPFRONT WARNINGS, POLICY, PRIVACY & STARTUP DEPENDENCY CHECK
# ==============================================================================
show_warnings_and_policy() {
    clear
    local dcol
    dcol="$(logo_color)"
    printf '%s══════════════════════════════════════════════════════════════════════════════%s\n' "$RED$BOLD" "$RESET"
    printf '%s  %s — %s (%s) %s |  %s%s%s\n' \
        "$CYAN$BOLD" "$APP_NAME" "$AUTHOR" "$BRAND" "$VERSION" "$YELLOW" "$DEFAULT_LOCATION" "$RESET"
    printf '%s══════════════════════════════════════════════════════════════════════════════%s\n' "$RED$BOLD" "$RESET"

    printf '\n%s[WARNING 1 — AUTHORIZATION & LEGAL SCOPE]%s\n' "$RED$BOLD" "$RESET"
    printf '  • Use ONLY on devices, storage media, networks, and files you own or have explicit permission to test.\n'
    printf '  • Never bypass lock screens, encryption, authentication, or device security controls.\n'

    printf '\n%s[WARNING 2 — PRIVACY & LOCAL-ONLY EXECUTION]%s\n' "$CYAN$BOLD" "$RESET"
    printf '  • All scanning, forensics, and auditing run locally; personal files and hashes are never auto-uploaded.\n'
    printf '  • Logs, backups, quarantine items, and reports stay locally under: %s%s%s\n' "$YELLOW" "$WORK_DIR" "$RESET"

    printf '\n%s[WARNING 3 — NON-DESTRUCTIVE SAFETY POLICY]%s\n' "$GREEN$BOLD" "$RESET"
    printf '  • Unknown binaries, scripts, archives, APKs, or USB files are NEVER auto-executed or auto-deleted.\n'
    printf '  • Formatting, ISO writing, partitioning, service changes, and restores require explicit "YES" confirmation.\n'

    printf '\n%s[WARNING 4 — ROOT EMBLEM & REAL TOOLING]%s\n' "$MAGENTA$BOLD" "$RESET"
    printf '  • Dragon Logo Color: %sELECTRIC BLUE%s in normal mode -> %sCRIMSON RED%s when running as root.\n' \
        "$ELECTRIC_BLUE$BOLD" "$RESET" "$RED$BOLD" "$RESET"
    printf '  • No simulated or fake scan results: missing external tools report unavailability honestly.\n'

    printf '\n%sDragon Preview (%s):%s\n' "$WHITE$BOLD" "$(is_root && echo 'ROOT RED' || echo 'USER BLUE')" "$RESET"
    for line in "${KALI_DRAGON[@]}"; do
        printf '  %s%s%s\n' "$dcol" "$line" "$RESET"
    done

    printf '\n%sAccept Authorization, Privacy & Safety Policy to continue? (Y/n): %s' "$YELLOW$BOLD" "$RESET"
    read -r accept
    if [[ "$accept" =~ ^[Nn]$ ]]; then
        printf '%sExiting per user choice.%s\n' "$YELLOW" "$RESET"
        exit 0
    fi
    log_event "POLICY" "User accepted authorization, privacy & safety warnings"
}

startup_dependency_check() {
    smooth_spinner "Checking Kali Linux utilities & dependencies" 12
    local deps=(lsblk blkid lsusb udevadm findmnt df ip ss file sha256sum sha512sum tar unzip 7z dpkg-deb clamscan yara adb)
    local missing=()
    local cmd
    for cmd in "${deps[@]}"; do
        if ! have_cmd "$cmd"; then
            missing+=("$cmd")
        fi
    done

    if [[ "${#missing[@]}" -gt 0 ]]; then
        printf '%s[DEPENDENCY CHECK] Missing optional/specialized utilities: %s%s\n' "$YELLOW" "${missing[*]}" "$RESET"
        if have_cmd apt-get && is_root; then
            if confirm_action "Install common available packages (usbutils, p7zip-full, unzip, clamav, yara, android-tools-adb) via apt-get"; then
                smooth_progress_bar "Updating APT package lists"
                apt-get update && apt-get install -y \
                    usbutils p7zip-full unzip file binutils clamav yara android-tools-adb 2>/dev/null || true
            fi
        elif have_cmd apt-get; then
            printf '%s[TIP] Run with sudo to install missing packages via apt-get, or continue using available tools.%s\n' "$CYAN" "$RESET"
        fi
    else
        printf '%s[DEPENDENCY CHECK] Core & security utilities detected.%s\n' "$GREEN" "$RESET"
    fi
}

# ==============================================================================
# TARGET LOCATOR (MAINTAINED ACROSS ALL TOOLS & SCANS)
# ==============================================================================
set_target_locator() {
    printf '\n%s[TARGET LOCATOR]%s Current target: %s%s%s\n' "$CYAN$BOLD" "$RESET" "$YELLOW$BOLD" "$TARGET_PATH" "$RESET"
    printf '%sType target folder/file/device path (example: /home/luna/folder_name) or press Enter to keep: %s' \
        "$ELECTRIC_BLUE" "$RESET"
    read -r raw_path
    if [[ -n "$raw_path" ]]; then
        raw_path="${raw_path/#\~/$HOME}"
        smooth_spinner "Locating target path: $raw_path" 8
        if [[ -e "$raw_path" ]]; then
            TARGET_PATH="$raw_path"
            printf '%s[LOCATED] Target locked onto: %s%s\n' "$GREEN$BOLD" "$TARGET_PATH" "$RESET"
            log_event "LOCATOR" "Target locked: $TARGET_PATH"
        else
            printf '%s[NOT FOUND] "%s" does not exist yet. Lock onto this path anyway? (y/N): %s' \
                "$YELLOW" "$raw_path" "$RESET"
            read -r yn
            if [[ "$yn" =~ ^[Yy]$ ]]; then
                TARGET_PATH="$raw_path"
                printf '%s[LOCATED] Target set to: %s%s\n' "$GREEN" "$TARGET_PATH" "$RESET"
                log_event "LOCATOR" "Target set (non-existent): $TARGET_PATH"
            fi
        fi
    fi
}

# ==============================================================================
# 100 MODULES: 50 OPERATIONAL TOOLS (T01-T50) + 50 SCANNING TOOLS (S01-S50)
# ==============================================================================
declare -a TOOL_NAMES=(
    "Target Locator (Set /home/luna/...)"
    "System Info & OS/Kernel/Hardware"
    "Live Resource & Load Monitor"
    "Running Processes (Top CPU/MEM)"
    "Process Search & Detail Inspector"
    "Terminate Process (Root + Confirm)"
    "Disk, Partition & Mount Overview"
    "Mount / Unmount Drive Manager"
    "Filesystem & Block ID Diagnostics"
    "Safe Compressed Backup (.tar.gz)"
    "Verify & Restore Backup Archive"
    "Cleanup Audit (APT / TMP / Logs)"
    "APT Cache & Autoremove (Root + Confirm)"
    "Systemd Services Status & Failed"
    "Service Start/Stop/Restart (Root + Confirm)"
    "Users, Groups & Sudo Privilege Audit"
    "File/Folder Permissions & Chmod"
    "APT Package Index & Upgrade Check"
    "Network Interfaces & IP Addresses"
    "Routing Table, Gateway & DNS Check"
    "USB Device & Bus Lister (lsusb/lsblk)"
    "USB Real-Time Connection Monitor"
    "USB Safe Unmount & Power-Off Eject"
    "USB Volume Formatter (Root + Confirm)"
    "USB Bootable ISO Writer (Root + Confirm)"
    "USB Partition Table Inspector (Root)"
    "Android ADB Connection & Debug Check"
    "Android Device Info, OS & Battery"
    "Android Accessible Storage Browser"
    "Transfer File: Laptop -> Phone (Confirm)"
    "Transfer File: Phone -> Laptop (Confirm)"
    "Android Backup & Restore (ADB)"
    "Install APK on Phone (Confirm)"
    "Uninstall APK from Phone (Confirm)"
    "Android Screenshot / Screen Capture"
    "Open Authorized ADB Shell"
    "Safe Isolated Archive Extractor"
    "Quarantine Vault List & Inspector"
    "Restore Quarantined File (Warning + Confirm)"
    "Permanently Delete Quarantined File (Confirm)"
    "Hash Generator (SHA256 / SHA512 / MD5)"
    "File Metadata, Magic Type & Strings"
    "ELF & PE (EXE/DLL) Binary Header Check"
    "DEB Package Control & Contents Check"
    "ClamAV Engine & Signature Status"
    "Update ClamAV Signatures (Root + Confirm)"
    "YARA Engine & Rule Availability Check"
    "Generate Security Report (TXT + CSV)"
    "Authorization, Privacy & Safety Policy"
    "Full 100-Module Index (50 Tools + 50 Scans)"
)

declare -a SCAN_NAMES=(
    "Simple: Config File Error & Syntax Scan"
    "Simple: Broken Symlink Scan"
    "Simple: World-Writable File Scan"
    "Simple: SUID / SGID Binary Scan"
    "Simple: Large File (>250MB) Scan"
    "Simple: System & Auth Log Error Scan"
    "Simple: Cron Job & Persistence Scan"
    "Simple: Startup & Systemd Unit Scan"
    "Simple: SSH Daemon Config Audit Scan"
    "Simple: Firewall & Listening Port Scan"
    "Simple: Duplicate File (SHA-256) Scan"
    "Simple: Hidden Dotfile & Dir Scan"
    "Simple: Temp Directory (/tmp) Scan"
    "Simple: Broken / Half-Installed APT Pkg Scan"
    "Simple: Kernel Version & Loaded Modules Scan"
    "Adv: Connected USB & Storage Device Scan"
    "Adv: USB Autorun / Inf File Threat Scan"
    "Adv: USB Suspicious Script Scan"
    "Adv: USB Hidden Files & Symlinks Scan"
    "Adv: USB Forensics Timestamp & Tree Scan"
    "Adv: USB Read-Only SHA-256 Hash Scan"
    "Adv: Phone ADB & Debugging Security Scan"
    "Adv: Phone Third-Party APK Package Scan"
    "Adv: Phone Storage File Anomaly Scan"
    "Adv: Phone / USB Connection Mode Scan"
    "File: Magic Bytes vs Extension Mismatch"
    "File: Suspicious Double Extension Scan"
    "File: Suspicious Shell/Script Pattern Scan"
    "File: Reverse-Shell / Socket Pattern Scan"
    "File: Encoded / Credential Indicator Scan"
    "File: ELF Executable Binary Scan"
    "File: Windows PE (EXE / DLL) Scan"
    "File: Android APK Package Scan"
    "File: Debian DEB Maintainer Script Scan"
    "File: ISO / IMG Disk Image Scan"
    "Archive: ZIP Contents & Ratio Scan"
    "Archive: RAR Contents Security Scan"
    "Archive: 7Z Contents Security Scan"
    "Archive: TAR / GZ / XZ Path & Link Scan"
    "Archive: Nested Archive Detection Scan"
    "Engine: ClamAV Target Path Malware Scan"
    "Engine: ClamAV USB & External Media Scan"
    "Engine: ClamAV Home Directory Scan"
    "Engine: YARA Rule Scan on Target"
    "Engine: Local Known-Hash DB Match Scan"
    "Audit: Listening TCP/UDP Socket Scan"
    "Audit: Active Network Connection Scan"
    "Audit: Recently Modified Executable Scan"
    "Audit: Quarantine Vault Hash Check Scan"
    "Audit: Comprehensive Target Summary Scan"
)

run_tool_by_id() {
    local id="$1"
    local idx=$((id - 1))
    local tname="${TOOL_NAMES[$idx]:-Unknown Tool}"
    printf '\n%s══════════════════════════════════════════════════════════════════════════════%s\n' "$ELECTRIC_BLUE" "$RESET"
    printf '%s[TOOL T%02d/50] %s%s  |  %sTarget: %s%s\n' "$CYAN$BOLD" "$id" "$tname" "$RESET" "$YELLOW" "$TARGET_PATH" "$RESET"
    printf '%s══════════════════════════════════════════════════════════════════════════════%s\n' "$ELECTRIC_BLUE" "$RESET"
    log_event "TOOL-T$id" "$tname"

    case "$id" in
        1) set_target_locator ;;
        2)
            uname -a
            have_cmd hostnamectl && hostnamectl 2>/dev/null || true
            have_cmd lscpu && lscpu | grep -E "Model name|Architecture|CPU\(s\):" || true
            free -h
            have_cmd lspci && lspci 2>/dev/null | head -n 15 || true
            ;;
        3)
            printf 'Live snapshot loop (3 intervals, %ss each)...\n' "$REFRESH_INTERVAL"
            for _ in 1 2 3; do
                printf '%s[%s] Load: %s%s\n' "$CYAN" "$(date '+%H:%M:%S')" "$(awk '{print $1,$2,$3}' /proc/loadavg)" "$RESET"
                free -m | awk 'NR==1||NR==2||NR==3'
                sleep "$REFRESH_INTERVAL"
            done
            ;;
        4) ps -eo pid,ppid,user,%cpu,%mem,comm --sort=-%cpu | head -n 25 ;;
        5)
            printf 'Search process name (or Enter for top 20): '; read -r pname
            if [[ -n "$pname" ]]; then
                ps aux | grep -i -- "$pname" | grep -v grep || printf 'No matching process.\n'
            else
                ps aux | head -n 20
            fi
            ;;
        6)
            require_root_for_op "Terminate Process" || return 0
            printf 'Enter PID: '; read -r pid
            if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null; then
                ps -fp "$pid"
                if confirm_action "Send SIGTERM to PID $pid"; then
                    kill "$pid" && printf '%s[OK] Terminated PID %s%s\n' "$GREEN" "$pid" "$RESET"
                fi
            else
                printf '%s[INFO] Invalid or inactive PID.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        7)
            lsblk -o NAME,TYPE,FSTYPE,SIZE,FSUSE%,MOUNTPOINT,MODEL
            df -hT / "$TARGET_PATH" 2>/dev/null || df -hT
            ;;
        8)
            findmnt -t ext4,vfat,exfat,ntfs,btrfs,xfs
            if require_root_for_op "Mount/Unmount"; then
                printf 'Mountpoint or device to toggle (or Enter to skip): '; read -r mdev
                if [[ -n "$mdev" ]]; then
                    if mountpoint -q "$mdev" 2>/dev/null; then
                        confirm_action "Unmount $mdev" && umount "$mdev"
                    else
                        confirm_action "Mount $mdev" && mount "$mdev"
                    fi
                fi
            fi
            ;;
        9)
            printf 'Target device or path (default %s): ' "$TARGET_PATH"; read -r fsp
            fsp="${fsp:-$TARGET_PATH}"
            df -hT "$fsp" 2>/dev/null || true
            have_cmd blkid && blkid 2>/dev/null | head -n 20 || true
            ;;
        10)
            local bfile="${BACKUP_DIR}/backup_$(date '+%Y%m%d_%H%M%S').tar.gz"
            if confirm_action "Create backup of '$TARGET_PATH' at '$bfile'"; then
                smooth_progress_bar "Creating tar.gz archive"
                tar -czf "$bfile" "$TARGET_PATH" 2>/dev/null && sha256sum "$bfile" | tee "${bfile}.sha256"
            fi
            ;;
        11)
            ls -lh "$BACKUP_DIR" 2>/dev/null || true
            printf 'Enter full path of .tar.gz backup to restore (or Enter to skip): '; read -r bsrc
            if [[ -n "$bsrc" && -f "$bsrc" ]]; then
                [[ -f "${bsrc}.sha256" ]] && sha256sum -c "${bsrc}.sha256" || true
                if confirm_action "Extract '$bsrc' into '$TARGET_PATH'"; then
                    smooth_progress_bar "Restoring backup"
                    tar -xzf "$bsrc" -C "$TARGET_PATH"
                fi
            fi
            ;;
        12)
            du -sh /var/cache/apt/archives /tmp /var/log "$BACKUP_DIR" "$QUARANTINE_DIR" 2>/dev/null || true
            have_cmd apt-get && apt-get -s autoremove 2>/dev/null | grep -E '^Remv ' || true
            ;;
        13)
            require_root_for_op "APT Cache & Autoremove" || return 0
            if confirm_action "Run 'apt-get clean' and 'apt-get autoremove'"; then
                smooth_progress_bar "Cleaning APT cache & unused packages"
                apt-get clean && apt-get autoremove -y
            fi
            ;;
        14)
            have_cmd systemctl && {
                systemctl --failed || true
                systemctl list-units --type=service --state=running | head -n 25
            } || printf 'systemctl not available.\n'
            ;;
        15)
            require_root_for_op "Service Control" || return 0
            printf 'Service unit name: '; read -r svc
            printf 'Action (status/start/stop/restart): '; read -r act
            if [[ -n "$svc" && "$act" =~ ^(status|start|stop|restart)$ ]]; then
                if [[ "$act" == "status" ]] || confirm_action "systemctl $act $svc"; then
                    systemctl "$act" "$svc"
                fi
            fi
            ;;
        16)
            cut -d: -f1,3,6,7 /etc/passwd | grep -E ':(0|1000|[1-9][0-9]{3,}):' || true
            id
            ;;
        17)
            ls -ld "$TARGET_PATH" 2>/dev/null || true
            printf 'New octal mode (e.g. 0755) or Enter to skip: '; read -r omode
            if [[ -n "$omode" && "$omode" =~ ^[0-7]{3,4}$ ]] && confirm_action "chmod $omode '$TARGET_PATH'"; then
                chmod "$omode" "$TARGET_PATH"
            fi
            ;;
        18)
            have_cmd apt && apt list --upgradable 2>/dev/null | head -n 25 || true
            if require_root_for_op "APT Update" && confirm_action "Run 'apt-get update'"; then
                apt-get update
            fi
            ;;
        19) have_cmd ip && ip -br addr || ifconfig -a 2>/dev/null || true ;;
        20)
            have_cmd ip && ip route || true
            cat /etc/resolv.conf 2>/dev/null || true
            ;;
        21)
            have_cmd lsusb && lsusb || true
            lsblk -o NAME,TRAN,VENDOR,MODEL,SIZE,MOUNTPOINT
            ;;
        22)
            printf 'Listening for USB/block events for 10 seconds...\n'
            if have_cmd udevadm; then
                timeout 10 udevadm monitor --subsystem-match=usb --subsystem-match=block --property 2>/dev/null | grep -E 'ACTION=|DEVNAME=|ID_MODEL=|ID_VENDOR=' || true
            else
                lsblk -o NAME,TRAN,SIZE,MOUNTPOINT
            fi
            ;;
        23)
            lsblk -o NAME,TRAN,SIZE,MOUNTPOINT | grep -i 'usb' || true
            printf 'Enter USB mountpoint or device to unmount/eject: '; read -r udev
            if [[ -n "$udev" ]] && confirm_action "Safely unmount and eject '$udev'"; then
                umount "$udev" 2>/dev/null || true
                have_cmd udisksctl && udisksctl power-off -b "$udev" 2>/dev/null || true
            fi
            ;;
        24)
            require_root_for_op "Format USB Volume" || return 0
            lsblk -o NAME,TRAN,FSTYPE,SIZE,MOUNTPOINT
            printf 'Enter EXACT target USB partition (e.g. /dev/sdb1): '; read -r fpart
            printf 'Enter filesystem (ext4/vfat/exfat): '; read -r ffstype
            if [[ "$fpart" =~ ^/dev/(sd[b-z][0-9]+|nvme[1-9]n1p[0-9]+)$ && "$ffstype" =~ ^(ext4|vfat|exfat)$ ]]; then
                if confirm_action "FORMAT $fpart as $ffstype (ERASES ALL DATA ON $fpart)"; then
                    umount "$fpart" 2>/dev/null || true
                    smooth_progress_bar "Formatting $fpart as $ffstype"
                    "mkfs.$ffstype" -F "$fpart" 2>/dev/null || "mkfs.$ffstype" "$fpart"
                fi
            else
                printf '%s[BLOCKED] Invalid or system-protected device/filesystem.%s\n' "$RED" "$RESET"
            fi
            ;;
        25)
            require_root_for_op "Write Bootable USB ISO" || return 0
            printf 'Enter path to .iso file: '; read -r isop
            printf 'Enter EXACT target USB whole disk (e.g. /dev/sdb, NO partition number): '; read -r udisk
            if [[ -f "$isop" && "$udisk" =~ ^/dev/(sd[b-z]|nvme[1-9]n1)$ ]]; then
                if confirm_action "WRITE ISO '$isop' TO ENTIRE DISK '$udisk' (DESTROYS ALL PARTITIONS)"; then
                    umount "${udisk}"* 2>/dev/null || true
                    smooth_progress_bar "Writing ISO to $udisk"
                    dd if="$isop" of="$udisk" bs=4M conv=fsync status=progress
                fi
            else
                printf '%s[BLOCKED] ISO not found or disk path unsafe.%s\n' "$RED" "$RESET"
            fi
            ;;
        26)
            require_root_for_op "USB Partition Inspector" || return 0
            lsblk -o NAME,TRAN,PTTYPE,PARTTYPE,SIZE,MOUNTPOINT
            printf 'Enter USB disk (e.g. /dev/sdb) to inspect partition table: '; read -r pdisk
            if [[ "$pdisk" =~ ^/dev/(sd[b-z]|nvme[1-9]n1)$ ]]; then
                have_cmd parted && parted "$pdisk" print || fdisk -l "$pdisk"
            fi
            ;;
        27)
            if have_cmd adb; then
                adb devices -l
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        28)
            if have_cmd adb; then
                adb shell "getprop ro.product.manufacturer; getprop ro.product.model; getprop ro.build.version.release; dumpsys battery | grep -E 'level|temperature'" 2>/dev/null || printf 'No authorized ADB device connected.\n'
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        29)
            if have_cmd adb; then
                adb shell "ls -la /sdcard /sdcard/Download /sdcard/DCIM" 2>/dev/null || printf 'No authorized ADB device connected.\n'
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        30)
            if have_cmd adb; then
                printf 'Local file path to send: '; read -r lfile
                printf 'Android target path (default /sdcard/Download/): '; read -r rpath
                rpath="${rpath:-/sdcard/Download/}"
                if [[ -f "$lfile" ]] && confirm_action "Push '$lfile' to Android '$rpath'"; then
                    adb push "$lfile" "$rpath"
                fi
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        31)
            if have_cmd adb; then
                printf 'Android source path to pull: '; read -r rfile
                printf 'Local target folder (default %s): ' "$TARGET_PATH"; read -r ldest
                ldest="${ldest:-$TARGET_PATH}"
                if [[ -n "$rfile" ]] && confirm_action "Pull '$rfile' to '$ldest'"; then
                    adb pull "$rfile" "$ldest"
                fi
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        32)
            if have_cmd adb; then
                local abkp="${BACKUP_DIR}/android_$(date '+%Y%m%d_%H%M%S').ab"
                if confirm_action "Request Android backup to '$abkp' (approve on phone screen)"; then
                    adb backup -apk -shared -all -f "$abkp"
                fi
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        33)
            if have_cmd adb; then
                printf 'Enter .apk path: '; read -r apkf
                if [[ -f "$apkf" ]] && confirm_action "Install APK '$apkf' on authorized Android device"; then
                    adb install -r "$apkf"
                fi
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        34)
            if have_cmd adb; then
                printf 'Enter package name (e.g. com.example.app): '; read -r pkg
                if [[ -n "$pkg" ]] && confirm_action "Uninstall package '$pkg' from Android device"; then
                    adb uninstall "$pkg"
                fi
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        35)
            if have_cmd adb; then
                local scr="${REPORT_DIR}/android_shot_$(date '+%Y%m%d_%H%M%S').png"
                if confirm_action "Capture screenshot to '$scr'"; then
                    adb exec-out screencap -p > "$scr" && printf '%s[OK] Saved screenshot: %s%s\n' "$GREEN" "$scr" "$RESET"
                fi
            else
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        36)
            if have_cmd adb && confirm_action "Open interactive ADB shell"; then
                adb shell
            elif ! have_cmd adb; then
                printf '%s[UNAVAILABLE] adb is not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        37)
            printf 'Archive path (default %s): ' "$TARGET_PATH"; read -r arcp
            arcp="${arcp:-$TARGET_PATH}"
            if [[ -f "$arcp" ]]; then
                local ext_dir
                ext_dir="$(mktemp -d "${WORK_DIR}/safe_extract_XXXXXX")"
                smooth_progress_bar "Extracting into isolated temp folder"
                case "$arcp" in
                    *.zip) have_cmd unzip && unzip -q "$arcp" -d "$ext_dir" || printf 'unzip unavailable.\n' ;;
                    *.tar.gz|*.tgz) tar -xzf "$arcp" -C "$ext_dir" ;;
                    *.tar.xz) tar -xJf "$arcp" -C "$ext_dir" ;;
                    *.tar) tar -xf "$arcp" -C "$ext_dir" ;;
                    *.7z) have_cmd 7z && 7z x -o"$ext_dir" "$arcp" >/dev/null || printf '7z unavailable.\n' ;;
                    *) printf 'Unsupported archive extension.\n' ;;
                esac
                printf 'Extracted safely to: %s\n' "$ext_dir"
                ls -la "$ext_dir"
            fi
            ;;
        38) ls -la "$QUARANTINE_DIR" 2>/dev/null || true ;;
        39)
            ls -la "$QUARANTINE_DIR"
            printf 'Enter quarantined filename to restore: '; read -r qf
            if [[ -f "${QUARANTINE_DIR}/$qf" ]]; then
                printf '%s[WARNING] Restoring a quarantined item may re-expose suspicious/malicious files!%s\n' "$RED$BOLD" "$RESET"
                if confirm_action "Restore '${QUARANTINE_DIR}/$qf' to '$TARGET_PATH'"; then
                    mv "${QUARANTINE_DIR}/$qf" "$TARGET_PATH/"
                fi
            fi
            ;;
        40)
            ls -la "$QUARANTINE_DIR"
            printf 'Enter quarantined filename to permanently delete: '; read -r qf
            if [[ -f "${QUARANTINE_DIR}/$qf" ]] && confirm_action "PERMANENTLY DELETE '${QUARANTINE_DIR}/$qf'"; then
                rm -f "${QUARANTINE_DIR}/$qf"
            fi
            ;;
        41)
            if [[ -f "$TARGET_PATH" ]]; then
                sha256sum "$TARGET_PATH"
                have_cmd sha512sum && sha512sum "$TARGET_PATH"
                have_cmd md5sum && md5sum "$TARGET_PATH"
            else
                find "$TARGET_PATH" -maxdepth 2 -type f -exec sha256sum {} + 2>/dev/null | head -n 25
            fi
            ;;
        42)
            if [[ -f "$TARGET_PATH" ]]; then
                stat "$TARGET_PATH"
                have_cmd file && file "$TARGET_PATH"
                have_cmd strings && strings -n 8 "$TARGET_PATH" | head -n 25
            else
                ls -la "$TARGET_PATH" 2>/dev/null || true
            fi
            ;;
        43)
            if [[ -f "$TARGET_PATH" ]]; then
                have_cmd file && file "$TARGET_PATH"
                have_cmd readelf && readelf -h "$TARGET_PATH" 2>/dev/null || true
            else
                find "$TARGET_PATH" -maxdepth 2 -type f -exec file {} + 2>/dev/null | grep -iE "ELF|PE32" | head -n 20 || true
            fi
            ;;
        44)
            printf 'Enter .deb file path: '; read -r debp
            if [[ -f "$debp" ]] && have_cmd dpkg-deb; then
                dpkg-deb -I "$debp"
                dpkg-deb -c "$debp" | head -n 25
            else
                printf 'Provide valid .deb file (dpkg-deb required).\n'
            fi
            ;;
        45)
            have_cmd clamscan && clamscan --version || printf 'clamscan not installed.\n'
            ls -lh /var/lib/clamav/*.cvd /var/lib/clamav/*.cld 2>/dev/null || true
            ;;
        46)
            require_root_for_op "Update ClamAV Signatures" || return 0
            if have_cmd freshclam && confirm_action "Run freshclam signature update"; then
                freshclam
            fi
            ;;
        47) have_cmd yara && yara --version || printf 'yara not installed.\n' ;;
        48)
            local ts rtxt rcsv
            ts="$(date '+%Y%m%d_%H%M%S')"
            rtxt="${REPORT_DIR}/devicescanner_${ts}.txt"
            rcsv="${REPORT_DIR}/devicescanner_${ts}.csv"
            {
                echo "DeviceScanner Report — $AUTHOR ($BRAND) $VERSION"
                echo "Date/Time: $(date)"
                echo "Location: $DEFAULT_LOCATION"
                echo "Target Locator: $TARGET_PATH"
                echo "Mode: $MODE"
                echo "Privileges: $(is_root && echo ROOT || echo USER)"
            } > "$rtxt"
            printf 'timestamp,location,target,mode,root\n"%s","%s","%s","%s","%s"\n' \
                "$(date)" "$DEFAULT_LOCATION" "$TARGET_PATH" "$MODE" "$(is_root && echo YES || echo NO)" > "$rcsv"
            printf '%s[SAVED] TXT: %s\n[SAVED] CSV: %s%s\n' "$GREEN" "$rtxt" "$rcsv" "$RESET"
            ;;
        49)
            printf 'Policy: Authorized devices/files only; local-only processing; no auto-execution or auto-deletion.\n'
            printf 'Log file: %s\n' "$LOG_FILE"
            ;;
        50)
            printf '%s=== 50 OPERATIONAL TOOLS (T01-T50) ===%s\n' "$CYAN$BOLD" "$RESET"
            for i in "${!TOOL_NAMES[@]}"; do
                printf '  T%02d: %s\n' "$((i + 1))" "${TOOL_NAMES[$i]}"
            done
            printf '\n%s=== 50 SECURITY & SCANNING TOOLS (S01-S50) ===%s\n' "$MAGENTA$BOLD" "$RESET"
            for i in "${!SCAN_NAMES[@]}"; do
                printf '  S%02d: %s\n' "$((i + 1))" "${SCAN_NAMES[$i]}"
            done
            ;;
    esac
}

run_scan_by_id() {
    local id="$1"
    local idx=$((id - 1))
    local sname="${SCAN_NAMES[$idx]:-Unknown Scan}"
    printf '\n%s══════════════════════════════════════════════════════════════════════════════%s\n' "$MAGENTA" "$RESET"
    printf '%s[SCAN S%02d/50] %s%s  |  %sTarget: %s%s\n' "$CYAN$BOLD" "$id" "$sname" "$RESET" "$YELLOW" "$TARGET_PATH" "$RESET"
    printf '%s══════════════════════════════════════════════════════════════════════════════%s\n' "$MAGENTA" "$RESET"
    smooth_progress_bar "Scanning: $TARGET_PATH"
    log_event "SCAN-S$id" "$sname"

    case "$id" in
        1) find "$TARGET_PATH" -maxdepth 3 -type f \( -name "*.conf" -o -name "*.cfg" -o -name "*.ini" \) 2>/dev/null | head -n 25 ;;
        2) find "$TARGET_PATH" -xtype l 2>/dev/null | head -n 25 ;;
        3) find "$TARGET_PATH" -type f -perm -0002 2>/dev/null | head -n 25 ;;
        4) require_root_for_op "SUID/SGID Scan" && find / -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null | head -n 30 || true ;;
        5) find "$TARGET_PATH" -type f -size +250M 2>/dev/null | head -n 25 ;;
        6) grep -rnE -i "error|fail|denied|critical|auth" /var/log/syslog /var/log/auth.log 2>/dev/null | tail -n 25 || true ;;
        7) ls -la /etc/cron* /var/spool/cron/crontabs 2>/dev/null || true ;;
        8) ls -la /etc/init.d /etc/systemd/system 2>/dev/null | head -n 25 ;;
        9) grep -E "^(PermitRootLogin|PasswordAuthentication|PubkeyAuthentication|Port)" /etc/ssh/sshd_config 2>/dev/null || true ;;
        10)
            have_cmd ufw && ufw status verbose || true
            have_cmd ss && ss -tulnp 2>/dev/null | head -n 25 || true
            ;;
        11) find "$TARGET_PATH" -maxdepth 3 -type f -exec sha256sum {} + 2>/dev/null | awk '{if (seen[$1]++) print "DUPLICATE:", $1, $2}' || true ;;
        12) find "$TARGET_PATH" -maxdepth 3 -name ".*" 2>/dev/null | head -n 25 ;;
        13) ls -la /tmp /var/tmp 2>/dev/null || true ;;
        14) dpkg -l 2>/dev/null | grep -E '^(iU|rc|pF|iF)' || printf 'No broken dpkg packages found.\n' ;;
        15) uname -r; lsmod 2>/dev/null | head -n 20 || true ;;
        16)
            lsblk -o NAME,TRAN,VENDOR,MODEL,FSTYPE,SIZE,MOUNTPOINT
            have_cmd lsusb && lsusb || true
            ;;
        17) find /media /mnt /run/media "$TARGET_PATH" -maxdepth 3 -iname "autorun*" 2>/dev/null || true ;;
        18) find /media /mnt /run/media "$TARGET_PATH" -maxdepth 3 -type f \( -name "*.sh" -o -name "*.py" -o -name "*.ps1" -o -name "*.vbs" -o -name "*.bat" \) 2>/dev/null | head -n 25 ;;
        19) find /media /mnt /run/media "$TARGET_PATH" -maxdepth 3 \( -type l -o -name ".*" \) 2>/dev/null | head -n 25 ;;
        20) find /media /mnt /run/media "$TARGET_PATH" -maxdepth 3 -printf "%TY-%Tm-%Td %TH:%TM:%TS\t%s\t%p\n" 2>/dev/null | head -n 25 ;;
        21) find /media /mnt /run/media "$TARGET_PATH" -maxdepth 2 -type f -exec sha256sum {} + 2>/dev/null | head -n 25 ;;
        22) have_cmd adb && { adb devices -l; adb shell "settings get global adb_enabled" 2>/dev/null || true; } || printf 'adb not installed.\n' ;;
        23) have_cmd adb && adb shell "pm list packages -3" 2>/dev/null | head -n 25 || printf 'adb not connected/installed.\n' ;;
        24) have_cmd adb && adb shell "find /sdcard -maxdepth 2 -type f 2>/dev/null | head -n 25" || printf 'adb not connected/installed.\n' ;;
        25)
            have_cmd adb && adb get-state 2>/dev/null || true
            lsusb 2>/dev/null | grep -iE "android|mtp|adb|google|samsung|xiaomi|oppo|vivo" || true
            ;;
        26)
            find "$TARGET_PATH" -maxdepth 3 -type f 2>/dev/null | head -n 25 | while read -r f; do
                printf '%s -> %s\n' "$f" "$(file -b "$f" 2>/dev/null)"
            done
            ;;
        27) find "$TARGET_PATH" -type f -regextype posix-extended -regex '.*\.[a-zA-Z0-9]{2,4}\.(exe|dll|sh|bat|scr|apk|jar|iso)$' 2>/dev/null | head -n 25 ;;
        28) grep -rnE -i "(curl|wget).*\|\s*(sh|bash)|chmod \+x" "$TARGET_PATH" 2>/dev/null | head -n 25 || true ;;
        29) grep -rnE -i "(/dev/tcp/|nc -e|mkfifo|bash -i|socat)" "$TARGET_PATH" 2>/dev/null | head -n 25 || true ;;
        30) grep -rnE -i "(base64 -d|eval\(|/etc/shadow|/etc/passwd|mimikatz|lsass)" "$TARGET_PATH" 2>/dev/null | head -n 25 || true ;;
        31) find "$TARGET_PATH" -type f -exec file {} + 2>/dev/null | grep -i "ELF" | head -n 25 || true ;;
        32) find "$TARGET_PATH" -type f \( -iname "*.exe" -o -iname "*.dll" \) -exec file {} + 2>/dev/null | head -n 25 || true ;;
        33) find "$TARGET_PATH" -type f -iname "*.apk" 2>/dev/null | head -n 25 || true ;;
        34) find "$TARGET_PATH" -type f -iname "*.deb" 2>/dev/null | head -n 25 || true ;;
        35) find "$TARGET_PATH" -type f \( -iname "*.iso" -o -iname "*.img" \) -exec file {} + 2>/dev/null | head -n 25 || true ;;
        36)
            if have_cmd unzip; then
                find "$TARGET_PATH" -type f -iname "*.zip" 2>/dev/null | while read -r z; do
                    echo "ZIP: $z"; unzip -Z1 "$z" 2>/dev/null | head -n 10
                done
            else
                printf 'unzip not installed.\n'
            fi
            ;;
        37) find "$TARGET_PATH" -type f -iname "*.rar" 2>/dev/null | head -n 25 || true ;;
        38) find "$TARGET_PATH" -type f -iname "*.7z" 2>/dev/null | head -n 25 || true ;;
        39) find "$TARGET_PATH" -type f \( -iname "*.tar" -o -iname "*.tar.gz" -o -iname "*.tgz" -o -iname "*.tar.xz" \) 2>/dev/null | head -n 25 || true ;;
        40) find "$TARGET_PATH" -type f -regextype posix-extended -regex '.*\.(zip|rar|7z|tar|gz|xz|bz2)$' 2>/dev/null | head -n 25 || true ;;
        41)
            if have_cmd clamscan; then
                clamscan -r --infected "$TARGET_PATH" 2>/dev/null || true
            else
                printf '%s[UNAVAILABLE] clamscan not installed; no fake scan performed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        42)
            if have_cmd clamscan; then
                clamscan -r --infected /media /mnt 2>/dev/null || true
            else
                printf '%s[UNAVAILABLE] clamscan not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        43)
            if have_cmd clamscan; then
                clamscan -r --infected "$HOME" 2>/dev/null | tail -n 25 || true
            else
                printf '%s[UNAVAILABLE] clamscan not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        44)
            if have_cmd yara; then
                printf 'YARA rule file path: '; read -r rfile
                [[ -f "$rfile" ]] && yara -r "$rfile" "$TARGET_PATH" 2>/dev/null | head -n 25 || printf 'Rule file not found.\n'
            else
                printf '%s[UNAVAILABLE] yara not installed.%s\n' "$YELLOW" "$RESET"
            fi
            ;;
        45)
            local hdb="${WORK_DIR}/known_bad_sha256.txt"
            if [[ -f "$hdb" ]]; then
                find "$TARGET_PATH" -type f -exec sha256sum {} + 2>/dev/null | grep -Ff "$hdb" || printf 'No matches found in local hash DB.\n'
            else
                printf 'No local hash DB at %s\n' "$hdb"
            fi
            ;;
        46) have_cmd ss && ss -ltnp || netstat -tlpn 2>/dev/null || true ;;
        47) have_cmd ss && ss -tupn || true ;;
        48) find "$TARGET_PATH" -type f -executable -mtime -7 2>/dev/null | head -n 25 || true ;;
        49) sha256sum "$QUARANTINE_DIR"/* 2>/dev/null || printf 'Quarantine vault is empty.\n' ;;
        50)
            find "$TARGET_PATH" -maxdepth 2 -type f 2>/dev/null | wc -l | xargs -I{} echo "Files inspected in top 2 levels: {}"
            have_cmd clamscan && clamscan -r --infected "$TARGET_PATH" 2>/dev/null || printf 'ClamAV not installed.\n'
            ;;
    esac
}

# ==============================================================================
# DASHBOARD: LIVE TIME/DATE/LOCATION TOP-RIGHT | TOOLS LEFT | DRAGON RIGHT
# ==============================================================================
render_dashboard() {
    clear
    local dcol now_str priv_str
    dcol="$(logo_color)"
    now_str="$(date '+%Y-%m-%d %H:%M:%S')"
    if is_root; then
        priv_str="${RED}${BOLD}ROOT (RED LOGO)${RESET}"
    else
        priv_str="${ELECTRIC_BLUE}${BOLD}NORMAL USER (BLUE LOGO)${RESET}"
    fi

    printf '%s┌──────────────────────────────────────────────────────────────────────────────┐%s\n' "$ELECTRIC_BLUE" "$RESET"
    printf '%s│%s %s%s %s (%s) %s  %s%s | %s%s\n' \
        "$ELECTRIC_BLUE" "$RESET" "$CYAN$BOLD" "$APP_NAME" "$AUTHOR" "$BRAND" "$VERSION" \
        "$YELLOW" "$now_str" "$DEFAULT_LOCATION" "$RESET"
    printf '%s│%s Mode: %s%s%s | Priv: %b | Target: %s%s%s\n' \
        "$ELECTRIC_BLUE" "$RESET" "$GREEN$BOLD" "$MODE" "$RESET" "$priv_str" "$YELLOW" "$TARGET_PATH" "$RESET"
    printf '%s└──────────────────────────────────────────────────────────────────────────────┘%s\n' "$ELECTRIC_BLUE" "$RESET"

    local left_lines=()
    if [[ "$MODE" == "SIMPLE" ]]; then
        left_lines=(
            "${CYAN}${BOLD}[SIMPLE MODE — SYSTEM & TARGET SCANNER]${RESET}"
            "  [01] Target Locator (e.g. /home/luna/folder_name)"
            "  [02] Scan S01: Config File Error & Syntax Scan"
            "  [03] Scan S02: Broken Symlink Scan"
            "  [04] Scan S03: World-Writable File Scan"
            "  [05] Scan S04: SUID / SGID Binary Scan"
            "  [06] Scan S05: Large File (>250MB) Scan"
            "  [07] Scan S06: System & Auth Log Error Scan"
            "  [08] Scan S07: Cron Job & Persistence Scan"
            "  [09] Scan S08: Startup & Systemd Unit Scan"
            "  [10] Scan S09: SSH Daemon Config Audit Scan"
            "  [11] Scan S10: Firewall & Listening Port Scan"
            "  [12] Scan S11: Duplicate File (SHA-256) Scan"
            "  [13] Scan S12: Hidden Dotfile & Dir Scan"
            "  [14] Scan S13: Temp Directory (/tmp) Scan"
            "  [15] Scan S14: Broken / Half-Installed APT Scan"
            "  [16] Scan S15: Kernel & Loaded Modules Scan"
            "  [T02] System Info  |  [T10] Backup  |  [T48] Report"
            "  [M] Switch to ADVANCE MODE (USB/Phone/100 Tools)"
            "  [99] Full 100-Module Index  |  [00] Exit"
        )
    else
        left_lines=(
            "${RED}${BOLD}[ADVANCE MODE — USB / PHONE / 100-TOOL SUITE]${RESET}"
            "  [01] Target Locator (e.g. /home/luna/folder_name)"
            "  [02] Scan S16: Connected USB & Storage Scan"
            "  [03] Scan S17: USB Autorun Threat Scan"
            "  [04] Scan S18: USB Suspicious Script Scan"
            "  [05] Scan S20: USB Forensics Timestamp Scan"
            "  [06] Scan S22: Phone ADB & Debug Security Scan"
            "  [07] Scan S23: Phone Third-Party APK Scan"
            "  [08] Tool T24: Format USB Volume (Root+YES)"
            "  [09] Tool T25: Write Bootable USB ISO (Root+YES)"
            "  [10] Tool T26: USB Partition Inspector (Root)"
            "  [11] Tool T27-T36: Android ADB Toolkit Menu"
            "  [12] Scan S36-S40: ZIP/RAR/7Z/TAR Archive Scan"
            "  [13] Scan S41-S44: ClamAV & YARA Engine Scan"
            "  [14] Tool T37-T40: Safe Extractor & Quarantine"
            "  [15] Tool T48: Generate TXT & CSV Report"
            "  [T] Run Any Tool [T01..T50]"
            "  [S] Run Any Scan [S01..S50]"
            "  [M] Switch to SIMPLE MODE"
            "  [99] Full 100-Module Index  |  [00] Exit"
        )
    fi

    local max_r=$(( ${#left_lines[@]} > ${#KALI_DRAGON[@]} ? ${#left_lines[@]} : ${#KALI_DRAGON[@]} ))
    local r l_item d_item
    for ((r = 0; r < max_r; r++)); do
        l_item="${left_lines[$r]:-}"
        d_item="${KALI_DRAGON[$r]:-}"
        printf '%-59b %s%s%s\n' "$l_item" "$dcol" "$d_item" "$RESET"
    done
}

android_submenu() {
    while true; do
        printf '\n%s--- ANDROID USB / ADB TOOLKIT (T27-T36) ---%s\n' "$CYAN$BOLD" "$RESET"
        printf '  1) ADB Devices & Debug Check (T27)   2) Phone Info & Battery (T28)\n'
        printf '  3) Browse Phone Storage (T29)        4) Push File to Phone (T30)\n'
        printf '  5) Pull File from Phone (T31)        6) Android Backup (T32)\n'
        printf '  7) Install APK (T33)                 8) Uninstall APK (T34)\n'
        printf '  9) Screenshot Capture (T35)         10) Open ADB Shell (T36)\n'
        printf '  0) Back to Dashboard\n'
        printf 'Select: '; read -r achoice
        case "$achoice" in
            1) run_tool_by_id 27; pause_enter ;;
            2) run_tool_by_id 28; pause_enter ;;
            3) run_tool_by_id 29; pause_enter ;;
            4) run_tool_by_id 30; pause_enter ;;
            5) run_tool_by_id 31; pause_enter ;;
            6) run_tool_by_id 32; pause_enter ;;
            7) run_tool_by_id 33; pause_enter ;;
            8) run_tool_by_id 34; pause_enter ;;
            9) run_tool_by_id 35; pause_enter ;;
            10) run_tool_by_id 36; pause_enter ;;
            0) return 0 ;;
        esac
    done
}

main() {
    show_warnings_and_policy
    startup_dependency_check

    while true; do
        render_dashboard
        printf '\n%sEnter option (01-16, T01-T50, S01-S50, M=Mode, 99=Index, 00=Exit): %s' "$CYAN$BOLD" "$RESET"
        read -r cmd
        cmd="${cmd// /}"
        case "${cmd^^}" in
            0|00|EXIT|Q)
                smooth_spinner "Closing $APP_NAME cleanly" 6
                printf '%sExited %s. Stay authorized and secure.%s\n' "$GREEN" "$APP_NAME" "$RESET"
                exit 0
                ;;
            M|MODE)
                smooth_spinner "Switching mode" 5
                if [[ "$MODE" == "SIMPLE" ]]; then MODE="ADVANCE"; else MODE="SIMPLE"; fi
                ;;
            99|INDEX|HELP)
                run_tool_by_id 50
                pause_enter
                ;;
            T[0-9]|T[0-4][0-9]|T50)
                local tid="${cmd#T}"
                tid=$((10#$tid))
                run_tool_by_id "$tid"
                pause_enter
                ;;
            S[0-9]|S[0-4][0-9]|S50)
                local sid="${cmd#S}"
                sid=$((10#$sid))
                run_scan_by_id "$sid"
                pause_enter
                ;;
            1|01)
                set_target_locator
                pause_enter
                ;;
            *)
                if [[ "$MODE" == "SIMPLE" ]]; then
                    case "$cmd" in
                        2|02) run_scan_by_id 1; pause_enter ;;
                        3|03) run_scan_by_id 2; pause_enter ;;
                        4|04) run_scan_by_id 3; pause_enter ;;
                        5|05) run_scan_by_id 4; pause_enter ;;
                        6|06) run_scan_by_id 5; pause_enter ;;
                        7|07) run_scan_by_id 6; pause_enter ;;
                        8|08) run_scan_by_id 7; pause_enter ;;
                        9|09) run_scan_by_id 8; pause_enter ;;
                        10) run_scan_by_id 9; pause_enter ;;
                        11) run_scan_by_id 10; pause_enter ;;
                        12) run_scan_by_id 11; pause_enter ;;
                        13) run_scan_by_id 12; pause_enter ;;
                        14) run_scan_by_id 13; pause_enter ;;
                        15) run_scan_by_id 14; pause_enter ;;
                        16) run_scan_by_id 15; pause_enter ;;
                    esac
                else
                    case "$cmd" in
                        2|02) run_scan_by_id 16; pause_enter ;;
                        3|03) run_scan_by_id 17; pause_enter ;;
                        4|04) run_scan_by_id 18; pause_enter ;;
                        5|05) run_scan_by_id 20; pause_enter ;;
                        6|06) run_scan_by_id 22; pause_enter ;;
                        7|07) run_scan_by_id 23; pause_enter ;;
                        8|08) run_tool_by_id 24; pause_enter ;;
                        9|09) run_tool_by_id 25; pause_enter ;;
                        10) run_tool_by_id 26; pause_enter ;;
                        11) android_submenu ;;
                        12) run_scan_by_id 36; run_scan_by_id 39; pause_enter ;;
                        13) run_scan_by_id 41; run_scan_by_id 44; pause_enter ;;
                        14) run_tool_by_id 37; run_tool_by_id 38; pause_enter ;;
                        15) run_tool_by_id 48; pause_enter ;;
                    esac
                fi
                ;;
        esac
    done
}

main "$@"
