#!/usr/bin/env bash
# DeviceScanner — The Shadow
# Authorized, consent-based device inventory and security diagnostics.
# Read-only by default. Remote file access requires explicit device authorization.

set -u
IFS=$'\n\t'
APP="DeviceScanner"
AUTHOR="The Shadow"
VERSION="1.0.0"
LOG_DIR="${HOME}/.devicescanner/logs"
REPORT_DIR="${HOME}/.devicescanner/reports"
mkdir -p "$LOG_DIR" "$REPORT_DIR"
LOG_FILE="$LOG_DIR/session-$(date +%Y%m%d-%H%M%S).log"
LOCATION_LABEL="${DEVICE_SCANNER_LOCATION:-Not configured (set DEVICE_SCANNER_LOCATION)}"

RED=$'\033[1;31m'; DIMRED=$'\033[0;31m'; WHITE=$'\033[1;37m'
GRAY=$'\033[0;90m'; YELLOW=$'\033[1;33m'; GREEN=$'\033[1;32m'
CYAN=$'\033[1;36m'; RESET=$'\033[0m'; BOLD=$'\033[1m'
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

log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG_FILE" >/dev/null; }
pause() { echo; read -r -p "Press Enter to continue..." _ || true; }
have() { command -v "$1" >/dev/null 2>&1; }
need() {
  if ! have "$1"; then
    printf '%sMissing dependency: %s%s\n' "$YELLOW" "$1" "$RESET"
    echo "Install it using your Kali package manager, then run DeviceScanner again."
    return 1
  fi
}
header() {
  clear 2>/dev/null || true
  local now today
  now="$(date '+%H:%M:%S')"; today="$(date '+%Y-%m-%d')"
  printf '%s┌──────────────────────────────────────────────────────────────────────────────────────────────┐%s\n' "$RED" "$RESET"
  printf '%s│%s %-27s %sDATE %s  TIME %s  LOCATION: %-24.24s %s│%s\n' "$RED" "$WHITE" "$APP — $AUTHOR" "$GRAY" "$today" "$now" "$LOCATION_LABEL" "$RED" "$RESET"
  printf '%s└──────────────────────────────────────────────────────────────────────────────────────────────┘%s\n' "$RED" "$RESET"
}
banner() {
  header
  printf '%sDEVICE & SECURITY TOOLKIT%s  v%s\n\n' "$RED" "$RESET" "$VERSION"
  printf '%s%-38s%s %sKALI DRAGON%s\n' "$WHITE" "TOOLS — LEFT" "$RESET" "$RED" "$RESET"
  local i
  for ((i=0; i<${#KALI_DRAGON[@]}; i++)); do
    case "$i" in
      0) printf '  [1] Device inventory       [2] USB / block devices       ';;
      1) printf '  [3] Android ADB             [4] Mounted filesystems       ';;
      2) printf '  [5] Network interfaces     [6] IP / routes                ';;
      3) printf '  [7] System overview        [8] Processes                  ';;
      4) printf '  [9] Disk usage             [10] Memory usage              ';;
      5) printf '  [11] USB event monitor     [12] Hardware summary           ';;
      6) printf '  [13] PCI devices           [14] USB details                ';;
      7) printf '  [15] Bluetooth devices     [16] Wi-Fi status               ';;
      8) printf '  [17] DNS configuration     [18] Listening services         ';;
      9) printf '  [19] Firewall status       [20] Kernel information         ';;
      10) printf '  [21] OS release            [22] Logged-in users             ';;
      11) printf '  [23] Recent system log     [24] Battery status             ';;
      12) printf '  [25] CPU information       [26] Temperature sensors        ';;
      13) printf '  [27] File permissions      [28] File hashes                ';;
      14) printf '  [29] Find large files      [30] Find recent files          ';;
      15) printf '  [31] Create report         [32] View session log           ';;
      16) printf '  [33] Check dependencies    [34] Check updates (APT)        ';;
      17) printf '  [35] Package info          [36] Service status             ';;
      18) printf '  [37] Disk SMART status     [38] Partition layout           ';;
      19) printf '  [39] Udev device list      [40] USB storage details        ';;
      20) printf '  [41] SSH client check      [42] SSH known hosts            ';;
    esac
    printf '%s%s%s\n' "$RED" "${KALI_DRAGON[$i]}" "$RESET"
  done
  printf '  [43] MTP support check     [44] ADB authorization\n'
  printf '  [45] Local hostname        [46] Local addresses\n'
  printf '  [47] Clock / timezone      [48] Environment summary\n'
  printf '  [49] Safe file copy        [50] Safe unmount helper\n\n'
  printf '%sSCANNING TOOLS — 50 READ-ONLY CHECKS%s\n' "$RED" "$RESET"
  printf '  [51] USB device scan       [52] Block device scan\n'
  printf '  [53] Android device scan   [54] MTP mount scan\n'
  printf '  [55] Network reachability  [56] Local ARP neighbors\n'
  printf '  [57] DNS lookup            [58] TLS certificate check\n'
  printf '  [59] HTTP headers          [60] Open local ports\n'
  printf '  [61] Listening TCP scan    [62] Listening UDP scan\n'
  printf '  [63] Firewall rule review  [64] SUID file audit\n'
  printf '  [65] World-writable audit  [66] SSH config audit\n'
  printf '  [67] Weak file mode audit  [68] Hidden file inventory\n'
  printf '  [69] Executable inventory  [70] Script file inventory\n'
  printf '  [71] Hash a directory      [72] Duplicate hash finder\n'
  printf '  [73] Suspicious extensions [74] Large file audit\n'
  printf '  [75] Recent file audit     [76] ClamAV scan (if installed)\n'
  printf '  [77] Rootkit check         [78] Lynis audit\n'
  printf '  [79] APT updates           [80] Failed services\n'
  printf '  [81] Kernel modules        [82] Loaded USB modules\n'
  printf '  [83] USB sysfs             [84] Device permissions\n'
  printf '  [85] Mount options         [86] Disk health overview\n'
  printf '  [87] Memory pressure       [88] CPU load\n'
  printf '  [89] Login history         [90] Failed login review\n'
  printf '  [91] Cron inventory        [92] Startup services\n'
  printf '  [93] SSH key permissions   [94] Local DNS resolver\n'
  printf '  [95] Network routes        [96] IPv6 status\n'
  printf '  [97] Wi-Fi information     [98] Device report\n'
  printf '  [99] Export report         [100] Full safe audit\n'
  printf '  [0] Exit\n\n'
  printf '%sPOLICY: Authorized devices only • No stealth access • No credential theft\n' "$YELLOW"
  printf 'PRIVACY: Logs stay local • No uploads • Location label is manually configured%s\n' "$RESET"
}

show() { "$@" 2>&1 | tee -a "$LOG_FILE"; }
target_prompt() {
  local t
  read -r -p "Enter host/IP you own or have permission to assess: " t
  [[ -n "$t" ]] || { echo "No target entered."; return 1; }
  TARGET="$t"
}
choose_path() {
  local p
  read -r -p "Enter a path you are authorized to inspect: " p
  [[ -e "$p" ]] || { echo "Path does not exist."; return 1; }
  PATH_ARG="$p"
}
device_inventory() { show lsusb; show lsblk -o NAME,TYPE,SIZE,FSTYPE,LABEL,MOUNTPOINTS,MODEL; }
usb_scan() { need lsusb || return; show lsusb -t; show lsusb -v 2>/dev/null | grep -E '(^Bus |iManufacturer|iProduct|idVendor|idProduct)' | head -100; }
adb_devices() { need adb || return; echo "ADB only lists devices that have enabled USB debugging and authorized this computer."; show adb devices -l; }
mtp_scan() { echo "MTP access requires the phone to be unlocked and file-transfer permission selected."; if have gio; then show gio mount -li; else echo "Install/use GVFS MTP support if needed."; fi; }
network_scan() { need ip || return; show ip -brief address; show ip route; }
dns_lookup() { target_prompt || return; need getent || return; show getent ahosts "$TARGET"; }
tls_check() { target_prompt || return; need timeout || return; need openssl || return; echo "Checking TLS on $TARGET:443"; show timeout 8 openssl s_client -connect "${TARGET}:443" -servername "$TARGET" </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates; }
http_headers() { target_prompt || return; need curl || return; show curl -I --max-time 8 "https://${TARGET}"; }
local_ports() { show ss -lntup; }
tcp_scan_local() { show ss -lnt; }
udp_scan_local() { show ss -lnu; }
firewall_status() { if have ufw; then show ufw status verbose; elif have nft; then show nft list ruleset; elif have iptables; then show iptables -S; else echo "No supported firewall command found."; fi; }
suid_audit() { echo "Reviewing standard local executable metadata (may take time)."; show find /usr /bin /sbin -xdev -type f -perm -4000 -printf '%m %u:%g %p\n' 2>/dev/null; }
writable_audit() { show find "$HOME" -xdev -type f -perm -0002 -printf '%m %p\n' 2>/dev/null | head -200; }
ssh_audit() { if [[ -f /etc/ssh/sshd_config ]]; then show grep -nE '^(PermitRootLogin|PasswordAuthentication|PubkeyAuthentication|AllowUsers|AllowGroups)' /etc/ssh/sshd_config; else echo "OpenSSH server config not found."; fi; }
weak_mode_audit() { choose_path || return; show find "$PATH_ARG" -xdev -type f \( -perm -0002 -o -perm -0020 \) -printf '%m %u:%g %p\n' 2>/dev/null | head -300; }
hidden_inventory() { choose_path || return; show find "$PATH_ARG" -xdev -name '.*' -print 2>/dev/null | head -300; }
executable_inventory() { choose_path || return; show find "$PATH_ARG" -xdev -type f -executable -printf '%m %u:%g %p\n' 2>/dev/null | head -300; }
script_inventory() { choose_path || return; show find "$PATH_ARG" -xdev -type f \( -iname '*.sh' -o -iname '*.py' -o -iname '*.pl' -o -iname '*.rb' -o -iname '*.ps1' \) -print 2>/dev/null | head -300; }
hash_directory() { choose_path || return; show find "$PATH_ARG" -xdev -type f -print0 2>/dev/null | xargs -0 -r sha256sum; }
duplicate_hashes() { choose_path || return; find "$PATH_ARG" -xdev -type f -print0 2>/dev/null | xargs -0 -r sha256sum | sort | awk 'last==$1 {if (!printed++) print prev; print} {last=$1;prev=$0;printed=0}' | tee -a "$LOG_FILE"; }
suspicious_ext() { choose_path || return; show find "$PATH_ARG" -xdev -type f \( -iname '*.exe' -o -iname '*.scr' -o -iname '*.bat' -o -iname '*.cmd' -o -iname '*.vbs' -o -iname '*.js' -o -iname '*.ps1' -o -iname '*.jar' -o -iname '*.apk' \) -printf '%p\n' 2>/dev/null | head -500; }
clam_scan() { need clamscan || return; choose_path || return; echo "Scanning selected authorized path; no files will be deleted."; show clamscan -r --infected --no-summary "$PATH_ARG"; }
rootkit_scan() { need chkrootkit || return; show sudo chkrootkit; }
lynis_scan() { need lynis || return; show sudo lynis audit system --quick; }
apt_security() { need apt || return; show apt list --upgradable 2>/dev/null; }
failed_services() { need systemctl || return; show systemctl --failed --no-pager; }
usb_sysfs() { show bash -c 'for d in /sys/bus/usb/devices/*; do [[ -r "$d/idVendor" ]] || continue; printf "%s " "${d##*/}"; printf "VID=%s PID=%s " "$(cat "$d/idVendor")" "$(cat "$d/idProduct")"; [[ -r "$d/manufacturer" ]] && printf "MFR=%s " "$(cat "$d/manufacturer")"; [[ -r "$d/product" ]] && printf "PRODUCT=%s" "$(cat "$d/product")"; echo; done'; }
device_permissions() { show ls -l /dev/bus/usb/*/* 2>/dev/null; }
mount_audit() { show findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS; }
disk_health() { if have smartctl; then show sudo smartctl --scan-open; else echo "Install smartmontools for SMART health details."; fi; }
login_history() { need last || return; show last -n 30; }
failed_logins() { if have journalctl; then show sudo journalctl -q --since '7 days ago' | grep -Ei 'failed password|authentication failure|invalid user' | tail -100; else echo "journalctl unavailable."; fi; }
cron_inventory() { show ls -la /etc/cron* "$HOME"/.config/autostart 2>/dev/null; }
startup_services() { show systemctl list-unit-files --type=service --state=enabled --no-pager; }
readable_keys() { show find "$HOME/.ssh" -maxdepth 2 -type f -perm -004 -printf '%m %p\n' 2>/dev/null; }
network_route_audit() { show ip route; show ip -6 route; }
ipv6_status() { show ip -6 address; show sysctl net.ipv6.conf.all.disable_ipv6; }
wifi_info() { if have nmcli; then show nmcli -f DEVICE,TYPE,STATE,CONNECTION device; else echo "NetworkManager nmcli not installed."; fi; }
full_audit() {
  echo "Running local, read-only checks. Some checks may request sudo for system logs."
  device_inventory; network_scan; show ss -lntup; show systemctl --failed --no-pager
  show find "$HOME" -xdev -type f -perm -0002 -printf '%m %p\n' 2>/dev/null | head -100
  apt_security; show df -hT; show free -h; show uname -a
  log "Full safe audit completed."
}
safe_copy() {
  choose_path || return
  local dest
  read -r -p "Destination path (must be yours): " dest
  [[ -n "$dest" ]] || return
  mkdir -p "$(dirname "$dest")" 2>/dev/null || return
  cp -a -- "$PATH_ARG" "$dest" && echo "Copy completed: $dest"
}
safe_unmount() {
  show lsblk -o NAME,SIZE,TYPE,MOUNTPOINTS
  local m
  read -r -p "Enter exact mount point to unmount (verify it first): " m
  [[ -n "$m" && -n "$(findmnt -rn -T "$m" -o TARGET 2>/dev/null)" ]] || { echo "Not a valid mounted path."; return; }
  read -r -p "Unmount '$m'? [y/N] " ok
  [[ "$ok" == y || "$ok" == Y ]] && sudo umount -- "$m"
}
report() {
  local f="$REPORT_DIR/report-$(date +%Y%m%d-%H%M%S).txt"
  {
    echo "$APP $VERSION — $AUTHOR"; date; echo "Location label: $LOCATION_LABEL"
    echo "Consent policy: only devices and files you own or are explicitly authorized to inspect."
    echo; echo "=== USB ==="; lsusb 2>&1
    echo; echo "=== BLOCK DEVICES ==="; lsblk -o NAME,TYPE,SIZE,FSTYPE,LABEL,MOUNTPOINTS,MODEL 2>&1
    echo; echo "=== NETWORK ==="; ip -brief address 2>&1; ip route 2>&1
    echo; echo "=== LISTENING ==="; ss -lntup 2>&1
    echo; echo "=== DISK ==="; df -hT 2>&1
    echo; echo "=== MEMORY ==="; free -h 2>&1
  } > "$f"
  echo "Report saved: $f"; log "Report created: $f"
}
tool() {
  case "$1" in
    1) device_inventory;; 2) show lsblk -o NAME,TYPE,SIZE,FSTYPE,LABEL,MOUNTPOINTS,MODEL;;
    3) adb_devices;; 4) show findmnt;; 5) show ip -brief link;;
    6) show ip address; show ip route;; 7) show hostnamectl;;
    8) show ps aux --sort=-%cpu | head -30;; 9) show df -hT;;
    10) show free -h;; 11) show sudo dmesg --follow --human;;
    12) show lshw -short;; 13) show lspci;; 14) usb_scan;;
    15) if have bluetoothctl; then show bluetoothctl devices; else echo "bluetoothctl not installed"; fi;;
    16) wifi_info;; 17) show cat /etc/resolv.conf;; 18) local_ports;;
    19) firewall_status;; 20) show uname -a;; 21) show cat /etc/os-release;;
    22) show who;; 23) show journalctl -n 50 --no-pager;; 24) show upower -e 2>/dev/null | head -20;;
    25) show lscpu;; 26) if have sensors; then show sensors; else echo "Install lm-sensors."; fi;;
    27) choose_path && show stat "$PATH_ARG";; 28) choose_path && show sha256sum "$PATH_ARG";;
    29) show find "$HOME" -type f -size +100M -printf '%s %p\n' 2>/dev/null | sort -nr | head -50;;
    30) show find "$HOME" -type f -mmin -1440 -printf '%TY-%Tm-%Td %TH:%TM %p\n' 2>/dev/null | head -100;;
    31|98|99) report;; 32) show tail -100 "$LOG_FILE";;
    33) for c in lsusb lsblk ip ss adb gio curl openssl sha256sum; do printf '%-12s %s\n' "$c" "$(command -v "$c" || echo missing)"; done;;
    34) apt_security;; 35) read -r -p "Package name: " p; [[ -n "${p:-}" ]] && show apt-cache policy "$p";;
    36) read -r -p "Service name: " s; [[ -n "${s:-}" ]] && show systemctl status "$s" --no-pager;;
    37) if have smartctl; then show sudo smartctl --scan-open; else echo "Install smartmontools."; fi;;
    38) show sudo fdisk -l;; 39) show udevadm info --export-db | head -150;;
    40) show lsblk -S;; 41) if have ssh; then ssh -V 2>&1; else echo "SSH client missing"; fi;;
    42) show ssh-keygen -F localhost 2>/dev/null; show ls -la "$HOME/.ssh" 2>/dev/null;;
    43) mtp_scan;; 44) adb_devices;; 45) show hostnamectl;;
    46) show hostname -I;; 47) show date; show timedatectl;;
    48) show env | grep -E '^(USER|HOME|SHELL|LANG|PATH)=';;
    49) safe_copy;; 50) safe_unmount;;
    51) usb_scan;; 52) device_inventory;; 53) adb_devices;; 54) mtp_scan;;
    55) target_prompt && show ping -c 4 -W 2 "$TARGET";;
    56) show ip neigh;; 57) dns_lookup;; 58) tls_check;; 59) http_headers;;
    60|61) tcp_scan_local;; 62) udp_scan_local;; 63) firewall_status;;
    64) suid_audit;; 65) writable_audit;; 66) ssh_audit;; 67) weak_mode_audit;;
    68) hidden_inventory;; 69) executable_inventory;; 70) script_inventory;;
    71) hash_directory;; 72) duplicate_hashes;; 73) suspicious_ext;;
    74) show find "$HOME" -type f -size +250M -printf '%s %p\n' 2>/dev/null | sort -nr | head -100;;
    75) show find "$HOME" -type f -mmin -1440 -printf '%TY-%Tm-%Td %TH:%TM %p\n' 2>/dev/null | head -200;;
    76) clam_scan;; 77) rootkit_scan;; 78) lynis_scan;; 79) apt_security;;
    80) failed_services;; 81) show lsmod;; 82) show lsmod | grep -Ei 'usb|xhci|ehci|ohci';;
    83) usb_sysfs;; 84) device_permissions;; 85) mount_audit;; 86) disk_health;;
    87) show free -h; show vmstat 1 3;; 88) show uptime; show top -b -n 1 | head -20;;
    89) login_history;; 90) failed_logins;; 91) cron_inventory;; 92) startup_services;;
    93) readable_keys;; 94) show resolvectl status 2>/dev/null || show cat /etc/resolv.conf;;
    95) network_route_audit;; 96) ipv6_status;; 97) wifi_info;;
    100) full_audit;;
    *) echo "Unknown selection.";;
  esac
  log "Tool $1 executed."
}

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "$APP v$VERSION — authorized local device diagnostics."
  echo "Set location label with: DEVICE_SCANNER_LOCATION='Your chosen label' $0"
  exit 0
fi

while true; do
  banner
  printf '%sSelect tool [0-100]: %s' "$WHITE" "$RESET"
  read -r choice || break
  [[ "$choice" =~ ^[0-9]{1,3}$ ]] || { echo "Enter a number from 0 to 100."; pause; continue; }
  if [[ "$choice" == 0 ]]; then
    echo "Exiting $APP. Logs remain local at $LOG_DIR"
    log "User exited."
    break
  fi
  if (( choice >= 1 && choice <= 100 )); then
    header
    printf '%s[%03d] DeviceScanner — %s%s\n\n' "$RED" "$choice" "$AUTHOR" "$RESET"
    tool "$choice"
  else
    echo "Enter a number from 0 to 100."
  fi
  pause
done
