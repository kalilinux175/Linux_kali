<p align="center">
  <img src="assets/banner.png" width="100%" alt="THE SHADOW">
</p>
◈ THE SHADOW

OSINT, Defensive Security & Kali Linux System Maintenance Console

About The Project

THE SHADOW is a Python-based OSINT (Open Source Intelligence), defensive security, and Linux system maintenance console built for the terminal. It combines public information gathering, cryptographic and data analysis utilities, and an interactive Kali Linux Repair & Display Fix Suite inside a single Arch/Kali-inspired CLI interface.

Built for educational purposes, cybersecurity learning, system administration, and authorized research.

Tool Categories (60+ Tools Across 7 Categories)

#

Category

Included Capabilities & Examples

01

Network & DNS

IPv4/IPv6 lookup, public IP detection, geolocation & ASN/ISP metadata, Google Maps links, DNS over HTTPS, RDAP, CIDR calculator, host diagnostics

02

Web & Profiles

Username checker across 15+ public platforms, HTTP header audit, TLS inspector, redirect tracer

03

Phone Metadata

Number validation, E.164/RFC3966/international/national formatting, country/region detection, carrier label, timezone lookup, line-type classification (mobile, fixed-line, VoIP)

04

Crypto & Encoding

File/text hashing, Base64, JWT decoder, password strength analyzer, HMAC generator

05

Data & Text

Timestamp converter, regex tester, IOC extractor, URL/IP defanger

06

System & Session

USB device inventory, localhost server, active/listening ports monitor, session report export

07

Kali System & Display Repair

Interactive & automated troubleshooting for display/GUI black screens (lightdm, kali-desktop-xfce, xorg), stuck apt/dpkg locks, official kali-rolling repository restoration, expired GPG keyrings (NO_PUBKEY/EXPKEYSIG), NetworkManager & DNS fallback, Wi-Fi monitor/managed mode reset, GRUB/initramfs rebuilds, VM guest tools (VirtualBox/VMware/QEMU), PipeWire audio, NTP clock sync, and disk cleanup

Detailed Feature Breakdown

01. IP & Network Intelligence

IPv4 and IPv6 address validation and public IP detection

Approximate country, region, continent, city, and coordinates with Google Maps links

ISP, organization, ASN, and timezone metadata

DNS over HTTPS queries, RDAP lookups, CIDR subnetting, and TCP/DNS host diagnostics

02. Web & Username Search

Check public profile URLs across 15 platforms:

GitHub

GitLab

Reddit

Instagram

TikTok

X (Twitter)

Pinterest

Twitch

YouTube

Medium

Dev.to

Behance

Dribbble

SoundCloud

Keybase

(Note: Automated HTTP responses are not proof that an account belongs to a specific person. Always verify results manually.)

03. Phone Number Metadata Toolkit

Validation, possible length verification, and international dialability checks

International, national, E.164, and RFC3966 formatting

Country calling code, region code, geographic description, carrier name, and timezone lookup

Classification for mobile, fixed-line, VoIP, and national significant numbers/extensions

04. Kali Linux System, Display & Hardware Repair Suite

Built-in maintenance module designed specifically for Kali and Debian-based environments (requires sudo for system-level repairs):

Display & GUI Recovery: Reinstalls and reconfigures lightdm, kali-desktop-xfce, and xorg to resolve black screens or login loops.

APT / DPKG & Repository Repair: Clears stuck package locks, runs dpkg --configure -a and apt-get install -f, restores official kali-rolling sources, and refreshes the Kali archive GPG keyring.

Network & Wi-Fi Reset: Restarts NetworkManager, configures fallback DNS (1.1.1.1 / 8.8.8.8), unblocks rfkill, and resets wireless adapters from monitor mode back to managed mode.

Boot, VM & Hardware Fixes: Rebuilds initramfs and GRUB, installs matching VM guest additions (virtualbox-guest-x11, open-vm-tools-desktop, spice-vdagent), restarts pipewire/wireplumber audio, syncs NTP time, and frees disk space.

05. Terminal Interface & Controls

Arch/Kali-inspired ASCII branding with animated startup screen (recommended terminal height: 36+ rows)

Color-coded interactive numbered menus with built-in test data and per-tool documentation

Input

Action

NN

Run tool NN with your own input

NNt

Run tool NN with built-in test data

98

Self-test every tool in the current category (global on main menu)

99

View help for every tool (99 05 = help for tool 05 only)

00

Back / Exit

Installation

Requirements

Python 3.9+ (Python 3.10 or newer recommended)

Internet connection

sudo privileges (optional; required only when running Category 07 Kali System & Display repairs)

Kali / Debian Linux Installation

git clone YOUR_REPOSITORY_URL
cd THE-SHADOW
pip install -r requirements.txt
python3 the_shadow.py


(To use the Kali System & Display Repair tools with full system permissions, launch with sudo python3 the_shadow.py.)

Arch Linux Installation

sudo pacman -S python python-pip git
git clone YOUR_REPOSITORY_URL
cd THE-SHADOW
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python the_shadow.py


Dependencies

Package

Purpose

requests

HTTP requests, DNS-over-HTTPS, and public API communication

phonenumbers

Phone number parsing, validation, and metadata extraction

json, os, subprocess, time

Standard library modules for JSON parsing, terminal UI, and Kali system diagnostics

Project Information

Information

Details

Project

THE SHADOW

Release

v3.1 NIGHTFALL

Developer

Elijah Atienza

Company

tokemekiai

Stand / Position

CEO

Language

Python 3 / Bash

Platform

Kali Linux / Debian / Arch Linux CLI

Category

OSINT, Defensive Security & System Repair Toolkit

GitHub Repository Metadata

Description: OSINT, defensive security & Kali Linux system repair console: 60+ tools for DNS, web, phone metadata, crypto, data analysis, and display/system recovery.

Topics: osint cybersecurity kali-linux python terminal cli dns blue-team security-tools phonenumbers linux-repair

Scope, Limits & Disclaimer

THE SHADOW is intended strictly for educational purposes, system administration, authorized cybersecurity research, and analysis of publicly available information.

Uses public information services, public profile URLs, and local system utilities only.

Phone analysis provides public metadata only; it does not reveal subscriber identity, live GPS location, or device activity.

IP geolocation is approximate and identifies a network block rather than an exact person or residence.

Host diagnostics perform standard DNS and TCP connect checks; only test systems you own or have explicit authorization to test.

Contains no brute-force, exploitation, or private-data harvesting features.

The developer is not responsible for misuse of this software.

Credits

Developed by Elijah Atienza

Company: tokemekiai • Position: CEO

"Not everything hidden is impossible to find. Sometimes, you just need to know where to look."

THE SHADOW

See the public. Understand the data. Respect the privacy.

© 2026 Elijah Atienza | tokemekiai
