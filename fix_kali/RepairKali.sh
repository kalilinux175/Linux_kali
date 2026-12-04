#!/usr/bin/env bash
# ==============================================================================
# Kali Linux Interactive Multi-Tool Repair & Maintenance Suite (v6)
# Description: Interactive 3-Column TUI System & Display Repair Console
# Made By: Elijah Atienza | CEO of tokemekiAi
# ==============================================================================

set -u

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
WHITE='\033[1;37m'
BOLD='\033[1m'
NC='\033[0m'

# Root Privilege Check
if [[ $EUID -ne 0 ]]; then
    echo -e "${RED}[!] Error: This script must be run with root privileges.${NC}"
    echo -e "${YELLOW}[*] Run: sudo bash $0${NC}"
    exit 1
fi

pause_menu() {
    echo ""
    read -rp "Press [Enter] to return to the main menu..."
}

# Measure visible terminal width of a string containing ANSI escape codes
visible_len() {
    local s
    s=$(printf '%b' "$1" | sed -E 's/\x1b\[[0-9;]*m//g')
    printf '%s' "${#s}"
}

# Print a formatted row: [Left Column (43)] │ [Center Dragon (53)] │ [Right Column (44)]
print_tui_row() {
    local left_raw="$1"
    local center_raw="$2"
    local right_raw="$3"

    local left_w=43
    local center_w=53
    local right_w=44

    local left_len center_len right_len
    left_len=$(visible_len "$left_raw")
    center_len=$(visible_len "$center_raw")
    right_len=$(visible_len "$right_raw")

    local left_pad=$(( left_w - left_len ))
    local center_pad=$(( center_w - center_len ))
    local right_pad=$(( right_w - right_len ))

    (( left_pad < 0 )) && left_pad=0
    (( center_pad < 0 )) && center_pad=0
    (( right_pad < 0 )) && right_pad=0

    printf "%b%*s ${CYAN}│${NC} %b%*s ${CYAN}│${NC} %b%*s\n" \
        "$left_raw" "$left_pad" "" \
        "$center_raw" "$center_pad" "" \
        "$right_raw" "$right_pad" ""
}

# Render 3-Column Layout with Tools on Both Sides & Kali Dragon in the Center
show_dashboard() {
    clear
    local term_w
    term_w=$(tput cols 2>/dev/null || echo 146)

    echo -e "${CYAN}================================================================================================================================================${NC}"
    echo -e "${BOLD}${WHITE}                                      KALI LINUX MULTI-TOOL REPAIR & MAINTENANCE SUITE (v6.0)                                                 ${NC}"
    echo -e "${BOLD}${YELLOW}                              Made by Elijah Atienza — The CEO of tokemekiAi | All-in-One System Recovery                                      ${NC}"
    echo -e "${CYAN}================================================================================================================================================${NC}"

    if (( term_w < 145 )); then
        echo -e "${YELLOW}[Tip] Widen or maximize your terminal window (>=146 cols) for the cleanest 3-column side-by-side view.${NC}"
    fi

    # 21 lines matching KALI_DRAGON
    local C=(
        "${BLUE}..............                                     ${NC}"
        "${BLUE}            ..,;:ccc,.                             ${NC}"
        "${BLUE}          ......''';lxO.                           ${NC}"
        "${BLUE}.....''''..........,:ld;                           ${NC}"
        "${BLUE}           .';;;:::;,,.x,                          ${NC}"
        "${BLUE}      ..'''.            0Xxoc:,.  ...              ${NC}"
        "${BLUE}  ....                ,ONkc;,;cokOdc',.            ${NC}"
        "${BLUE} .                   OMo           ':ddo.          ${NC}"
        "${BLUE}                    dMc               :OO;         ${NC}"
        "${BLUE}                    0M.                 .:o.       ${NC}"
        "${BLUE}                    ;Wd                            ${NC}"
        "${BLUE}                     ;XO,                          ${NC}"
        "${BLUE}                       ,d0Odlc;,..                 ${NC}"
        "${BLUE}                           ..',;:cdOOd::,.         ${NC}"
        "${BLUE}                                    .:d;.':;.      ${NC}"
        "${BLUE}                                       'd,  .'     ${NC}"
        "${BLUE}                                         ;l   ..   ${NC}"
        "${BLUE}                                          .o       ${NC}"
        "${BLUE}                                            c      ${NC}"
        "${BLUE}                                            .'     ${NC}"
        "${BLUE}                                             .     ${NC}"
    )

    local L=(
        "${BOLD}${MAGENTA}[ PACKAGE & REPOSITORY REPAIRS ]${NC}"
        "${GREEN} 1)${NC} Fix Stuck APT/DPKG Locks & Deps"
        "${GREEN} 2)${NC} Restore Official Kali Repos"
        "${GREEN} 3)${NC} Refresh Kali Archive GPG Keyring"
        "${GREEN} 4)${NC} Full System Update & Upgrade"
        ""
        "${BOLD}${MAGENTA}[ NETWORKING & WIRELESS ]${NC}"
        "${GREEN} 5)${NC} Repair NetworkManager & DNS"
        "${GREEN} 6)${NC} Reset Wi-Fi (Monitor/RFKILL)"
        "${GREEN}23)${NC} Repair UFW Firewall & Rules"
        ""
        "${BOLD}${MAGENTA}[ DISPLAY & DESKTOP MANAGERS ]${NC}"
        "${GREEN} 7)${NC} Fix Dark / Black Screen (Xorg/Mesa)"
        "${GREEN} 8)${NC} Fix LightDM & XFCE Desktop"
        "${GREEN} 9)${NC} Fix GDM3 & GNOME Desktop"
        "${GREEN}24)${NC} Fix SDDM & KDE Plasma Desktop"
        "${GREEN}10)${NC} Fix Login Loop (.Xauthority/Perms)"
        ""
        "${BOLD}${MAGENTA}[ BOOT, KERNEL & CORE TOOLSET ]${NC}"
        "${GREEN}11)${NC} Repair GRUB & Update Initramfs"
        "${GREEN}12)${NC} Reinstall kali-linux-default Tools"
        "${GREEN}25)${NC} Repair DKMS & Kernel Modules"
        ""
    )

    local R=(
        "${BOLD}${MAGENTA}[ SYSTEM, HARDWARE & SERVICES ]${NC}"
        "${GREEN}13)${NC} Install/Fix VM Guest Additions"
        "${GREEN}14)${NC} Fix Audio (PipeWire / PulseAudio)"
        "${GREEN}15)${NC} Fix Bluetooth Service & Firmware"
        "${GREEN}16)${NC} Sync System Clock & NTP (SSL Fix)"
        "${GREEN}17)${NC} Fix OpenSSH & Regenerate Host Keys"
        "${GREEN}18)${NC} Free Up Disk Space (Cache & Logs)"
        "${GREEN}26)${NC} Restart Failed Systemd Units"
        "${GREEN}27)${NC} Clean Snap / Flatpak Cache"
        ""
        "${BOLD}${MAGENTA}[ DIAGNOSTICS & AUTOMATION ]${NC}"
        "${GREEN}19)${NC} Full System & Display Diagnostics"
        "${YELLOW}20)${NC} RUN ALL CORE FIXES AUTOMATICALLY"
        "${GREEN}28)${NC} Check GPU / Wayland / X11 Session"
        ""
        "${BOLD}${MAGENTA}[ DISPLAY & POWER CONTROLS ]${NC}"
        "${CYAN}21)${NC} Restart Display Manager Now"
        "${RED}22)${NC} Reboot System Now"
        "${RED} 0)${NC} Exit Suite"
        ""
        ""
        ""
        ""
    )

    for i in "${!C[@]}"; do
        print_tui_row "${L[$i]:-}" "${C[$i]}" "${R[$i]:-}"
    done

    echo -e "${CYAN}================================================================================================================================================${NC}"
    echo -e "${BOLD}${CYAN} KALI LINUX SYSTEM RECOVERY CONSOLE${NC} ${WHITE}|${NC} ${YELLOW}Elijah Atienza — CEO of tokemekiAi${NC}"
    echo -e "${WHITE} Covers:${NC} APT/GPG/Repos, Network/DNS/Wi-Fi/UFW, Dark Screen/LightDM/GDM3/KDE/Login Loop, GRUB/DKMS, Audio/BT/SSH/Disk & Diagnostics."
    echo -e "${CYAN}================================================================================================================================================${NC}"
}

# 1. Fix APT / DPKG Locks & Interrupted Installs
fix_apt_locks() {
    echo -e "\n${CYAN}--- [1] Fixing APT/DPKG Locks & Interrupted Installs ---${NC}"
    if fuser /var/lib/dpkg/lock-frontend >/dev/null 2>&1 || fuser /var/lib/apt/lists/lock >/dev/null 2>&1; then
        echo -e "${YELLOW}[!] Active lock detected. Terminating stuck apt/dpkg processes...${NC}"
        killall -9 apt apt-get dpkg 2>/dev/null || true
        sleep 2
    fi
    rm -f /var/lib/apt/lists/lock /var/cache/apt/archives/lock /var/lib/dpkg/lock /var/lib/dpkg/lock-frontend
    echo -e "${YELLOW}[*] Running dpkg --configure -a and apt-get install -f...${NC}"
    DEBIAN_FRONTEND=noninteractive dpkg --configure -a
    DEBIAN_FRONTEND=noninteractive apt-get install -f -y
    echo -e "${GREEN}[✓] Package manager locks cleared and broken packages repaired.${NC}"
}

# 2. Restore Official Kali Repositories (/etc/apt/sources.list & /etc/apt/sources.list.d/kali.sources)
fix_repos() {
    echo -e "\n${CYAN}--- [2] Restoring Official Kali Repositories ---${NC}"
    local sources_file="/etc/apt/sources.list"
    local deb822_file="/etc/apt/sources.list.d/kali.sources"
    local official_line="deb http://http.kali.org/kali kali-rolling main contrib non-free non-free-firmware"
    local ts
    ts=$(date +%F_%H-%M-%S)

    if [[ -f "$sources_file" ]]; then
        cp "$sources_file" "${sources_file}.bak.${ts}"
        echo -e "${YELLOW}[*] Backup saved to: ${sources_file}.bak.${ts}${NC}"
    fi
    printf "%s\n" "$official_line" > "$sources_file"

    if [[ -f "$deb822_file" ]]; then
        cp "$deb822_file" "${deb822_file}.bak.${ts}"
    fi
    mkdir -p /etc/apt/sources.list.d
    cat > "$deb822_file" <<'EOF'
Types: deb
URIs: http://http.kali.org/kali
Suites: kali-rolling
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/kali-archive-keyring.gpg
EOF
    echo -e "${GREEN}[✓] Official kali-rolling repositories restored in sources.list and kali.sources.${NC}"
}

# 3. Refresh Kali Archive GPG Keyring
fix_gpg_key() {
    echo -e "\n${CYAN}--- [3] Updating Kali Archive GPG Keyring ---${NC}"
    local tmp_key="/usr/share/keyrings/kali-archive-keyring.gpg.tmp"
    local target_key="/usr/share/keyrings/kali-archive-keyring.gpg"
    mkdir -p /usr/share/keyrings

    if command -v wget >/dev/null 2>&1; then
        wget -q https://archive.kali.org/archive-keyring.gpg -O "$tmp_key"
    elif command -v curl >/dev/null 2>&1; then
        curl -fsSL https://archive.kali.org/archive-keyring.gpg -o "$tmp_key"
    else
        echo -e "${RED}[!] Neither wget nor curl is installed.${NC}"
        return 1
    fi

    if [[ -s "$tmp_key" ]]; then
        mv "$tmp_key" "$target_key"
        chmod 644 "$target_key"
        echo -e "${GREEN}[✓] Kali GPG keyring updated successfully.${NC}"
    else
        rm -f "$tmp_key"
        echo -e "${RED}[!] Failed to download keyring. Verify network connectivity and system clock first.${NC}"
    fi
}

# 4. Full System Update, Upgrade & Cleanup
fix_full_upgrade() {
    echo -e "\n${CYAN}--- [4] Running Full System Update & Upgrade ---${NC}"
    apt-get clean
    apt-get update --fix-missing
    DEBIAN_FRONTEND=noninteractive apt-get full-upgrade -y
    apt-get autoremove -y
    apt-get autoclean -y
    echo -e "${GREEN}[✓] Full system upgrade and cleanup completed.${NC}"
}

# 5. Repair NetworkManager & DNS Resolution
fix_network_dns() {
    echo -e "\n${CYAN}--- [5] Repairing NetworkManager & DNS Resolution ---${NC}"
    systemctl unmask NetworkManager 2>/dev/null || true
    systemctl enable NetworkManager 2>/dev/null || true
    systemctl restart NetworkManager 2>/dev/null || true
    sleep 2
    if ! ping -c 1 -W 3 8.8.8.8 >/dev/null 2>&1; then
        echo -e "${RED}[!] No IP connectivity (8.8.8.8 unreachable). Check physical/VM adapter.${NC}"
    else
        echo -e "${GREEN}[+] IP connectivity is working.${NC}"
        if ! ping -c 1 -W 3 http.kali.org >/dev/null 2>&1; then
            echo -e "${YELLOW}[!] DNS lookup failed. Applying fallback DNS (1.1.1.1 & 8.8.8.8)...${NC}"
            chattr -i /etc/resolv.conf 2>/dev/null || true
            printf "nameserver 1.1.1.1\nnameserver 8.8.8.8\n" > /etc/resolv.conf
            if ping -c 1 -W 3 http.kali.org >/dev/null 2>&1; then
                echo -e "${GREEN}[✓] DNS resolution restored.${NC}"
            else
                echo -e "${RED}[!] DNS still failing. Check VPN, proxy, or firewall settings.${NC}"
            fi
        else
            echo -e "${GREEN}[✓] DNS resolution is already healthy.${NC}"
        fi
    fi
}

# 6. Reset Wi-Fi Interface (Exit Monitor Mode / Unblock RFKILL)
fix_wifi_interface() {
    echo -e "\n${CYAN}--- [6] Resetting Wi-Fi Interfaces & RFKILL ---${NC}"
    if command -v rfkill >/dev/null 2>&1; then
        rfkill unblock all
        echo -e "${GREEN}[+] Unblocked all wireless devices via rfkill.${NC}"
    fi
    if command -v airmon-ng >/dev/null 2>&1; then
        for mon_if in $(iw dev 2>/dev/null | awk '$1=="Interface"{print $2}' | grep -E 'mon$'); do
            echo -e "${YELLOW}[*] Stopping monitor interface: $mon_if${NC}"
            airmon-ng stop "$mon_if" >/dev/null 2>&1 || true
        done
    fi
    for wlan_if in $(iw dev 2>/dev/null | awk '$1=="Interface"{print $2}'); do
        ip link set "$wlan_if" down 2>/dev/null || true
        iw dev "$wlan_if" set type managed 2>/dev/null || true
        ip link set "$wlan_if" up 2>/dev/null || true
        echo -e "${GREEN}[+] Reset $wlan_if to managed mode.${NC}"
    done
    systemctl restart NetworkManager 2>/dev/null || true
    echo -e "${GREEN}[✓] Wi-Fi interfaces restored to normal managed mode.${NC}"
}

# 7. Fix Dark/Black Screen on Boot (Graphics Drivers, Xorg & Kernel Modeset)
fix_dark_screen() {
    echo -e "\n${CYAN}--- [7] Fixing Dark / Black Screen & Graphics Drivers ---${NC}"
    echo -e "${YELLOW}[*] Reinstalling Mesa, Xorg video drivers, and firmware packages...${NC}"
    apt-get update --fix-missing
    DEBIAN_FRONTEND=noninteractive apt-get install --reinstall -y \
        xorg xserver-xorg-core xserver-xorg-video-all libgl1-mesa-dri firmware-linux-free
    echo -e "${YELLOW}[*] Removing broken Xorg configuration overrides if present...${NC}"
    if [[ -f /etc/X11/xorg.conf ]]; then
        mv /etc/X11/xorg.conf "/etc/X11/xorg.conf.bak.$(date +%F_%H-%M-%S)"
        echo -e "${GREEN}[+] Backed up and cleared custom /etc/X11/xorg.conf.${NC}"
    fi
    echo -e "${YELLOW}[*] Ensuring graphical.target is set as default boot target...${NC}"
    systemctl set-default graphical.target
    update-initramfs -u -k all
    echo -e "${GREEN}[✓] Dark screen / Xorg & graphical boot target repair completed.${NC}"
}

# 8. Fix Failed LightDM Display Manager & XFCE Desktop
fix_lightdm() {
    echo -e "\n${CYAN}--- [8] Repairing Failed LightDM & XFCE Desktop ---${NC}"
    apt-get update --fix-missing
    DEBIAN_FRONTEND=noninteractive apt-get install --reinstall -y \
        lightdm lightdm-gtk-greeter kali-desktop-xfce xfce4-session
    echo "/usr/sbin/lightdm" > /etc/X11/default-display-manager
    DEBIAN_FRONTEND=noninteractive dpkg-reconfigure lightdm
    systemctl disable gdm3 sddm 2>/dev/null || true
    systemctl unmask lightdm 2>/dev/null || true
    systemctl enable lightdm
    systemctl set-default graphical.target
    echo -e "${GREEN}[✓] LightDM & XFCE repaired and set as default display manager.${NC}"
}

# 9. Fix Failed GDM3 Display Manager & GNOME Desktop
fix_gdm3() {
    echo -e "\n${CYAN}--- [9] Repairing Failed GDM3 & GNOME Desktop ---${NC}"
    apt-get update --fix-missing
    DEBIAN_FRONTEND=noninteractive apt-get install --reinstall -y \
        gdm3 gnome-session kali-desktop-gnome
    echo "/usr/sbin/gdm3" > /etc/X11/default-display-manager
    DEBIAN_FRONTEND=noninteractive dpkg-reconfigure gdm3
    systemctl disable lightdm sddm 2>/dev/null || true
    systemctl unmask gdm3 2>/dev/null || true
    systemctl enable gdm3
    systemctl set-default graphical.target
    echo -e "${GREEN}[✓] GDM3 & GNOME repaired and set as default display manager.${NC}"
}

# 10. Fix Login Loop & Broken User Home/Xauthority Permissions
fix_login_loop() {
    echo -e "\n${CYAN}--- [10] Fixing GUI Login Loop & User Permissions ---${NC}"
    local target_user="${SUDO_USER:-kali}"
    if id "$target_user" >/dev/null 2>&1; then
        local user_home
        user_home=$(eval echo "~$target_user")
        echo -e "${YELLOW}[*] Resetting ownership and removing stale .Xauthority/.ICEauthority for $target_user...${NC}"
        rm -f "${user_home}/.Xauthority" "${user_home}/.ICEauthority"
        chown -R "${target_user}:${target_user}" "$user_home"
        chmod 755 "$user_home"
        echo -e "${GREEN}[✓] Permissions and X11 session locks cleared for $target_user.${NC}"
    else
        echo -e "${RED}[!] Could not detect non-root user. Run with sudo from your normal user account.${NC}"
    fi
}

# 11. Fix GRUB Bootloader & Initramfs
fix_grub_boot() {
    echo -e "\n${CYAN}--- [11] Updating Initramfs & GRUB Bootloader ---${NC}"
    update-initramfs -u -k all
    update-grub
    echo -e "${GREEN}[✓] Initramfs and GRUB configuration updated.${NC}"
}

# 12. Reinstall & Reset Core Kali Metapackages / Pentest Tools
fix_kali_tools() {
    echo -e "\n${CYAN}--- [12] Repairing Core Kali Tools (kali-linux-default) ---${NC}"
    apt-get update --fix-missing
    DEBIAN_FRONTEND=noninteractive apt-get install -y kali-linux-default
    echo -e "${GREEN}[✓] Core Kali Linux toolset verified and repaired.${NC}"
}

# 13. Install/Repair VM Guest Additions (VirtualBox / VMware / QEMU)
fix_vm_guest() {
    echo -e "\n${CYAN}--- [13] Detecting Hypervisor & Repairing VM Guest Tools ---${NC}"
    local virt
    virt=$(systemd-detect-virt 2>/dev/null || echo "none")
    echo -e "${YELLOW}[*] Detected environment: $virt${NC}"
    apt-get update
    case "$virt" in
        oracle|virtualbox)
            DEBIAN_FRONTEND=noninteractive apt-get install -y virtualbox-guest-x11
            echo -e "${GREEN}[✓] VirtualBox guest additions installed.${NC}"
            ;;
        vmware)
            DEBIAN_FRONTEND=noninteractive apt-get install -y open-vm-tools-desktop fuse3
            echo -e "${GREEN}[✓] VMware open-vm-tools-desktop installed.${NC}"
            ;;
        kvm|qemu)
            DEBIAN_FRONTEND=noninteractive apt-get install -y spice-vdagent qemu-guest-agent
            echo -e "${GREEN}[✓] QEMU/KVM guest agents installed.${NC}"
            ;;
        *)
            echo -e "${YELLOW}[!] Bare-metal or unrecognized hypervisor ($virt). Skipping VM guest tools.${NC}"
            ;;
    esac
}

# 14. Fix Audio (PipeWire / PulseAudio)
fix_audio() {
    echo -e "\n${CYAN}--- [14] Repairing Audio Services (PipeWire / PulseAudio) ---${NC}"
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y pipewire pipewire-pulse wireplumber alsa-utils
    local target_user="${SUDO_USER:-root}"
    if [[ "$target_user" != "root" ]]; then
        su - "$target_user" -c "XDG_RUNTIME_DIR=/run/user/$(id -u "$target_user") systemctl --user restart pipewire pipewire-pulse wireplumber" 2>/dev/null || true
    fi
    echo -e "${GREEN}[✓] Audio packages verified and user audio services restarted.${NC}"
}

# 15. Fix Bluetooth Stack
fix_bluetooth() {
    echo -e "\n${CYAN}--- [15] Repairing Bluetooth Service & Firmware ---${NC}"
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y bluetooth bluez blueman
    rfkill unblock bluetooth 2>/dev/null || true
    systemctl enable bluetooth
    systemctl restart bluetooth
    echo -e "${GREEN}[✓] Bluetooth packages installed and service restarted.${NC}"
}

# 16. Fix System Clock & NTP Time Sync (Prevents SSL/APT Cert Errors)
fix_time_sync() {
    echo -e "\n${CYAN}--- [16] Synchronizing System Clock & NTP ---${NC}"
    timedatectl set-ntp true 2>/dev/null || true
    systemctl restart systemd-timesyncd 2>/dev/null || true
    date
    echo -e "${GREEN}[✓] NTP time synchronization enabled.${NC}"
}

# 17. Fix SSH Service & Regenerate Host Keys
fix_ssh() {
    echo -e "\n${CYAN}--- [17] Repairing OpenSSH Server & Regenerating Host Keys ---${NC}"
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install --reinstall -y openssh-server
    rm -f /etc/ssh/ssh_host_*
    dpkg-reconfigure -f noninteractive openssh-server
    systemctl restart ssh
    echo -e "${GREEN}[✓] OpenSSH host keys regenerated and SSH service restarted.${NC}"
}

# 18. Disk Space Cleanup (Logs, Caches, Old Kernels)
fix_disk_space() {
    echo -e "\n${CYAN}--- [18] Cleaning Disk Space (APT Cache, Journal Logs, Temp Files) ---${NC}"
    local before after
    before=$(df -h / | awk 'NR==2{print $4}')
    apt-get clean
    apt-get autoremove -y
    journalctl --vacuum-time=3d 2>/dev/null || true
    rm -rf /tmp/* /var/tmp/* 2>/dev/null || true
    after=$(df -h / | awk 'NR==2{print $4}')
    echo -e "${GREEN}[✓] Cleanup complete. Free root space: $before -> $after${NC}"
}

# 19. System Diagnostics & Health Report
run_diagnostics() {
    echo -e "\n${CYAN}--- [19] Kali System Diagnostics Report ---${NC}"
    echo -e "${BOLD}OS Release:${NC}      $(grep PRETTY_NAME /etc/os-release | cut -d= -f2 | tr -d '\"')"
    echo -e "${BOLD}Kernel:${NC}          $(uname -r)"
    echo -e "${BOLD}Hypervisor:${NC}      $(systemd-detect-virt 2>/dev/null || echo 'Bare-metal / Unknown')"
    echo -e "${BOLD}Display Manager:${NC} $(cat /etc/X11/default-display-manager 2>/dev/null || echo 'Not set')"
    echo -e "${BOLD}DM Service:${NC}      LightDM=$(systemctl is-active lightdm 2>/dev/null) | GDM3=$(systemctl is-active gdm3 2>/dev/null) | SDDM=$(systemctl is-active sddm 2>/dev/null)"
    echo -e "${BOLD}Disk Free:${NC}       $(df -h / | awk 'NR==2{print $4 " free of " $2 " (" $5 " used)"}')"
    echo -e "${BOLD}Memory:${NC}          $(free -h | awk '/^Mem:/{print $3 " used / " $2 " total"}')"
    echo -e "${BOLD}Active Repo:${NC}"
    grep -v '^#' /etc/apt/sources.list 2>/dev/null || true
    if [[ -f /etc/apt/sources.list.d/kali.sources ]]; then
        grep -E '^(URIs|Suites|Components):' /etc/apt/sources.list.d/kali.sources 2>/dev/null || true
    fi
    echo -e "${BOLD}Network Interfaces:${NC}"
    ip -brief addr
    echo -e "${BOLD}DNS Servers:${NC}"
    grep '^nameserver' /etc/resolv.conf 2>/dev/null || echo "  No nameservers configured!"
    echo -e "${BOLD}Failed Units:${NC}"
    systemctl --failed --no-legend || echo "  None"
    echo -e "${BOLD}Broken Packages:${NC}"
    dpkg -l | grep -E '^..[^i]' || echo "  None detected."
}

# 20. Run All Core Repairs Automatically
run_all_fixes() {
    echo -e "\n${BOLD}${BLUE}=== Running All Core Repairs Automatically ===${NC}"
    fix_time_sync
    fix_network_dns
    fix_apt_locks
    fix_repos
    fix_gpg_key
    fix_full_upgrade
    fix_grub_boot
    echo -e "\n${GREEN}[✓] All core system repairs completed! Reboot recommended.${NC}"
}

# 21. Restart Display Manager Immediately
restart_display_manager() {
    echo -e "\n${CYAN}--- [21] Restarting Active Display Manager ---${NC}"
    local dm_bin
    dm_bin=$(cat /etc/X11/default-display-manager 2>/dev/null || echo "")
    if [[ "$dm_bin" == *"gdm3"* ]]; then
        echo -e "${YELLOW}[*] Restarting gdm3...${NC}"
        systemctl restart gdm3
    elif [[ "$dm_bin" == *"sddm"* ]]; then
        echo -e "${YELLOW}[*] Restarting sddm...${NC}"
        systemctl restart sddm
    else
        echo -e "${YELLOW}[*] Restarting lightdm...${NC}"
        systemctl restart lightdm
    fi
}

# 22. Reboot System Safely
reboot_system() {
    echo -e "\n${RED}[!] Are you sure you want to reboot the system now? [y/N]: ${NC}"
    read -r confirm
    if [[ "$confirm" =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}[*] Syncing disks and rebooting Kali Linux...${NC}"
        sync
        reboot
    else
        echo -e "${GREEN}[*] Reboot canceled.${NC}"
    fi
}

# 23. Repair UFW Firewall & Rules
fix_ufw() {
    echo -e "\n${CYAN}--- [23] Repairing UFW Firewall & Rules ---${NC}"
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y ufw
    ufw --force reset
    ufw default deny incoming
    ufw default allow outgoing
    systemctl enable ufw
    ufw --force enable
    ufw status verbose
    echo -e "${GREEN}[✓] UFW firewall reset to safe defaults and enabled.${NC}"
}

# 24. Fix SDDM Display Manager & KDE Plasma Desktop
fix_sddm_kde() {
    echo -e "\n${CYAN}--- [24] Repairing SDDM & KDE Plasma Desktop ---${NC}"
    apt-get update --fix-missing
    DEBIAN_FRONTEND=noninteractive apt-get install --reinstall -y \
        sddm plasma-desktop kali-desktop-kde
    echo "/usr/bin/sddm" > /etc/X11/default-display-manager
    DEBIAN_FRONTEND=noninteractive dpkg-reconfigure sddm
    systemctl disable lightdm gdm3 2>/dev/null || true
    systemctl unmask sddm 2>/dev/null || true
    systemctl enable sddm
    systemctl set-default graphical.target
    echo -e "${GREEN}[✓] SDDM & KDE Plasma repaired and set as default display manager.${NC}"
}

# 25. Repair DKMS & Kernel Modules
fix_dkms_modules() {
    echo -e "\n${CYAN}--- [25] Repairing DKMS & Kernel Modules ---${NC}"
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y dkms "linux-headers-$(uname -r)" 2>/dev/null || \
        DEBIAN_FRONTEND=noninteractive apt-get install -y dkms linux-headers-kali-amd64
    if command -v dkms >/dev/null 2>&1; then
        dkms autoinstall || true
        dkms status || true
    fi
    update-initramfs -u -k all
    echo -e "${GREEN}[✓] DKMS modules and initramfs updated.${NC}"
}

# 26. Restart Failed Systemd Units
fix_failed_units() {
    echo -e "\n${CYAN}--- [26] Inspecting & Restarting Failed Systemd Units ---${NC}"
    local failed
    failed=$(systemctl --failed --no-legend | awk '{print $1}')
    if [[ -z "$failed" ]]; then
        echo -e "${GREEN}[✓] No failed systemd units found.${NC}"
        return 0
    fi
    while IFS= read -r unit; do
        [[ -z "$unit" ]] && continue
        echo -e "${YELLOW}[*] Restarting failed unit: $unit${NC}"
        systemctl reset-failed "$unit" 2>/dev/null || true
        systemctl restart "$unit" 2>/dev/null || echo -e "${RED}[!] Still failed: $unit${NC}"
    done <<< "$failed"
    systemctl --failed --no-legend || echo -e "${GREEN}[✓] All failed units cleared.${NC}"
}

# 27. Clean Snap / Flatpak Cache & Unused Runtimes
fix_snap_flatpak_cache() {
    echo -e "\n${CYAN}--- [27] Cleaning Snap & Flatpak Cache ---${NC}"
    if command -v flatpak >/dev/null 2>&1; then
        echo -e "${YELLOW}[*] Removing unused Flatpak runtimes and clearing cache...${NC}"
        flatpak uninstall --unused -y 2>/dev/null || true
    fi
    if command -v snap >/dev/null 2>&1; then
        echo -e "${YELLOW}[*] Removing disabled Snap revisions...${NC}"
        snap list --all 2>/dev/null | awk '/disabled/{print $1, $3}' | while read -r snapname rev; do
            snap remove "$snapname" --revision="$rev" 2>/dev/null || true
        done
    fi
    echo -e "${GREEN}[✓] Snap and Flatpak cleanup completed.${NC}"
}

# 28. Check GPU, Display Server & Session Type
check_gpu_session() {
    echo -e "\n${CYAN}--- [28] Checking GPU, Display Server & Session Type ---${NC}"
    echo -e "${BOLD}Session Type:${NC}    ${XDG_SESSION_TYPE:-unknown}"
    echo -e "${BOLD}Desktop:${NC}         ${XDG_CURRENT_DESKTOP:-unknown}"
    echo -e "${BOLD}VGA / 3D PCI:${NC}"
    lspci 2>/dev/null | grep -iE 'vga|3d|display' || echo "  lspci unavailable or no display device listed"
    if command -v glxinfo >/dev/null 2>&1; then
        echo -e "${BOLD}OpenGL Renderer:${NC} $(glxinfo 2>/dev/null | awk -F': ' '/OpenGL renderer string/{print $2}')"
    fi
    if command -v nvidia-smi >/dev/null 2>&1; then
        echo -e "${BOLD}NVIDIA Driver:${NC}   $(nvidia-smi --query-gpu=driver_version,name --format=csv,noheader 2>/dev/null || true)"
    fi
}

# Main Interactive Loop
while true; do
    show_dashboard
    read -rp "Select an option [0-28]: " choice

    case "$choice" in
        1) fix_apt_locks; pause_menu ;;
        2) fix_repos; pause_menu ;;
        3) fix_gpg_key; pause_menu ;;
        4) fix_full_upgrade; pause_menu ;;
        5) fix_network_dns; pause_menu ;;
        6) fix_wifi_interface; pause_menu ;;
        7) fix_dark_screen; pause_menu ;;
        8) fix_lightdm; pause_menu ;;
        9) fix_gdm3; pause_menu ;;
        10) fix_login_loop; pause_menu ;;
        11) fix_grub_boot; pause_menu ;;
        12) fix_kali_tools; pause_menu ;;
        13) fix_vm_guest; pause_menu ;;
        14) fix_audio; pause_menu ;;
        15) fix_bluetooth; pause_menu ;;
        16) fix_time_sync; pause_menu ;;
        17) fix_ssh; pause_menu ;;
        18) fix_disk_space; pause_menu ;;
        19) run_diagnostics; pause_menu ;;
        20) run_all_fixes; pause_menu ;;
        21) restart_display_manager; pause_menu ;;
        22) reboot_system ;;
        23) fix_ufw; pause_menu ;;
        24) fix_sddm_kde; pause_menu ;;
        25) fix_dkms_modules; pause_menu ;;
        26) fix_failed_units; pause_menu ;;
        27) fix_snap_flatpak_cache; pause_menu ;;
        28) check_gpu_session; pause_menu ;;
        0) echo -e "${GREEN}Exiting Kali Repair Suite v6 (Made by Elijah Atienza - CEO of tokemekiAi).${NC}"; exit 0 ;;
        *) echo -e "${RED}[!] Invalid option. Choose a number between 0 and 28.${NC}"; sleep 1 ;;
    esac
done
