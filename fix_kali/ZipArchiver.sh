#!/usr/bin/env bash
# ==============================================================================
# Zarchive Scanner By The Shadow Group
# Author : Elijah Atienza (CEO of Tokemekiai)
# License: Authorized & Private Use Only
# ==============================================================================

set -u
set -o pipefail

APP_NAME="Zarchive Scanner By The Shadow Group"
AUTHOR="Elijah Atienza — CEO of Tokemekiai"
LICENSE_TAG="AUTHORIZED & PRIVATE USE ONLY"

WORK_ROOT="${TMPDIR:-/tmp}/zarchive_scanner_$$"
STAGE_DIR="$WORK_ROOT/extracted"
QUARANTINE_DIR="$WORK_ROOT/quarantine"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
BOLD='\033[1m'
DIM='\033[2m'
RESET='\033[0m'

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

# Error handler
on_error() {
    local exit_code=$?
    local line_no=${1:-unknown}
    echo -e "\n${RED}${BOLD}[ERROR]${RESET} Unexpected error at line ${BOLD}${line_no}${RESET} (exit code: ${exit_code})." >&2
}
trap 'on_error $LINENO' ERR

cleanup() {
    if [[ -d "$WORK_ROOT" ]]; then
        rm -rf "$WORK_ROOT"
    fi
}
trap cleanup EXIT

mkdir -p "$STAGE_DIR" "$QUARANTINE_DIR"

# ------------------------------------------------------------------------------
# UI & Banner Helpers
# ------------------------------------------------------------------------------
get_term_width() {
    local w
    w=$(tput cols 2>/dev/null || echo 100)
    if [[ "$w" -lt 88 ]]; then
        w=88
    fi
    echo "$w"
}

print_centered() {
    local text="$1"
    local color="${2:-$RESET}"
    local width
    width=$(get_term_width)
    local plain
    plain=$(echo -e "$text" | sed -r 's/\x1B\[[0-9;]*[mK]//g')
    local len=${#plain}
    local pad=0
    if [[ "$width" -gt "$len" ]]; then
        pad=$(( (width - len) / 2 ))
    fi
    printf "%*s${color}%b${RESET}\n" "$pad" "" "$text"
}

print_rule() {
    local ch="${1:-=}"
    local color="${2:-$CYAN}"
    local width
    width=$(get_term_width)
    printf "${color}%*s${RESET}\n" "$width" "" | tr ' ' "$ch"
}

# Dragon centered with tool modules on left and right sides
render_banner() {
    clear
    local width
    width=$(get_term_width)

    local left_items=(
        "[1] Select ZIP/RAR"
        "[2] Wordlist Unlock"
        "[3] Full File Scan"
        "[4] Virus Scan (AV)"
        "[5] Delete Suspicious"
    )
    local right_items=(
        "[6] Open Text/Code"
        "[7] Browse Extracted"
        "[8] Quarantine View"
        "[9] Error/Env Check"
        "[0] Exit & Clean"
    )

    local dragon_w=53
    local side_w=$(( (width - dragon_w - 6) / 2 ))
    if [[ "$side_w" -lt 20 ]]; then
        side_w=20
    fi

    print_rule "=" "$RED"
    print_centered "${BOLD}${RED}${APP_NAME}${RESET}"
    print_centered "${DIM}Author: ${AUTHOR}  |  ${LICENSE_TAG}${RESET}" "$YELLOW"
    print_rule "-" "$CYAN"

    local total_lines=${#KALI_DRAGON[@]}
    local start_row=$(( (total_lines - 5) / 2 ))
    local i

    for (( i=0; i<total_lines; i++ )); do
        local left_txt=""
        local right_txt=""
        local idx=$(( i - start_row ))

        if (( idx >= 0 && idx < ${#left_items[@]} )); then
            left_txt="${GREEN}${left_items[$idx]}${RESET}"
        fi
        if (( idx >= 0 && idx < ${#right_items[@]} )); then
            right_txt="${MAGENTA}${right_items[$idx]}${RESET}"
        fi

        local left_plain
        left_plain=$(echo -e "$left_txt" | sed -r 's/\x1B\[[0-9;]*[mK]//g')
        local right_plain
        right_plain=$(echo -e "$right_txt" | sed -r 's/\x1B\[[0-9;]*[mK]//g')

        local l_pad=$(( side_w - ${#left_plain} ))
        (( l_pad < 0 )) && l_pad=0
        local r_pad=$(( side_w - ${#right_plain} ))
        (( r_pad < 0 )) && r_pad=0

        printf "%b%*s  ${BOLD}${RED}%s${RESET}  %b%*s\n" \
            "$left_txt" "$l_pad" "" \
            "${KALI_DRAGON[$i]}" \
            "$right_txt" "$r_pad" ""
    done

    print_rule "-" "$CYAN"
    print_centered "LICENSE: Private & Authorized Use Only — Created by Elijah Atienza (Tokemekiai)" "$DIM"
    print_rule "=" "$RED"
}

pause_prompt() {
    echo ""
    read -r -p "Press Enter to continue..." _
}

# ------------------------------------------------------------------------------
# Archive Selection & Extraction
# ------------------------------------------------------------------------------
TARGET_ARCHIVE=""
UNLOCKED_PASSWORD=""

select_archive() {
    echo -e "\n${BOLD}${CYAN}=== Select ZIP / RAR Archive ===${RESET}"
    echo "Examples:"
    echo "  /downloads/luna/name.zip"
    echo "  /downloads/luna/name.rar"
    echo "  ./downloads/luna/name.zip"
    echo ""
    read -r -p "Enter path to .zip or .rar file (or directory to search): " input_path

    input_path="${input_path/#\~/$HOME}"

    if [[ -z "$input_path" ]]; then
        echo -e "${RED}[ERROR]${RESET} No path provided."
        return 1
    fi

    # If user enters a directory, list matching archives to pick from
    if [[ -d "$input_path" ]]; then
        mapfile -t found_archives < <(find "$input_path" -maxdepth 3 -type f \( -iname "*.zip" -o -iname "*.rar" \) 2>/dev/null | sort)
        if [[ ${#found_archives[@]} -eq 0 ]]; then
            echo -e "${YELLOW}[WARN]${RESET} No .zip or .rar files found in '$input_path'."
            return 1
        fi
        echo -e "\nFound archives:"
        local idx=1
        for f in "${found_archives[@]}"; do
            echo "  [$idx] $f"
            ((idx++))
        done
        read -r -p "Choose number: " choice
        if [[ "$choice" =~ ^[0-9]+$ ]] && (( choice >= 1 && choice <= ${#found_archives[@]} )); then
            TARGET_ARCHIVE="${found_archives[$((choice - 1))]}"
        else
            echo -e "${RED}[ERROR]${RESET} Invalid selection."
            return 1
        fi
    else
        TARGET_ARCHIVE="$input_path"
    fi

    if [[ ! -f "$TARGET_ARCHIVE" ]]; then
        echo -e "${RED}[ERROR]${RESET} File does not exist: '$TARGET_ARCHIVE'"
        TARGET_ARCHIVE=""
        return 1
    fi

    if [[ ! -r "$TARGET_ARCHIVE" ]]; then
        echo -e "${RED}[ERROR]${RESET} File is not readable (check permissions): '$TARGET_ARCHIVE'"
        TARGET_ARCHIVE=""
        return 1
    fi

    echo -e "${GREEN}[OK]${RESET} Selected archive: ${BOLD}$TARGET_ARCHIVE${RESET}"
    extract_archive ""
}

extract_archive() {
    local pass="${1:-}"
    rm -rf "$STAGE_DIR"
    mkdir -p "$STAGE_DIR"

    local lower_name="${TARGET_ARCHIVE,,}"
    local rc=1

    if [[ "$lower_name" == *.zip ]]; then
        if command -v unzip >/dev/null 2>&1; then
            if [[ -n "$pass" ]]; then
                unzip -o -P "$pass" "$TARGET_ARCHIVE" -d "$STAGE_DIR" >/dev/null 2>&1
                rc=$?
            else
                unzip -o "$TARGET_ARCHIVE" -d "$STAGE_DIR" >/dev/null 2>&1
                rc=$?
            fi
        elif command -v 7z >/dev/null 2>&1; then
            if [[ -n "$pass" ]]; then
                7z x -y -p"$pass" -o"$STAGE_DIR" "$TARGET_ARCHIVE" >/dev/null 2>&1
                rc=$?
            else
                7z x -y -o"$STAGE_DIR" "$TARGET_ARCHIVE" >/dev/null 2>&1
                rc=$?
            fi
        else
            echo -e "${RED}[ERROR]${RESET} Neither 'unzip' nor '7z' is installed."
            return 1
        fi
    elif [[ "$lower_name" == *.rar ]]; then
        if command -v unrar >/dev/null 2>&1; then
            if [[ -n "$pass" ]]; then
                unrar x -y -p"$pass" "$TARGET_ARCHIVE" "$STAGE_DIR/" >/dev/null 2>&1
                rc=$?
            else
                unrar x -y -p- "$TARGET_ARCHIVE" "$STAGE_DIR/" >/dev/null 2>&1
                rc=$?
            fi
        elif command -v 7z >/dev/null 2>&1; then
            if [[ -n "$pass" ]]; then
                7z x -y -p"$pass" -o"$STAGE_DIR" "$TARGET_ARCHIVE" >/dev/null 2>&1
                rc=$?
            else
                7z x -y -p"" -o"$STAGE_DIR" "$TARGET_ARCHIVE" >/dev/null 2>&1
                rc=$?
            fi
        else
            echo -e "${RED}[ERROR]${RESET} Neither 'unrar' nor '7z' is installed."
            return 1
        fi
    else
        echo -e "${RED}[ERROR]${RESET} Unsupported archive extension: '$TARGET_ARCHIVE'"
        return 1
    fi

    if [[ $rc -eq 0 ]]; then
        local count
        count=$(find "$STAGE_DIR" -type f 2>/dev/null | wc -l)
        echo -e "${GREEN}[EXTRACTED]${RESET} Unpacked ${BOLD}${count}${RESET} file(s) into staging workspace."
        return 0
    else
        echo -e "${YELLOW}[LOCKED / FAILED]${RESET} Archive may be password-protected or corrupted. Use option [2] Wordlist Unlock."
        return 1
    fi
}

# ------------------------------------------------------------------------------
# Wordlist Password Unlock (Authorized Recovery / Inspection)
# ------------------------------------------------------------------------------
wordlist_unlock() {
    if [[ -z "$TARGET_ARCHIVE" || ! -f "$TARGET_ARCHIVE" ]]; then
        echo -e "${RED}[ERROR]${RESET} Select an archive first using [1]."
        return 1
    fi

    read -r -p "Enter path to wordlist file: " wl_path
    wl_path="${wl_path/#\~/$HOME}"

    if [[ ! -f "$wl_path" || ! -r "$wl_path" ]]; then
        echo -e "${RED}[ERROR]${RESET} Wordlist not found or not readable: '$wl_path'"
        return 1
    fi

    local lower_name="${TARGET_ARCHIVE,,}"
    local attempts=0
    local found_pass=""

    echo -e "${CYAN}[INFO]${RESET} Testing passwords from '$wl_path'..."

    while IFS= read -r candidate || [[ -n "$candidate" ]]; do
        # Strip carriage return if CRLF wordlist
        candidate="${candidate%$'\r'}"
        [[ -z "$candidate" ]] && continue
        ((attempts++))

        rm -rf "$STAGE_DIR"
        mkdir -p "$STAGE_DIR"

        if [[ "$lower_name" == *.zip ]]; then
            if command -v unzip >/dev/null 2>&1; then
                if unzip -o -P "$candidate" "$TARGET_ARCHIVE" -d "$STAGE_DIR" >/dev/null 2>&1; then
                    found_pass="$candidate"
                    break
                fi
            elif command -v 7z >/dev/null 2>&1; then
                if 7z x -y -p"$candidate" -o"$STAGE_DIR" "$TARGET_ARCHIVE" >/dev/null 2>&1; then
                    found_pass="$candidate"
                    break
                fi
            fi
        elif [[ "$lower_name" == *.rar ]]; then
            if command -v unrar >/dev/null 2>&1; then
                if unrar x -y -p"$candidate" "$TARGET_ARCHIVE" "$STAGE_DIR/" >/dev/null 2>&1; then
                    found_pass="$candidate"
                    break
                fi
            elif command -v 7z >/dev/null 2>&1; then
                if 7z x -y -p"$candidate" -o"$STAGE_DIR" "$TARGET_ARCHIVE" >/dev/null 2>&1; then
                    found_pass="$candidate"
                    break
                fi
            fi
        fi

        if (( attempts % 250 == 0 )); then
            echo -e "${DIM}Tested $attempts passwords...${RESET}"
        fi
    done < "$wl_path"

    if [[ -n "$found_pass" ]]; then
        UNLOCKED_PASSWORD="$found_pass"
        echo -e "${GREEN}[UNLOCKED]${RESET} Password matched after ${attempts} attempt(s): ${BOLD}${found_pass}${RESET}"
        extract_archive "$found_pass"
    else
        echo -e "${YELLOW}[NOT FOUND]${RESET} Tested ${attempts} entries without a match."
    fi
}

# ------------------------------------------------------------------------------
# Full Inside-Archive Heuristic & Suspicious File Scanner
# ------------------------------------------------------------------------------
SUSPICIOUS_LIST=()

full_file_scanner() {
    SUSPICIOUS_LIST=()
    local total_files=0
    local flagged_count=0

    if [[ -z "$(find "$STAGE_DIR" -type f 2>/dev/null)" ]]; then
        echo -e "${YELLOW}[WARN]${RESET} No extracted files in staging area. Select/extract an archive first."
        return 1
    fi

    echo -e "\n${BOLD}${CYAN}=== Full Inside-Archive Security Scanner ===${RESET}"

    while IFS= read -r -d '' file; do
        ((total_files++))
        local reasons=()
        local base
        base=$(basename "$file")
        local lower_base="${base,,}"

        # Check risky extensions / executable payloads
        case "$lower_base" in
            *.exe|*.dll|*.scr|*.pif|*.bat|*.cmd|*.vbs|*.vbe|*.ps1|*.hta|*.jar|*.apk|*.elf|*.macho)
                reasons+=("High-risk executable/script extension")
                ;;
        esac

        if [[ -x "$file" ]]; then
            reasons+=("Executable permission bit set")
        fi

        # Check double extensions like invoice.pdf.exe or script.txt.sh
        if [[ "$lower_base" =~ \.[a-z0-9]{2,5}\.(exe|sh|py|bat|cmd|ps1|vbs|scr)$ ]]; then
            reasons+=("Suspicious double extension")
        fi

        # Check text/script content for high-risk patterns (capped to first 512KB)
        if file -b --mime-type "$file" 2>/dev/null | grep -qE 'text/|application/(x-sh|x-shellscript|x-python|javascript|json|xml)'; then
            local snippet
            snippet=$(head -c 524288 "$file" 2>/dev/null || true)
            if echo "$snippet" | grep -qE '(rm[[:space:]]+-rf[[:space:]]+/|mkfs\.|dd[[:space:]]+if=|:\(\)\{[[:space:]]*:\|:&[[:space:]]*\};:|nc[[:space:]]+-e|bash[[:space:]]+-i|/dev/tcp/|powershell.*-enc|base64[[:space:]]+-d|curl[[:space:]]+.*\|[[:space:]]*(sh|bash)|wget[[:space:]]+.*\|[[:space:]]*(sh|bash))'; then
                reasons+=("Suspicious command/payload pattern inside text/script")
            fi
        fi

        if [[ ${#reasons[@]} -gt 0 ]]; then
            ((flagged_count++))
            SUSPICIOUS_LIST+=("$file")
            local joined
            joined=$(IFS='; '; echo "${reasons[*]}")
            echo -e "${RED}[SUSPICIOUS]${RESET} ${BOLD}${file#"$STAGE_DIR"/}${RESET} -> ${YELLOW}${joined}${RESET}"
        else
            echo -e "${GREEN}[CLEAN]${RESET}      ${file#"$STAGE_DIR"/}"
        fi
    done < <(find "$STAGE_DIR" -type f -print0 | sort -z)

    echo -e "\nSummary: Scanned ${BOLD}${total_files}${RESET} file(s) | Flagged: ${RED}${BOLD}${flagged_count}${RESET} suspicious item(s)."
}

# ------------------------------------------------------------------------------
# Antivirus Scanner (ClamAV if installed)
# ------------------------------------------------------------------------------
virus_scan_av() {
    if [[ -z "$(find "$STAGE_DIR" -type f 2>/dev/null)" ]]; then
        echo -e "${YELLOW}[WARN]${RESET} No extracted files to scan."
        return 1
    fi

    echo -e "\n${BOLD}${CYAN}=== Antivirus Engine Scan ===${RESET}"
    if command -v clamscan >/dev/null 2>&1; then
        clamscan -r --infected "$STAGE_DIR" || true
    else
        echo -e "${YELLOW}[INFO]${RESET} 'clamscan' is not installed on this system."
        echo "Falling back to full inside-archive heuristic scanner..."
        full_file_scanner
    fi
}

# ------------------------------------------------------------------------------
# Delete Suspicious / Selected Files
# ------------------------------------------------------------------------------
delete_suspicious_files() {
    echo -e "\n${BOLD}${RED}=== Delete Suspicious / Flagged Files ===${RESET}"

    if [[ ${#SUSPICIOUS_LIST[@]} -eq 0 ]]; then
        full_file_scanner >/dev/null || true
    fi

    if [[ ${#SUSPICIOUS_LIST[@]} -eq 0 ]]; then
        echo -e "${GREEN}[OK]${RESET} No suspicious files currently flagged."
        return 0
    fi

    local idx=1
    for f in "${SUSPICIOUS_LIST[@]}"; do
        if [[ -e "$f" ]]; then
            echo "  [$idx] ${f#"$STAGE_DIR"/}"
            ((idx++))
        fi
    done

    echo ""
    echo "Options:"
    echo "  [A] Delete ALL flagged suspicious files"
    echo "  [Q] Move ALL flagged files to quarantine instead of permanent delete"
    echo "  [S] Select specific file numbers (comma-separated, e.g., 1,3)"
    echo "  [C] Cancel"
    read -r -p "Choice: " mode

    case "${mode^^}" in
        A)
            read -r -p "Permanently delete all flagged files? (yes/no): " confirm
            if [[ "${confirm,,}" == "yes" ]]; then
                for f in "${SUSPICIOUS_LIST[@]}"; do
                    if [[ -e "$f" ]]; then
                        rm -f "$f"
                        echo -e "${RED}[DELETED]${RESET} ${f#"$STAGE_DIR"/}"
                    fi
                done
                SUSPICIOUS_LIST=()
            fi
            ;;
        Q)
            for f in "${SUSPICIOUS_LIST[@]}"; do
                if [[ -e "$f" ]]; then
                    mv "$f" "$QUARANTINE_DIR/"
                    echo -e "${YELLOW}[QUARANTINED]${RESET} $(basename "$f") -> $QUARANTINE_DIR"
                fi
            done
            SUSPICIOUS_LIST=()
            ;;
        S)
            read -r -p "Enter numbers (e.g. 1,2): " nums
            IFS=',' read -ra picked <<< "$nums"
            for n in "${picked[@]}"; do
                n=$(echo "$n" | tr -d '[:space:]')
                if [[ "$n" =~ ^[0-9]+$ ]] && (( n >= 1 && n <= ${#SUSPICIOUS_LIST[@]} )); then
                    local target="${SUSPICIOUS_LIST[$((n - 1))]}"
                    if [[ -e "$target" ]]; then
                        rm -f "$target"
                        echo -e "${RED}[DELETED]${RESET} ${target#"$STAGE_DIR"/}"
                    fi
                fi
            done
            ;;
        *)
            echo "Cancelled."
            ;;
    esac
}

# ------------------------------------------------------------------------------
# Open / Inspect txt, py, sh, wordlist, and Other Readable Files
# ------------------------------------------------------------------------------
open_readable_file() {
    echo -e "\n${BOLD}${CYAN}=== Open Text / Script / Wordlist Files ===${RESET}"
    mapfile -t readable_files < <(
        find "$STAGE_DIR" -type f \( \
            -iname "*.txt" -o -iname "*.py" -o -iname "*.sh" -o \
            -iname "*.wordlist" -o -iname "*.dic" -o -iname "*.lst" -o \
            -iname "*.md" -o -iname "*.json" -o -iname "*.yaml" -o \
            -iname "*.yml" -o -iname "*.csv" -o -iname "*.log" -o \
            -iname "*.conf" -o -iname "*.ini" -o -iname "*.c" -o \
            -iname "*.cpp" -o -iname "*.js" -o -iname "*.html" \
        \) 2>/dev/null | sort
    )

    if [[ ${#readable_files[@]} -eq 0 ]]; then
        echo -e "${YELLOW}[INFO]${RESET} No matching txt/py/sh/wordlist/config files found in extracted archive."
        return 1
    fi

    local i=1
    for rf in "${readable_files[@]}"; do
        echo "  [$i] ${rf#"$STAGE_DIR"/}"
        ((i++))
    done

    read -r -p "Select file number to view: " sel
    if [[ "$sel" =~ ^[0-9]+$ ]] && (( sel >= 1 && sel <= ${#readable_files[@]} )); then
        local chosen="${readable_files[$((sel - 1))]}"
        echo -e "\n${BOLD}${GREEN}--- Viewing: ${chosen#"$STAGE_DIR"/} ---${RESET}"
        if command -v less >/dev/null 2>&1; then
            less -N "$chosen"
        else
            nl -ba "$chosen" | sed -n '1,120p'
            local lines
            lines=$(wc -l < "$chosen")
            if (( lines > 120 )); then
                echo -e "${DIM}... ($lines total lines; showing first 120) ...${RESET}"
            fi
        fi
    else
        echo -e "${RED}[ERROR]${RESET} Invalid choice."
    fi
}

browse_extracted() {
    echo -e "\n${BOLD}${CYAN}=== Extracted Archive Contents ===${RESET}"
    if [[ -z "$(find "$STAGE_DIR" -type f 2>/dev/null)" ]]; then
        echo -e "${YELLOW}[INFO]${RESET} Staging folder is empty."
        return 0
    fi
    find "$STAGE_DIR" -maxdepth 4 -ls 2>/dev/null || find "$STAGE_DIR" -maxdepth 4
}

view_quarantine() {
    echo -e "\n${BOLD}${YELLOW}=== Quarantined Files ===${RESET}"
    if [[ -z "$(find "$QUARANTINE_DIR" -type f 2>/dev/null)" ]]; then
        echo "Quarantine folder is empty."
        return 0
    fi
    ls -la "$QUARANTINE_DIR"
}

error_env_check() {
    echo -e "\n${BOLD}${CYAN}=== Error & Environment Diagnostic ===${RESET}"
    echo "Shell        : $BASH_VERSION"
    echo "Archive      : ${TARGET_ARCHIVE:-None selected}"
    echo "Stage Dir    : $STAGE_DIR ($( [[ -d "$STAGE_DIR" ]] && echo "OK" || echo "Missing" ))"
    echo "Quarantine   : $QUARANTINE_DIR ($( [[ -d "$QUARANTINE_DIR" ]] && echo "OK" || echo "Missing" ))"
    echo ""
    echo "Tool Availability:"
    for tool in unzip unrar 7z clamscan file nl less; do
        if command -v "$tool" >/dev/null 2>&1; then
            echo -e "  ${GREEN}[READY]${RESET}   $tool -> $(command -v "$tool")"
        else
            echo -e "  ${YELLOW}[MISSING]${RESET} $tool"
        fi
    done
}

# ------------------------------------------------------------------------------
# Main Loop
# ------------------------------------------------------------------------------
main() {
    while true; do
        render_banner
        echo -e "Active Archive: ${BOLD}${TARGET_ARCHIVE:-None}${RESET}"
        read -r -p "Select tool [0-9]: " opt

        case "$opt" in
            1) select_archive; pause_prompt ;;
            2) wordlist_unlock; pause_prompt ;;
            3) full_file_scanner; pause_prompt ;;
            4) virus_scan_av; pause_prompt ;;
            5) delete_suspicious_files; pause_prompt ;;
            6) open_readable_file; pause_prompt ;;
            7) browse_extracted; pause_prompt ;;
            8) view_quarantine; pause_prompt ;;
            9) error_env_check; pause_prompt ;;
            0)
                echo -e "\n${CYAN}Cleaning temporary workspace and exiting ${APP_NAME}...${RESET}"
                exit 0
                ;;
            *)
                echo -e "${RED}[ERROR]${RESET} Unknown option '$opt'."
                pause_prompt
                ;;
        esac
    done
}

main
