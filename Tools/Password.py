#!/usr/bin/env python3
"""
Locked Files Unlocker
Terminal file-password recovery & inspection utility for authorized users.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import os
import re
import string
import sys
import time
import zipfile
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Tuple

ACCOUNTS_DIR = Path("/root/accounts")
USER_DATA_FILE = ACCOUNTS_DIR / "user.data"
OWNER_VERIFICATION_NAME = "ElijahAtienza"
MAX_FAILED_ATTEMPTS = 10
LOCKOUT_SECONDS = 2 * 60 * 60  # 2 hours

RED = "\033[38;5;196m"
BRIGHT_RED = "\033[91m"
CYAN = "\033[38;5;51m"
GREEN = "\033[38;5;46m"
YELLOW = "\033[38;5;226m"
WHITE = "\033[97m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"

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


def clear_screen() -> None:
    os.system("clear" if os.name != "nt" else "cls")


def animate_spinner(label: str, duration: float = 0.7) -> None:
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end_time = time.monotonic() + duration
    idx = 0
    while time.monotonic() < end_time:
        sys.stdout.write(f"\r{RED}{frames[idx % len(frames)]}{RESET} {CYAN}{label}{RESET}   ")
        sys.stdout.flush()
        time.sleep(0.06)
        idx += 1
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


def animate_bar(label: str, steps: int = 20) -> None:
    for i in range(1, steps + 1):
        filled = "█" * i
        empty = "░" * (steps - i)
        pct = int((i / steps) * 100)
        sys.stdout.write(f"\r{RED}[{BRIGHT_RED}{filled}{DIM}{empty}{RED}]{RESET} {pct:3d}% {WHITE}{label}{RESET}")
        sys.stdout.flush()
        time.sleep(0.025)
    sys.stdout.write("\n")
    sys.stdout.flush()


def print_header(subtitle: str = "") -> None:
    clear_screen()
    title_line = f"{RED}{BOLD}=== LOCKED FILES UNLOCKER ==={RESET}"
    sub_line = f"{CYAN}{subtitle}{RESET}" if subtitle else ""
    print(f"{title_line}  {sub_line}")
    print(f"{RED}{'-' * 76}{RESET}")
    for line in KALI_DRAGON:
        print(f"{RED}{line}{RESET}")
    print(f"{RED}{'-' * 76}{RESET}")


def show_policy_gate() -> None:
    print_header("Authorization & Privacy Policy")
    print(f"{YELLOW}{BOLD}[POLICY & WARNING — PROPER AUTHORIZATION ONLY]{RESET}")
    print(f"{WHITE}1. Authorized Use Only:{RESET} Only test files, ZIP archives, or folders you own or have")
    print(f"   explicit permission to access. Unauthorized cracking is strictly prohibited.")
    print(f"{WHITE}2. Local Privacy:{RESET} All checks and account records stay local in {CYAN}/root/accounts/user.data{RESET}.")
    print(f"   No target data or credentials are sent over any network.")
    print(f"{WHITE}3. Defensive Scope:{RESET} Designed for authorized recovery, audit testing, and file inspection.")
    choice = input(f"\n{YELLOW}Do you accept this Authorization & Privacy Policy? (y/n): {RESET}").strip().lower()
    if choice != "y":
        print(f"{RED}Policy not accepted. Exiting.{RESET}")
        sys.exit(0)
    animate_spinner("Policy verified. Loading security module", 0.5)


def ensure_account_dir() -> None:
    try:
        ACCOUNTS_DIR.mkdir(parents=True, exist_ok=True)
        os.chmod(ACCOUNTS_DIR, 0o700)
    except PermissionError:
        print(f"{RED}[ERROR] Cannot access {ACCOUNTS_DIR}. Run as root (sudo python3 ...).{RESET}")
        sys.exit(1)


def load_account_data() -> Optional[dict]:
    if not USER_DATA_FILE.exists():
        return None
    try:
        raw = USER_DATA_FILE.read_text(encoding="utf-8").strip()
        if not raw:
            return None
        return json.loads(raw)
    except Exception:
        return None


def save_account_data(data: dict) -> None:
    ensure_account_dir()
    USER_DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.chmod(USER_DATA_FILE, 0o600)


def create_single_account() -> dict:
    print_header("New User Registration (Single Account Only)")
    print(f"{YELLOW}No account found in {USER_DATA_FILE}. Only ONE account is permitted.{RESET}\n")
    while True:
        username = input(f"{CYAN}Create username: {RESET}").strip()
        if username:
            break
        print(f"{RED}Username cannot be empty.{RESET}")

    while True:
        password = input(f"{CYAN}Create password: {RESET}").strip()
        confirm = input(f"{CYAN}Confirm password: {RESET}").strip()
        if not password:
            print(f"{RED}Password cannot be empty.{RESET}")
        elif password != confirm:
            print(f"{RED}Passwords do not match. Try again.{RESET}")
        else:
            break

    account = {
        "username": username,
        "password": password,
        "failed_attempts": 0,
        "locked_until": 0.0,
    }
    save_account_data(account)
    animate_bar("Saving single account to /root/accounts/user.data", 16)
    print(f"{GREEN}Account created for '{username}'. (Password is not printed here; only shown via owner recovery if needed.){RESET}")
    time.sleep(1.0)
    return account


def handle_forgot_password_flow(account: dict) -> bool:
    print(f"\n{BRIGHT_RED}{BOLD}[WARNING] You have failed login 10 times!{RESET}")
    while True:
        ans = input(f"{YELLOW}Did you forget your password? (y/n): {RESET}").strip().lower()
        if ans == "y":
            owner_ans = input(f"{CYAN}Verification required — Who is the owner? {RESET}").strip()
            if owner_ans == OWNER_VERIFICATION_NAME:
                animate_spinner("Verifying owner identity", 0.6)
                print(f"\n{GREEN}{BOLD}Owner verified ({OWNER_VERIFICATION_NAME}).{RESET}")
                print(f"{WHITE}Account Username:{RESET} {CYAN}{account.get('username', '')}{RESET}")
                print(f"{WHITE}Account Password:{RESET} {YELLOW}{account.get('password', '')}{RESET}")
                account["failed_attempts"] = 0
                account["locked_until"] = 0.0
                save_account_data(account)
                input(f"\n{CYAN}Press Enter to return to login...{RESET}")
                return True
            else:
                print(f"{RED}Owner verification failed. Expected exact owner name.{RESET}")
                return False
        elif ans == "n":
            lock_until = time.time() + LOCKOUT_SECONDS
            account["locked_until"] = lock_until
            save_account_data(account)
            print(f"\n{RED}{BOLD}Account locked for 2 hours.{RESET}")
            print(f"{DIM}(Note: This 2-hour lock ends early if {USER_DATA_FILE} is deleted/removed.){RESET}")
            return False
        else:
            print(f"{RED}Please enter 'y' or 'n'.{RESET}")


def login_gate() -> None:
    ensure_account_dir()
    account = load_account_data()
    if account is None:
        account = create_single_account()

    while True:
        # Re-read user.data each loop so deleting /root/accounts/user.data ends the 2h timer immediately
        current = load_account_data()
        if current is None:
            print(f"\n{YELLOW}{USER_DATA_FILE} is missing/cleared. Lock timer ended; registering new single account.{RESET}")
            time.sleep(1.0)
            account = create_single_account()
            current = account

        now = time.time()
        locked_until = float(current.get("locked_until", 0.0))
        if locked_until > now:
            remaining = int(locked_until - now)
            hrs = remaining // 3600
            mins = (remaining % 3600) // 60
            secs = remaining % 60
            print_header("Account Locked (2-Hour Cooldown)")
            print(f"{RED}{BOLD}Login locked due to 10 failed attempts.{RESET}")
            print(f"{YELLOW}Time remaining: {hrs:02d}h {mins:02d}m {secs:02d}s{RESET}")
            print(f"{DIM}Delete {USER_DATA_FILE} to clear the lock early.{RESET}")
            time.sleep(2.0)
            continue

        print_header("Single-Account Login")
        print(f"{DIM}Account store: {USER_DATA_FILE} (Single account only){RESET}\n")
        u_in = input(f"{CYAN}Username: {RESET}").strip()
        p_in = input(f"{CYAN}Password: {RESET}").strip()
        animate_spinner("Checking credentials", 0.4)

        if u_in == current.get("username") and p_in == current.get("password"):
            current["failed_attempts"] = 0
            current["locked_until"] = 0.0
            save_account_data(current)
            print(f"\n{GREEN}{BOLD}Login successful! Welcome, {u_in}.{RESET}")
            time.sleep(0.8)
            return

        fails = int(current.get("failed_attempts", 0)) + 1
        current["failed_attempts"] = fails
        save_account_data(current)
        print(f"\n{RED}Invalid credentials. Failed attempts: {fails}/{MAX_FAILED_ATTEMPTS}{RESET}")

        if fails >= MAX_FAILED_ATTEMPTS:
            handle_forgot_password_flow(current)
        else:
            time.sleep(0.8)


# ==============================================================================
# 10 PASSWORD / PASSPHRASE RECOVERY & TESTING METHODS FOR ZIP, FOLDER & TXT
# ==============================================================================
def test_candidate_against_target(target: Path, candidate: str) -> bool:
    """Test a single candidate password/passphrase against a ZIP, TXT, or folder."""
    if target.is_file() and target.suffix.lower() == ".zip":
        try:
            with zipfile.ZipFile(target, "r") as zf:
                names = zf.namelist()
                if not names:
                    return False
                first_member = names[0]
                with zf.open(first_member, pwd=candidate.encode("utf-8", errors="ignore")) as member:
                    member.read(64)
            return True
        except Exception:
            return False

    if target.is_file():
        try:
            raw_text = target.read_text(encoding="utf-8", errors="ignore").strip()
        except Exception:
            return False
        # Format 1: SHA256:<hex_digest>
        m_sha = re.search(r"SHA256:([0-9a-fA-F]{64})", raw_text)
        if m_sha:
            digest = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
            return digest.lower() == m_sha.group(1).lower()
        # Format 2: PASS_B64:<base64_str> or KEY:<literal>
        m_b64 = re.search(r"PASS_B64:([A-Za-z0-9+/=]+)", raw_text)
        if m_b64:
            try:
                decoded = base64.b64decode(m_b64.group(1)).decode("utf-8", errors="ignore")
                return decoded == candidate
            except Exception:
                return False
        m_key = re.search(r"(?:PASSWORD|PASS|KEY)\s*[:=]\s*([^\s\r\n]+)", raw_text, re.IGNORECASE)
        if m_key:
            return m_key.group(1) == candidate
        return candidate in raw_text.splitlines()

    if target.is_dir():
        # For a folder, test candidate against any .zip or password-hint/hash .txt inside it
        for child in sorted(target.rglob("*")):
            if child.is_file() and child.suffix.lower() in {".zip", ".txt"}:
                if test_candidate_against_target(child, candidate):
                    return True
        return False

    return False


def method_1_common_passwords() -> Iterable[str]:
    common = [
        "123456", "password", "12345678", "qwerty", "abc123", "111111", "123123",
        "admin", "letmein", "welcome", "monkey", "dragon", "shadow", "kali",
        "root", "toor", "pass1234", "password1", "iloveyou", "sunshine",
    ]
    return common


def method_2_custom_wordlist() -> Iterable[str]:
    wl_path = input(f"{CYAN}Enter path to wordlist file (.txt): {RESET}").strip()
    p = Path(wl_path)
    if not p.is_file():
        print(f"{RED}Wordlist not found; falling back to built-in sample list.{RESET}")
        return method_1_common_passwords()
    words: List[str] = []
    with p.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.rstrip("\r\n")
            if w:
                words.append(w)
    return words


def method_3_case_mutations(base_words: List[str]) -> Iterable[str]:
    seen = set()
    for w in base_words:
        variants = {w, w.lower(), w.upper(), w.capitalize(), w.swapcase()}
        for v in variants:
            if v not in seen:
                seen.add(v)
                yield v


def method_4_leetspeak_substitution(base_words: List[str]) -> Iterable[str]:
    leet_map = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$", "t": "7"})
    seen = set()
    for w in base_words:
        for cand in {w, w.capitalize(), w.translate(leet_map), w.capitalize().translate(leet_map)}:
            if cand not in seen:
                seen.add(cand)
                yield cand


def method_5_common_suffix_append(base_words: List[str]) -> Iterable[str]:
    suffixes = ["", "!", "1", "12", "123", "123!", "@123", "2024", "2025", "2026", "#1", "99"]
    seen = set()
    for w in base_words:
        for s in suffixes:
            cand = f"{w}{s}"
            if cand not in seen:
                seen.add(cand)
                yield cand


def method_6_common_prefix_prepend(base_words: List[str]) -> Iterable[str]:
    prefixes = ["", "my", "the", "super", "kali_", "root_", "123_", "01_"]
    seen = set()
    for w in base_words:
        for pre in prefixes:
            cand = f"{pre}{w}"
            if cand not in seen:
                seen.add(cand)
                yield cand


def method_7_numeric_pin_range() -> Iterable[str]:
    start_s = input(f"{CYAN}Start numeric PIN/code (default 0): {RESET}").strip() or "0"
    end_s = input(f"{CYAN}End numeric PIN/code (default 9999): {RESET}").strip() or "9999"
    width_s = input(f"{CYAN}Zero-pad width (default 4, 0 for none): {RESET}").strip() or "4"
    try:
        start_n = int(start_s)
        end_n = int(end_s)
        width_n = int(width_s)
    except ValueError:
        start_n, end_n, width_n = 0, 9999, 4
    if end_n - start_n > 200000:
        end_n = start_n + 200000
    for n in range(start_n, end_n + 1):
        yield f"{n:0{width_n}d}" if width_n > 0 else str(n)


def method_8_year_and_date_patterns(base_words: List[str]) -> Iterable[str]:
    years = [str(y) for y in range(1990, 2028)]
    months_days = ["0101", "1225", "0612", "1206", "0214", "1031"]
    for y in years:
        yield y
        for w in base_words[:10]:
            yield f"{w}{y}"
            yield f"{y}{w}"
    for md in months_days:
        yield md
        for y in ["2024", "2025", "2026"]:
            yield f"{md}{y}"


def method_9_bruteforce_charset() -> Iterable[str]:
    charset_choice = input(f"{CYAN}Charset (1=lowercase, 2=alnum, 3=printable symbols) [default 1]: {RESET}").strip() or "1"
    max_len_s = input(f"{CYAN}Max length (1-5 recommended) [default 3]: {RESET}").strip() or "3"
    try:
        max_len = max(1, min(6, int(max_len_s)))
    except ValueError:
        max_len = 3

    if charset_choice == "2":
        chars = string.ascii_lowercase + string.digits
    elif charset_choice == "3":
        chars = string.ascii_lowercase + string.digits + "!@#$%"
    else:
        chars = string.ascii_lowercase

    for length in range(1, max_len + 1):
        for tup in itertools.product(chars, repeat=length):
            yield "".join(tup)


def method_10_target_token_combinator(target: Path) -> Iterable[str]:
    """Extract words/tokens from target name, parent folder name, or readable text."""
    tokens: List[str] = []
    for part in re.split(r"[^A-Za-z0-9]+", target.stem + "_" + target.parent.name):
        if len(part) >= 2:
            tokens.append(part.lower())
    if target.is_file() and target.suffix.lower() == ".txt":
        try:
            sample = target.read_text(encoding="utf-8", errors="ignore")[:2000]
            for w in re.findall(r"[A-Za-z0-9_@#!-]{3,24}", sample):
                tokens.append(w)
        except Exception:
            pass
    if not tokens:
        tokens = ["secret", "locked", "archive", "backup", "folder"]

    seen = set()
    for t in tokens[:40]:
        for cand in [t, t.capitalize(), f"{t}123", f"{t}!", f"{t}2026"]:
            if cand not in seen:
                seen.add(cand)
                yield cand


METHODS: Dict[int, Tuple[str, str]] = {
    1: ("Common Password Dictionary", "Tests high-frequency passwords against ZIP/TXT/folder"),
    2: ("Custom Wordlist Attack", "Reads candidate passwords from a user-supplied .txt wordlist"),
    3: ("Case-Variation Mutation", "Tests lower, UPPER, Capitalize, and sWAPcASE variants"),
    4: ("Leetspeak Substitution", "Applies @/3/1/0/$/7 character substitutions"),
    5: ("Common Suffix Appender", "Appends digits and symbols (123, !, @123, 2026)"),
    6: ("Common Prefix Prepender", "Prepends common prefixes (my, the, kali_, root_)"),
    7: ("Numeric PIN / Code Sweep", "Tests numeric ranges and zero-padded PIN codes"),
    8: ("Year & Date Pattern Generator", "Tests years (1990-2027), dates, and word+year combos"),
    9: ("Bounded Charset Brute-Force", "Enumerates short character combinations up to chosen length"),
    10: ("Target Metadata & Token Combinator", "Derives candidates from file/folder names and text tokens"),
}


def run_attack_method(method_id: int, target_path: Path) -> None:
    name, desc = METHODS[method_id]
    print(f"\n{RED}{BOLD}[Method {method_id:02d}/10] {name}{RESET} — {DIM}{desc}{RESET}")
    print(f"{WHITE}Target:{RESET} {CYAN}{target_path}{RESET}")

    base_sample = list(method_1_common_passwords())
    if method_id == 1:
        candidates = method_1_common_passwords()
    elif method_id == 2:
        candidates = method_2_custom_wordlist()
    elif method_id == 3:
        candidates = method_3_case_mutations(base_sample)
    elif method_id == 4:
        candidates = method_4_leetspeak_substitution(base_sample)
    elif method_id == 5:
        candidates = method_5_common_suffix_append(base_sample)
    elif method_id == 6:
        candidates = method_6_common_prefix_prepend(base_sample)
    elif method_id == 7:
        candidates = method_7_numeric_pin_range()
    elif method_id == 8:
        candidates = method_8_year_and_date_patterns(base_sample)
    elif method_id == 9:
        candidates = method_9_bruteforce_charset()
    else:
        candidates = method_10_target_token_combinator(target_path)

    animate_spinner(f"Running Method {method_id:02d}", 0.45)
    tested = 0
    for cand in candidates:
        tested += 1
        if tested % 250 == 0:
            sys.stdout.write(f"\r{DIM}Tested {tested} candidates... current: {cand[:20]:<20}{RESET}")
            sys.stdout.flush()
        if test_candidate_against_target(target_path, cand):
            sys.stdout.write("\r\033[K")
            print(f"{GREEN}{BOLD}[MATCH FOUND] Password/Passphrase: '{cand}' (after {tested} attempts){RESET}")
            return

    sys.stdout.write("\r\033[K")
    print(f"{YELLOW}[NO MATCH] Tested {tested} candidates with Method {method_id:02d}; password not found.{RESET}")


def main() -> None:
    if os.geteuid() != 0:
        print(f"{YELLOW}[NOTICE] Recommended to run as root so {USER_DATA_FILE} is accessible.{RESET}")
        time.sleep(0.8)

    show_policy_gate()
    login_gate()

    target_str = input(f"\n{CYAN}Enter target locked file/folder path (.zip, .txt, or directory): {RESET}").strip()
    target_path = Path(os.path.expanduser(target_str)) if target_str else Path(".")

    while True:
        print_header("10 Unlock / Password-Test Methods")
        print(f"{WHITE}Current Target:{RESET} {YELLOW}{target_path}{RESET} {'(EXISTS)' if target_path.exists() else '(NOT FOUND)'}\n")
        for mid in range(1, 11):
            m_name, m_desc = METHODS[mid]
            print(f"  {RED}[{mid:02d}]{RESET} {WHITE}{m_name:<34}{RESET} {DIM}- {m_desc}{RESET}")
        print(f"  {CYAN}[T]{RESET}  Change target file/folder path")
        print(f"  {CYAN}[A]{RESET}  Run all 10 methods sequentially on target")
        print(f"  {RED}[00]{RESET} Exit")

        choice = input(f"\n{CYAN}Select option: {RESET}").strip().lower()
        if choice in {"0", "00", "exit", "q"}:
            animate_spinner("Exiting Locked Files Unlocker", 0.4)
            print(f"{GREEN}Exited safely.{RESET}")
            break
        elif choice == "t":
            new_t = input(f"{CYAN}New target path (.zip, .txt, or folder): {RESET}").strip()
            if new_t:
                target_path = Path(os.path.expanduser(new_t))
        elif choice == "a":
            if not target_path.exists():
                print(f"{RED}Target path does not exist: {target_path}{RESET}")
            else:
                for mid in range(1, 11):
                    run_attack_method(mid, target_path)
            input(f"\n{CYAN}Press Enter to continue...{RESET}")
        elif choice.isdigit() and 1 <= int(choice) <= 10:
            if not target_path.exists():
                print(f"{RED}Target path does not exist: {target_path}{RESET}")
            else:
                run_attack_method(int(choice), target_path)
            input(f"\n{CYAN}Press Enter to continue...{RESET}")
        else:
            print(f"{RED}Invalid selection.{RESET}")
            time.sleep(0.6)


if __name__ == "__main__":
    main()
