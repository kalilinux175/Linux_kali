<p align="center">
  <img src="assets/banner.gif" width="100%" alt="THE SHADOW">
</p>
◈ THE SHADOW

OSINT, Defensive Security & Kali Linux System Maintenance Console

About The Project

THE SHADOW is a Python-based OSINT (Open Source Intelligence), defensive security, and Linux system maintenance console built for the terminal. It combines public information gathering, cryptographic and data analysis utilities, and an interactive Kali Linux Repair & Display Fix Suite inside a single Arch/Kali-inspired CLI interface.


<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#080d12">
<meta name="description" content="THE SHADOW — OSINT, defensive security and Kali Linux system maintenance console. 60+ tools across seven categories.">
<title>THE SHADOW — v3.1 NIGHTFALL</title>
<style>
:root{color-scheme:dark;--bg:#080d12;--panel:#0d151d;--panel2:#111d27;--line:#233744;--text:#e5edf2;--muted:#91a5b1;--soft:#607784;--green:#55f2ad;--cyan:#61d9f5;--amber:#f2c879;--red:#ff8493;--mono:ui-monospace,"SFMono-Regular",Consolas,monospace;--sans:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;--max:1160px}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:88px}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 var(--sans)}
body:before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:radial-gradient(ellipse at 12% 0%,rgba(85,242,173,.08),transparent 35rem),radial-gradient(ellipse at 90% 22%,rgba(97,217,245,.06),transparent 32rem),linear-gradient(rgba(255,255,255,.015) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.015) 1px,transparent 1px);background-size:auto,auto,42px 42px,42px 42px}
a{color:inherit;text-decoration:none}button,input{font:inherit}button{cursor:pointer}:focus-visible{outline:2px solid var(--cyan);outline-offset:3px}.container{width:min(var(--max),calc(100% - 42px));margin:auto}.mono{font-family:var(--mono)}.muted{color:var(--muted)}
.topbar{position:sticky;top:0;z-index:20;background:rgba(8,13,18,.9);backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}.nav{min-height:70px;display:flex;align-items:center;justify-content:space-between;gap:20px}.brand{display:flex;align-items:center;gap:10px;font:800 .95rem var(--mono);letter-spacing:.12em}.mark{display:grid;place-items:center;width:34px;height:34px;border:1px solid #397b63;border-radius:10px;color:var(--green);background:#0d2019}.brand b{color:var(--green)}.navlinks{display:flex;gap:22px;align-items:center;color:var(--muted);font-size:.82rem}.navlinks a:hover{color:var(--green)}.navright{display:flex;gap:9px;align-items:center}.menu{display:none;border:1px solid var(--line);border-radius:9px;background:var(--panel);padding:8px 11px;color:var(--text)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:43px;padding:0 16px;border:1px solid var(--line);border-radius:9px;background:var(--panel);font:700 .78rem var(--mono);transition:.2s}.btn:hover{transform:translateY(-2px);border-color:var(--cyan)}.btn.primary{background:var(--green);border-color:var(--green);color:#06140e}.btn.primary:hover{background:#7af8bf}
.hero{padding:90px 0 62px}.hero-grid{display:grid;grid-template-columns:1.2fr .8fr;gap:46px;align-items:center}.pill{display:inline-flex;align-items:center;gap:9px;border:1px solid var(--line);border-radius:99px;padding:6px 11px;color:var(--muted);font:.7rem var(--mono)}.dot{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 10px var(--green)}.eyebrow{color:var(--green);font:700 .7rem var(--mono);letter-spacing:.16em;text-transform:uppercase}.hero h1{font-size:clamp(3.5rem,9vw,6.6rem);line-height:.92;letter-spacing:-.08em;margin:22px 0 16px}.hero h1 span{color:var(--green)}.hero p{max-width:670px;color:var(--muted);font-size:1.05rem}.hero p strong{color:var(--text)}.actions{display:flex;flex-wrap:wrap;gap:11px;margin-top:26px}.tiny{margin-top:18px;color:var(--soft);font: .68rem var(--mono);letter-spacing:.08em}
.console{padding:22px;border:1px solid var(--line);border-radius:17px;background:linear-gradient(145deg,#111d27,#0a1117);box-shadow:0 24px 65px #0005}.console-head,.console-foot{display:flex;justify-content:space-between;gap:10px;color:var(--soft);font:.67rem var(--mono)}.console-head{padding-bottom:15px;border-bottom:1px solid var(--line)}.ready{color:var(--green)}.bars{display:grid;gap:17px;padding:23px 0}.barrow{display:grid;grid-template-columns:86px 1fr 25px;gap:10px;align-items:center;font:.72rem var(--mono)}.barrow span{color:var(--muted)}.track{height:6px;border-radius:9px;background:#1b2a34;overflow:hidden}.track i{display:block;height:100%;background:linear-gradient(90deg,var(--green),var(--cyan));border-radius:9px}.barrow b{font-weight:500}.console-foot{border-top:1px solid var(--line);padding-top:14px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:45px}.stat{padding:16px 18px;border:1px solid var(--line);border-radius:12px;background:#0d151dcc}.stat b{display:block;color:var(--green);font:700 1.7rem var(--mono)}.stat span{color:var(--muted);font-size:.75rem}
.banner{padding:0 0 24px}.banner img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:13px}
.section{padding:76px 0}.head{max-width:760px;margin-bottom:28px}.head h2{font-size:clamp(1.8rem,4vw,2.65rem);letter-spacing:-.045em;line-height:1.12;margin:11px 0}.head p{color:var(--muted);margin:0}.surface{border:1px solid var(--line);border-radius:14px;background:#0d151ddd}.aboutgrid{display:grid;grid-template-columns:1fr 1fr;gap:16px}.aboutbox{padding:25px}.aboutbox h3{margin:0 0 9px;font-size:1.05rem}.aboutbox p{margin:0;color:var(--muted);font-size:.9rem}.terminal{overflow:hidden;border:1px solid #29404b;border-radius:14px;background:#070c10}.termhead{display:flex;align-items:center;gap:7px;padding:12px 15px;border-bottom:1px solid #1c303a;background:#0c151c}.traffic{width:9px;height:9px;border-radius:50%;background:#f17d7d}.traffic:nth-child(2){background:#e9c16d}.traffic:nth-child(3){background:#65d99c}.termname{margin-left:8px;color:var(--soft);font:.68rem var(--mono)}pre{margin:0;white-space:pre-wrap;overflow:auto}.termbody{padding:20px;color:var(--muted);font:.75rem/1.9 var(--mono)}.green{color:var(--green)}.cyan{color:var(--cyan)}.amber{color:var(--amber)}
.toolbar{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:22px 0 16px}.search{min-width:230px;flex:1;padding:12px 14px;border:1px solid var(--line);border-radius:9px;background:var(--panel);color:var(--text)}.filters{display:flex;flex-wrap:wrap;gap:7px}.filter,.tab{padding:9px 12px;border:1px solid var(--line);border-radius:99px;background:transparent;color:var(--muted);font:.7rem var(--mono)}.filter[aria-pressed=true],.tab[aria-selected=true]{background:var(--green);color:#06140e;border-color:var(--green)}
.categorygrid{display:grid;grid-template-columns:repeat(3,1fr);gap:13px}.cat{padding:20px;border:1px solid var(--line);border-radius:13px;background:linear-gradient(145deg,#111d27,#0b1218);transition:.2s}.cat:hover{transform:translateY(-3px);border-color:#397b63}.cat[hidden]{display:none}.cat .num{color:var(--green);font:.68rem var(--mono);letter-spacing:.1em}.cat h3{font-size:1rem;margin:9px 0 7px}.cat p{color:var(--muted);font-size:.82rem;margin:0}.cat small{display:block;color:var(--cyan);font:.65rem var(--mono);margin-top:12px}.empty{display:none;padding:22px;border:1px dashed var(--line);border-radius:10px;color:var(--muted);text-align:center}
.detailgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:13px}.detail{padding:21px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}.detail .num{color:var(--cyan);font:.67rem var(--mono)}.detail h3{margin:7px 0;font-size:1rem}.detail p{margin:0;color:var(--muted);font-size:.83rem}.platforms{display:flex;flex-wrap:wrap;gap:8px;margin-top:15px}.platform{padding:7px 10px;border:1px solid var(--line);border-radius:7px;background:var(--panel2);color:var(--muted);font:.7rem var(--mono)}
.list{margin:10px 0 0;padding-left:19px;color:var(--muted);font-size:.84rem}.list li{padding:3px 0}.repairgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:13px}.repair{padding:21px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}.repair h3{margin:0 0 8px;font-size:.98rem}.repair p{margin:0;color:var(--muted);font-size:.83rem}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px}table{width:100%;border-collapse:collapse;min-width:560px;font-size:.82rem}th,td{text-align:left;padding:13px 15px;border-bottom:1px solid var(--line)}th{background:var(--panel2);color:var(--cyan);font:700 .68rem var(--mono);letter-spacing:.08em;text-transform:uppercase}td:first-child{color:var(--green);font-family:var(--mono)}tr:last-child td{border:0}
.install{overflow:hidden}.tabs{display:flex;gap:7px;padding:10px;border-bottom:1px solid var(--line);background:var(--panel2)}.tab{border-radius:7px}.codehead{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line);color:var(--soft);font:.67rem var(--mono)}.copy{border:1px solid var(--line);border-radius:7px;padding:6px 9px;background:transparent;color:var(--cyan);font:.68rem var(--mono)}.install pre{padding:20px;color:#b8f5d7;background:#070c10;font:.77rem/1.85 var(--mono)}
.note{display:flex;gap:12px;margin-top:14px;padding:16px;border:1px solid #66542f;border-radius:11px;background:#f2c8790b;color:var(--muted);font-size:.81rem}.note strong{color:var(--amber)}
.projectgrid{display:grid;grid-template-columns:1fr 1fr;gap:15px}.projectbox{padding:23px}.projectbox h3{margin:0 0 14px}.infolist{display:grid;gap:9px}.inforow{display:flex;justify-content:space-between;gap:14px;padding-bottom:8px;border-bottom:1px solid var(--line);font-size:.8rem}.inforow span:first-child{color:var(--muted)}.inforow span:last-child{text-align:right}
.disclaimer{padding:23px;border:1px solid #70404a;border-radius:13px;background:#ff84930a}.disclaimer h3{margin:0 0 10px;color:var(--red)}.disclaimer ul{margin:0;padding-left:19px;color:var(--muted);font-size:.83rem}.disclaimer li{padding:3px 0}
.quote{text-align:center;padding:36px 18px;color:var(--green);font-size:1.15rem}.quote small{display:block;margin-top:10px;color:var(--muted);font-size:.78rem}
footer{border-top:1px solid var(--line);padding:30px 0;color:var(--soft);font-size:.76rem}.foot{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.foot b{color:var(--green);font-family:var(--mono);letter-spacing:.1em}
#toast{position:fixed;bottom:22px;left:50%;transform:translate(-50%,20px);opacity:0;pointer-events:none;background:#10251c;color:var(--green);border:1px solid var(--green);border-radius:8px;padding:10px 14px;font:.72rem var(--mono);transition:.2s;z-index:40}#toast.show{opacity:1;transform:translate(-50%,0)}
.reveal{opacity:0;transform:translateY(14px);transition:.5s}.reveal.visible{opacity:1;transform:none}
@media(max-width:900px){.hero-grid{grid-template-columns:1fr;gap:30px}.categorygrid{grid-template-columns:repeat(2,1fr)}.navlinks{gap:13px}}
@media(max-width:680px){.container{width:calc(100% - 30px)}.section{padding:58px 0}.hero{padding:65px 0 48px}.nav{min-height:63px}.menu{display:block}.navlinks{display:none;position:absolute;top:62px;left:0;right:0;padding:18px 22px;background:#080d12;border-bottom:1px solid var(--line);flex-direction:column;align-items:flex-start}.navlinks.open{display:flex}.navright>.btn{display:none}.stats{grid-template-columns:repeat(2,1fr);margin-top:30px}.aboutgrid,.projectgrid{grid-template-columns:1fr}.categorygrid,.detailgrid,.repairgrid{grid-template-columns:1fr}.hero h1{font-size:clamp(3.5rem,17vw,5rem)}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}.reveal{opacity:1;transform:none}}
</style>
</head>
<body>
<header class="topbar"><div class="container nav">
<a class="brand" href="#top"><span class="mark">◈</span><span>THE<b>_</b>SHADOW</span></a>
<nav class="navlinks" id="navlinks" aria-label="Main navigation">
<a href="#about">About</a><a href="#categories">Categories</a><a href="#features">Features</a><a href="#repair">Kali repair</a><a href="#install">Install</a><a href="#project">Project info</a><a href="https://github.com/kalilinux175/Linux_kali" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
</nav><div class="navright"><a class="btn primary" href="https://github.com/kalilinux175/Linux_kali" target="_blank" rel="noopener noreferrer">View repository ↗</a><button class="menu" id="menu" aria-expanded="false" aria-controls="navlinks">☰</button></div>
</div></header>
<main id="top">
<section class="hero"><div class="container">
<div class="hero-grid"><div>
<div class="pill"><i class="dot"></i> RELEASE · v3.1 NIGHTFALL</div>
<div class="eyebrow" style="margin-top:24px">OSINT / DEFENSIVE SECURITY / LINUX</div>
<h1>THE<br><span>SHADOW.</span></h1>
<p>A Python-based <strong>OSINT, defensive security and Linux system maintenance console</strong> for the terminal. Public information gathering, cryptographic and data utilities, and an interactive Kali Linux Repair &amp; Display Fix Suite in one CLI.</p>
<div class="actions"><a class="btn primary" href="https://github.com/kalilinux175/Linux_kali" target="_blank" rel="noopener noreferrer">Explore GitHub ↗</a><a class="btn" href="#install">Installation guide ↓</a></div>
<div class="tiny">EDUCATION · SYSTEM ADMINISTRATION · AUTHORIZED RESEARCH</div>
</div>
<aside class="console"><div class="console-head"><span>SHADOW / TOOLKIT OVERVIEW</span><span class="ready">● READY</span></div>
<div class="bars"><div class="barrow"><span>NETWORK</span><div class="track"><i style="width:88%"></i></div><b>01</b></div><div class="barrow"><span>OSINT</span><div class="track"><i style="width:76%"></i></div><b>02</b></div><div class="barrow"><span>DATA</span><div class="track"><i style="width:92%"></i></div><b>03</b></div><div class="barrow"><span>LINUX</span><div class="track"><i style="width:83%"></i></div><b>04</b></div></div>
<div class="console-foot"><span>MODE: PROJECT OVERVIEW</span><span>v3.1 / NIGHTFALL</span></div></aside></div>
<div class="stats"><div class="stat"><b>60+</b><span>Tools across the project</span></div><div class="stat"><b>07</b><span>Tool categories</span></div><div class="stat"><b>15+</b><span>Public profile platforms</span></div><div class="stat"><b>3.9+</b><span>Python requirement</span></div></div>
</div></section>
<section class="banner"><div class="container"><img src="assets/banner.gif" alt="THE SHADOW animated project banner" onerror="this.closest('.banner').style.display='none'"></div></section>

<section class="section reveal" id="about"><div class="container">
<div class="head"><div class="eyebrow">01 / About the project</div><h2>One terminal. Seven focused categories.</h2><p>THE SHADOW is built for educational purposes, cybersecurity learning, system administration and authorized research. It combines public-information gathering, cryptographic and data analysis utilities, and Kali Linux maintenance workflows inside an Arch/Kali-inspired CLI.</p></div>
<div class="aboutgrid"><article class="surface aboutbox"><h3>Designed for terminal workflows</h3><p>Use interactive numbered menus, built-in test data and per-tool documentation to explore the toolkit. The project is designed around public information services and local system utilities.</p></article>
<div class="terminal"><div class="termhead"><i class="traffic"></i><i class="traffic"></i><i class="traffic"></i><span class="termname">shadow@kali: ~/THE-SHADOW</span></div><pre class="termbody"><span class="green">shadow@kali</span>:<span class="cyan">~</span>$ python3 the_shadow.py
<span class="cyan">◈ THE SHADOW v3.1 NIGHTFALL</span>
[01] Network &amp; DNS      [02] Web &amp; Profiles
[03] Phone Metadata    [04] Crypto &amp; Encoding
[05] Data &amp; Text       [06] System &amp; Session
[07] Kali Repair       [98] Self-test
[99] Help              [00] Exit</pre></div></div>
</div></section>

<section class="section reveal" id="categories"><div class="container">
<div class="head"><div class="eyebrow">02 / Tool categories</div><h2>60+ tools across seven categories.</h2><p>Filter the category directory to find the capabilities described in the project.</p></div>
<div class="toolbar"><input class="search" id="search" type="search" placeholder="Search categories and capabilities…" aria-label="Search categories"><div class="filters" id="filters">
<button class="filter" data-filter="all" aria-pressed="true">All</button><button class="filter" data-filter="network" aria-pressed="false">Network</button><button class="filter" data-filter="osint" aria-pressed="false">OSINT</button><button class="filter" data-filter="data" aria-pressed="false">Data</button><button class="filter" data-filter="system" aria-pressed="false">System</button></div></div>
<div class="categorygrid" id="categorygrid">
<article class="cat" data-tags="network dns ipv4 ipv6 public ip geolocation asn isp maps doh rdap cidr host diagnostics"><span class="num">CATEGORY / 01</span><h3>Network &amp; DNS</h3><p>IPv4/IPv6 lookup, public IP detection, approximate geolocation and ASN/ISP metadata, Google Maps links, DNS over HTTPS, RDAP, CIDR calculator and host diagnostics.</p><small>NETWORK INTELLIGENCE</small></article>
<article class="cat" data-tags="osint web profiles username http headers tls redirect"><span class="num">CATEGORY / 02</span><h3>Web &amp; Profiles</h3><p>Username checker across 15+ public platforms, HTTP header audit, TLS inspector and redirect tracer.</p><small>PUBLIC WEB RESEARCH</small></article>
<article class="cat" data-tags="osint phone metadata validation e164 rfc3966 country region carrier timezone voip"><span class="num">CATEGORY / 03</span><h3>Phone Metadata</h3><p>Number validation and formatting, country/region detection, carrier label, timezone lookup and line-type classification including mobile, fixed-line and VoIP.</p><small>PUBLIC METADATA</small></article>
<article class="cat" data-tags="data crypto encoding hashing base64 jwt password hmac"><span class="num">CATEGORY / 04</span><h3>Crypto &amp; Encoding</h3><p>File/text hashing, Base64, JWT decoder, password-strength analyzer and HMAC generator.</p><small>CRYPTOGRAPHIC UTILITIES</small></article>
<article class="cat" data-tags="data text timestamp regex ioc url ip defanger"><span class="num">CATEGORY / 05</span><h3>Data &amp; Text</h3><p>Timestamp converter, regex tester, IOC extractor and URL/IP defanger.</p><small>DATA ANALYSIS</small></article>
<article class="cat" data-tags="system session usb localhost server active listening ports report"><span class="num">CATEGORY / 06</span><h3>System &amp; Session</h3><p>USB device inventory, localhost server, active/listening ports monitor and session report export.</p><small>LOCAL SYSTEM UTILITIES</small></article>
<article class="cat" data-tags="system kali debian repair display gui black screen lightdm xfce xorg apt dpkg repository gpg network wifi grub initramfs vm pipewire ntp disk"><span class="num">CATEGORY / 07</span><h3>Kali System &amp; Display Repair</h3><p>Interactive and automated troubleshooting for display/GUI, APT/DPKG, Kali repositories and keyrings, NetworkManager, Wi-Fi, GRUB/initramfs, VM guest tools, PipeWire, NTP and disk cleanup.</p><small>KALI / DEBIAN MAINTENANCE</small></article>
</div><div class="empty" id="empty">No matching categories found.</div>
</div></section>

<section class="section reveal" id="features"><div class="container">
<div class="head"><div class="eyebrow">03 / Detailed feature breakdown</div><h2>What each toolkit covers.</h2><p>Feature descriptions below follow the supplied project documentation.</p></div>
<div class="detailgrid">
<article class="detail"><span class="num">01 / IP &amp; NETWORK INTELLIGENCE</span><h3>Network visibility</h3><ul class="list"><li>IPv4 and IPv6 address validation and public IP detection</li><li>Approximate country, region, continent, city and coordinates with Google Maps links</li><li>ISP, organization, ASN and timezone metadata</li><li>DNS over HTTPS queries, RDAP lookups and CIDR subnetting</li><li>TCP/DNS host diagnostics</li></ul></article>
<article class="detail"><span class="num">02 / WEB &amp; USERNAME SEARCH</span><h3>Public profile URL checks</h3><p>Check public profile URLs across the following 15 platforms:</p><div class="platforms"><span class="platform">GitHub</span><span class="platform">GitLab</span><span class="platform">Reddit</span><span class="platform">Instagram</span><span class="platform">TikTok</span><span class="platform">X (Twitter)</span><span class="platform">Pinterest</span><span class="platform">Twitch</span><span class="platform">YouTube</span><span class="platform">Medium</span><span class="platform">Dev.to</span><span class="platform">Behance</span><span class="platform">Dribbble</span><span class="platform">SoundCloud</span><span class="platform">Keybase</span></div><p style="margin-top:13px">Automated HTTP responses are not proof that an account belongs to a specific person. Always verify results manually.</p></article>
<article class="detail"><span class="num">03 / PHONE NUMBER METADATA</span><h3>Number parsing and metadata</h3><ul class="list"><li>Validation, possible length verification and international dialability checks</li><li>International, national, E.164 and RFC3966 formatting</li><li>Country calling code, region code and geographic description</li><li>Carrier name and timezone lookup</li><li>Mobile, fixed-line, VoIP and national significant number/extension classification</li></ul></article>
<article class="detail"><span class="num">04 / TERMINAL INTERFACE</span><h3>Interactive CLI controls</h3><ul class="list"><li>Arch/Kali-inspired ASCII branding and animated startup screen</li><li>Recommended terminal height: 36+ rows</li><li>Color-coded interactive numbered menus</li><li>Built-in test data and per-tool documentation</li></ul></article>
</div>
</div></section>

<section class="section reveal" id="repair"><div class="container">
<div class="head"><div class="eyebrow">04 / Kali Linux maintenance</div><h2>System, display &amp; hardware repair suite.</h2><p>Built-in maintenance module designed specifically for Kali and Debian-based environments. System-level repairs require sudo privileges.</p></div>
<div class="repairgrid">
<article class="repair"><h3>Display &amp; GUI recovery</h3><p>Reinstalls and reconfigures <code>lightdm</code>, <code>kali-desktop-xfce</code> and <code>xorg</code> to help resolve black screens or login loops.</p></article>
<article class="repair"><h3>APT / DPKG &amp; repository repair</h3><p>Clears stuck package locks, runs <code>dpkg --configure -a</code> and <code>apt-get install -f</code>, restores official <code>kali-rolling</code> sources and refreshes the Kali archive GPG keyring, including NO_PUBKEY / EXPKEYSIG troubleshooting.</p></article>
<article class="repair"><h3>Network &amp; Wi-Fi reset</h3><p>Restarts NetworkManager, configures fallback DNS (<code>1.1.1.1</code> / <code>8.8.8.8</code>), unblocks rfkill and resets wireless adapters from monitor mode back to managed mode.</p></article>
<article class="repair"><h3>Boot, VM &amp; hardware fixes</h3><p>Rebuilds initramfs and GRUB, installs matching VirtualBox / VMware / QEMU guest tools, restarts PipeWire / WirePlumber audio, synchronizes NTP time and frees disk space.</p><p style="margin-top:10px;color:var(--cyan);font:.72rem var(--mono)">virtualbox-guest-x11 · open-vm-tools-desktop · spice-vdagent</p></article>
</div>
<div class="note"><span>⚠</span><div><strong>Important:</strong> repair actions can change system configuration, packages, boot settings or network behavior. Review actions before execution and keep backups of important data. Use elevated privileges only when required.</div></div>
</div></section>

<section class="section reveal"><div class="container">
<div class="head"><div class="eyebrow">05 / Terminal controls</div><h2>Numbered menu shortcuts.</h2><p>Input commands described in the project documentation.</p></div>
<div class="tablewrap"><table><thead><tr><th>Input</th><th>Action</th></tr></thead><tbody>
<tr><td>NN</td><td>Run tool NN with your own input</td></tr><tr><td>NNt</td><td>Run tool NN with built-in test data</td></tr><tr><td>98</td><td>Self-test every tool in the current category (global on main menu)</td></tr><tr><td>99</td><td>View help for every tool (<code>99 05</code> = help for tool 05 only)</td></tr><tr><td>00</td><td>Back / Exit</td></tr>
</tbody></table></div>
</div></section>

<section class="section reveal" id="install"><div class="container">
<div class="head"><div class="eyebrow">06 / Installation</div><h2>Get THE SHADOW running.</h2><p>Requirements: Python 3.9+ (Python 3.10 or newer recommended), an internet connection, and optional sudo privileges. Sudo is required only for Category 07 Kali System &amp; Display repairs.</p></div>
<div class="surface install"><div class="tabs" role="tablist" aria-label="Linux distribution"><button class="tab" id="kaliTab" role="tab" aria-selected="true">Kali / Debian</button><button class="tab" id="archTab" role="tab" aria-selected="false">Arch Linux</button></div>
<div class="codehead"><span id="codeLabel">BASH / KALI / DEBIAN</span><button class="copy" id="copy">COPY COMMANDS</button></div>
<pre id="commands">git clone YOUR_REPOSITORY_URL
cd THE-SHADOW
pip install -r requirements.txt
python3 the_shadow.py

# Optional: launch with system permissions for Kali repair tools
sudo python3 the_shadow.py</pre></div>
<div class="note"><span>i</span><div><strong>Repository setup:</strong> replace <code>YOUR_REPOSITORY_URL</code> with your actual Git repository URL and make sure the cloned folder name matches the <code>cd</code> command. The sudo launch is optional and intended for Category 07 repair operations.</div></div>
</div></section>

<section class="section reveal"><div class="container">
<div class="head"><div class="eyebrow">07 / Dependencies</div><h2>Required packages.</h2><p>Dependencies listed in the project documentation.</p></div>
<div class="tablewrap"><table><thead><tr><th>Package</th><th>Purpose</th></tr></thead><tbody>
<tr><td>requests</td><td>HTTP requests, DNS-over-HTTPS and public API communication</td></tr><tr><td>phonenumbers</td><td>Phone-number parsing, validation and metadata extraction</td></tr><tr><td>json, os, subprocess, time</td><td>Python standard library modules for JSON parsing, terminal UI and Kali system diagnostics</td></tr>
</tbody></table></div>
</div></section>

<section class="section reveal" id="project"><div class="container">
<div class="head"><div class="eyebrow">08 / Project information</div><h2>Project identity &amp; repository metadata.</h2><p>Release and ownership information supplied for THE SHADOW.</p></div>
<div class="projectgrid">
<div class="surface projectbox"><h3>Project information</h3><div class="infolist">
<div class="inforow"><span>Project</span><span>THE SHADOW</span></div><div class="inforow"><span>Release</span><span>v3.1 NIGHTFALL</span></div><div class="inforow"><span>Developer</span><span>Elijah Atienza</span></div><div class="inforow"><span>Company</span><span>tokemekiai</span></div><div class="inforow"><span>Stand / Position</span><span>CEO</span></div><div class="inforow"><span>Language</span><span>Python 3 / Bash</span></div><div class="inforow"><span>Platform</span><span>Kali Linux / Debian / Arch Linux CLI</span></div><div class="inforow"><span>Category</span><span>OSINT, Defensive Security &amp; System Repair Toolkit</span></div></div></div>
<div class="surface projectbox"><h3>GitHub repository metadata</h3><p class="muted" style="font-size:.83rem;margin-top:0">Description</p><p style="font-size:.88rem">OSINT, defensive security &amp; Kali Linux system repair console: 60+ tools for DNS, web, phone metadata, crypto, data analysis, and display/system recovery.</p><p class="muted" style="font-size:.83rem;margin:18px 0 8px">Suggested topics</p><div class="platforms"><span class="platform">osint</span><span class="platform">cybersecurity</span><span class="platform">kali-linux</span><span class="platform">python</span><span class="platform">terminal</span><span class="platform">cli</span><span class="platform">dns</span><span class="platform">blue-team</span><span class="platform">security-tools</span><span class="platform">phonenumbers</span><span class="platform">linux-repair</span></div><p style="margin-top:18px"><a class="btn" href="https://github.com/kalilinux175/Linux_kali" target="_blank" rel="noopener noreferrer">Open repository ↗</a></p></div>
</div>
</div></section>

<section class="section reveal"><div class="container">
<div class="disclaimer"><h3>Scope, limits &amp; disclaimer</h3><ul>
<li>THE SHADOW is intended strictly for educational purposes, system administration, authorized cybersecurity research and analysis of publicly available information.</li>
<li>Uses public information services, public profile URLs and local system utilities only.</li>
<li>Phone analysis provides public metadata only; it does not reveal subscriber identity, live GPS location or device activity.</li>
<li>IP geolocation is approximate and identifies a network block rather than an exact person or residence.</li>
<li>Host diagnostics perform standard DNS and TCP connect checks; only test systems you own or have explicit authorization to test.</li>
<li>Contains no brute-force, exploitation or private-data harvesting features.</li>
<li>The developer is not responsible for misuse of this software.</li>
</ul></div>
<div class="quote">“Not everything hidden is impossible to find. Sometimes, you just need to know where to look.”<small>THE SHADOW · See the public. Understand the data. Respect the privacy.</small></div>
</div></section>
</main>
<footer><div class="container foot"><div><b>◈ THE_SHADOW</b><br>Developed by Elijah Atienza · tokemekiai · CEO</div><div>© 2026 Elijah Atienza | tokemekiai<br><a href="https://github.com/kalilinux175/Linux_kali" target="_blank" rel="noopener noreferrer">github.com/kalilinux175/Linux_kali ↗</a></div></div></footer>
<div id="toast" role="status" aria-live="polite"></div>
<script>
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const menu=$("#menu"),nav=$("#navlinks");
menu.addEventListener("click",()=>{const open=nav.classList.toggle("open");menu.setAttribute("aria-expanded",String(open));menu.textContent=open?"✕":"☰"});
$$("a",nav).forEach(a=>a.addEventListener("click",()=>{nav.classList.remove("open");menu.setAttribute("aria-expanded","false");menu.textContent="☰"}));
let selected="all";const search=$("#search"),cats=$$(".cat");
function applyFilter(){const q=search.value.toLowerCase().trim();let count=0;cats.forEach(c=>{const t=(c.textContent+" "+c.dataset.tags).toLowerCase();const tag=c.dataset.tags;const group=selected==="all"||(selected==="network"&&/network|dns|ipv4|ipv6|cidr/.test(tag))||(selected==="osint"&&/osint|web|profile|phone/.test(tag))||(selected==="data"&&/data|crypto|encoding|text|hash/.test(tag))||(selected==="system"&&/system|kali|repair|usb|debian/.test(tag));const show=t.includes(q)&&group;c.hidden=!show;if(show)count++});$("#empty").style.display=count?"none":"block"}
search.addEventListener("input",applyFilter);$$(".filter").forEach(b=>b.addEventListener("click",()=>{selected=b.dataset.filter;$$(".filter").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));applyFilter()}));
const installCommands={kali:`git clone YOUR_REPOSITORY_URL
cd THE-SHADOW
pip install -r requirements.txt
python3 the_shadow.py

# Optional: launch with system permissions for Kali repair tools
sudo python3 the_shadow.py`,arch:`sudo pacman -S python python-pip git
git clone YOUR_REPOSITORY_URL
cd THE-SHADOW
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python the_shadow.py`};
$$(".tab").forEach(b=>b.addEventListener("click",()=>{$$(".tab").forEach(x=>x.setAttribute("aria-selected",String(x===b)));const key=b.id==="kaliTab"?"kali":"arch";$("#commands").textContent=installCommands[key];$("#codeLabel").textContent=key==="kali"?"BASH / KALI / DEBIAN":"BASH / ARCH LINUX"}));
function toast(msg){const t=$("#toast");t.textContent=msg;t.classList.add("show");clearTimeout(toast.timer);toast.timer=setTimeout(()=>t.classList.remove("show"),1800)}
$("#copy").addEventListener("click",async()=>{const text=$("#commands").textContent;try{await navigator.clipboard.writeText(text);toast("Commands copied")}catch{const area=document.createElement("textarea");area.value=text;document.body.append(area);area.select();const ok=document.execCommand("copy");area.remove();toast(ok?"Commands copied":"Select and copy the commands manually")}});
if("IntersectionObserver"in window&&!matchMedia("(prefers-reduced-motion: reduce)").matches){const io=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add("visible");io.unobserve(e.target)}}),{threshold:.08});$$(".reveal").forEach(el=>io.observe(el))}else{$$(".reveal").forEach(el=>el.classList.add("visible"))}
</script>
</body>
</html>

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
