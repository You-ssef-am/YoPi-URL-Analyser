# 🛡️ YoPi Clan Shield

**A desktop URL threat scanner that mixes local heuristics with VirusTotal and urlscan.io intelligence, wrapped in a dark-themed GUI.**

![Python](https://img.shields.io/badge/python-3.8%2B-blue?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-00E5FF)
![License](https://img.shields.io/badge/license-MIT-green)

Paste a suspicious link, hit scan, get a two-layer report: a short plain-language verdict for regular users and a detailed technical breakdown for analysts.

---

## ✨ Features

- **Hybrid detection**: local checks + remote reputation, combined into one verdict
- **VirusTotal lookup** for both the full URL and its base domain
- **urlscan.io submission** with a clickable link to the live investigation report
- **Local heuristics**: insecure HTTP, raw IP hosts, very long URLs (>100 chars), suspicious keywords (`phishing`, `secure-login`, `verify-account`, `wallet-connect`, …)
- **Redirect resolution**: follows redirects first so you scan the *real* destination
- **Reachability pre-check**: DNS + HEAD request before wasting API calls
- **SSRF-safe**: blocks `localhost`, `0.0.0.0`, `::1`, and `.local` / `.lan` / `.internal` hosts
- **Non-blocking UI**: scans run in background threads, all four lookups in parallel
- **Built-in API key manager**: saves keys to a local `.env` from inside the app
- Tabs for **Scanner**, **Expert** (how the engine works) and **Help**

## 🧠 How it works

````
URL input
   │
   ├─► normalize + filter (http/https only, no internal hosts)
   ├─► resolve redirects (HEAD)
   ├─► reachability check (DNS + HEAD)
   │
   ├─► VirusTotal  ── URL + domain ──┐
   ├─► urlscan.io  ── URL + domain ──┤  (parallel threads)
   ├─► local blacklist keywords ─────┤
   └─► URL heuristics ───────────────┘
                                     ▼
                          unified verdict + report
````

| Verdict | Meaning |
|---|---|
| 🔴 **DANGEROUS / HIGH RISK** | Threat intel match (and/or local flags). Don't open it. |
| 🟠 **SUSPICIOUS / REVIEW REQUIRED** | Local heuristics triggered, no confirmed intel match. |
| 🟢 **CLEAN / NO ACTIVE RISKS FOUND** | Nothing flagged by current checks. |
| 🟢 **LIKELY CLEAN (REMOTE DATA UNAVAILABLE)** | Local checks passed but no remote data was available. |

## 🚀 Installation

````bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
pip install customtkinter pillow requests
````

Requires **Python 3.8+** with Tkinter (included in most Python installers; on Debian/Ubuntu: `sudo apt install python3-tk`).

## 🔑 API keys

You need two free keys:

- **VirusTotal**: https://www.virustotal.com/gui/my-apikey
- **urlscan.io**: https://urlscan.io/user/profile/

Pick one way to provide them:

**1. `.env` file** (next to `URLscanner.py`)

````env
VT_API_KEY=your_virustotal_key
URLSCAN_API_KEY=your_urlscan_key
````

**2. Environment variables**

````bash
export VT_API_KEY=your_virustotal_key
export URLSCAN_API_KEY=your_urlscan_key
````

**3. In the app**: click **API Keys**, paste them, hit **Save to .env**.

> ⚠️ Never commit your `.env`. It's already in the `.gitignore` below. Keep it that way.

## ▶️ Usage

````bash
python URLscanner.py
````

1. Paste a URL (the scheme is optional, `example.com` works).
2. Click **Launch Deep Shield Scan**.
3. Read the report. Click **Open Investigation Summary** to see the full urlscan.io page.
4. **Reset Report** to start over.

**Optional logo:** drop a `logo.png` (or `B.logo.png`) next to the script and it shows up on the splash screen and header.

## 📁 Project structure

````
.
├── URLscanner.py     # the whole app
├── logo.png          # optional
├── .env              # your API keys (not committed)
├── .gitignore
└── README.md
````

## ⚠️ Limitations & privacy

- **urlscan.io scans are submitted as `public`.** Anyone can see them on urlscan.io. Don't scan URLs containing tokens, session IDs, or private info.
- A VirusTotal "not found" or a missing key means *no remote data*, not *safe*. The report says so, but treat it accordingly.
- Local heuristics are simple on purpose (keywords, HTTP, raw IP, length). Expect false positives and false negatives.
- Free API tiers are rate-limited (VirusTotal: 4 requests/min).
- This is an aid, not a replacement for proper security tooling.

## 🗺️ Roadmap

- [ ] Poll urlscan.io results and use its verdict in the final score
- [ ] Scan history / export to CSV or JSON
- [ ] Batch scan from a file
- [ ] Editable blacklist from the UI
- [ ] Packaged `.exe` release

## 📜 License

MIT. See [LICENSE](LICENSE).

## ⚖️ Disclaimer

For educational and defensive use only. Only scan URLs you're allowed to analyze. No scanner is 100% accurate, so use your own judgment.
````
````

The same version is saved in the `README.md` file from before.
