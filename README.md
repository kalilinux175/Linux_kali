# Phoneinfo
# ◈ THE SHADOW
### Advanced OSINT & Public Information Toolkit

<p align="center">
  **Made By: Elijah Atienza**  
  **Company: tokemekiai**  
  **Stand: CEO**
</p>

---
<p align="center">
  <img src="assets/banner.png" width="100%" alt="THE SHADOW">
</p>
## About The Project

**THE SHADOW** is a Python-based OSINT (Open Source Intelligence) toolkit designed to collect and analyze publicly available information through a clean, Arch Linux-inspired terminal interface.

It combines IP information lookup, phone number metadata analysis, public username checking, and network information into one organized application.

Built for educational purposes, cybersecurity learning, and authorized research.

## Features

### 01. IP Address Information
- IP address validation
- IPv4 and IPv6 support
- Approximate country and city information
- Region and continent information
- Approximate geographical coordinates
- ISP and organization information
- ASN information
- Timezone information
- Google Maps coordinates link

### 02. Public IP Information
- Detect your public IP address
- Retrieve your IP using an external API

### 03. Phone Number Toolkit
- Phone number validation
- Possible number length checking
- International number formatting
- National number formatting
- E.164 formatting
- RFC3966 formatting
- Country calling code detection
- Region code detection
- Geographic numbering description
- Carrier name information
- Possible timezone information
- Mobile and fixed-line classification
- VoIP and other number-type classification
- National significant number
- Extension detection
- International dialability checking

### 04. Username Search
Check public profile URLs across 15 platforms:

1. GitHub
2. GitLab
3. Reddit
4. Instagram
5. TikTok
6. X (Twitter)
7. Pinterest
8. Twitch
9. YouTube
10. Medium
11. Dev.to
12. Behance
13. Dribbble
14. SoundCloud
15. Keybase

*Note: Automated URL responses are not proof that an account exists. Verify results manually.*

### 05. Terminal Interface
- Arch Linux-inspired ASCII branding
- Animated startup loading screen
- Automatic terminal clearing
- Numbered interactive menus
- Colored terminal output
- Error handling
- Simple navigation

---

## Installation

### Requirements

- Python 3.10 or newer recommended
- Internet connection
- pip package manager

### Step 1 — Clone Repository

```bash
git clone YOUR_REPOSITORY_URL
cd THE-SHADOW
```

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3 — Launch The Shadow

```bash
python the_shadow.py
```

### Arch Linux Installation

```bash
sudo pacman -S python python-pip git
```

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python the_shadow.py
```

---

## Dependencies

| Package | Purpose |
|---|---|
| requests | HTTP requests and API communication |
| phonenumbers | Phone number analysis |
| json | JSON data handling |
| os | Terminal and system operations |
| time | Loading animations and delays |

---

## Project Information

| Information | Details |
|---|---|
| Project | THE SHADOW |
| Version | 2.0 |
| Developer | Elijah Atienza |
| Company | tokemekiai |
| Position | CEO |
| Language | Python |
| Interface | Terminal / CLI |
| Category | OSINT Toolkit |

---

## Disclaimer

THE SHADOW is intended for educational purposes, authorized cybersecurity research, and analysis of publicly available information.

- Do not use this tool to harass, stalk, threaten, or invade another person's privacy.
- Only investigate information you are authorized to access.
- IP geolocation is approximate and does not identify an exact person or residence.
- Phone number analysis does not provide live GPS tracking, private subscriber records, or personal identity.
- Respect applicable privacy laws and platform terms of service.

The developer is not responsible for misuse of this software.

---

## Credits

**Developed by Elijah Atienza**

Company: **tokemekiai**

Position: **CEO**

> "Not everything hidden is impossible to find. Sometimes, you just need to know where to look."

---

### THE SHADOW
**See the public. Understand the data. Respect the privacy.**

`© 2026 Elijah Atienza | tokemekiai`
