# 🤖 IIUI Survey Bot

An automated Python bot that logs into the **IIUI ERP portal**, discovers every pending course / teacher evaluation, fills all answers automatically, and submits — without any manual clicks.

It comes with two ways to run it:
- **Streamlit Web UI** — enter your credentials in a browser form and watch live progress.
- **Terminal CLI** — run directly from the command line.

> ⚠️ **Disclaimer**: This tool is for educational purposes and personal automation only. Please ensure compliance with your university's IT and academic-integrity policies before use.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 **Secure Credentials** | Entered via `.env` file or the Streamlit form — never hardcoded |
| 🔄 **Full Automation** | Logs in → scans the survey table → fills every pending form → submits — all automatically |
| 🎯 **Smart Survey Discovery** | Reads the ERP table, skips already-submitted rows, queues all pending ones |
| ⭐ **Exact-Match Rating** | Picks the radio whose label / value **exactly** matches your rating (so *"Agree"* no longer accidentally hits *"Strongly Agree"*) |
| 💬 **Auto Comment** | Fills every textarea / text field with a custom comment |
| 🖱️ **Handles All Field Types** | Radio buttons, text inputs, textareas, and `<select>` dropdowns |
| 🔁 **Retry Logic** | Retries login 3× on transient network or page-load failures |
| 📸 **Screenshot on Failure** | Saves a debug PNG to `./debug_screenshots/` whenever something goes wrong |
| 🌐 **Streamlit Web UI** | Premium dark-themed browser interface with live log streaming and result summary |
| 🕶️ **Headless Mode** | Run Chrome without a visible window (`IIUI_HEADLESS=true`, auto on the cloud) |
| ⏱️ **Configurable Timeout** | Set `IIUI_WAIT_TIMEOUT` for slow connections |

---

## 🧰 Prerequisites

1. **Python 3.10+** — [Download](https://www.python.org/downloads/)
2. **Google Chrome** *(local only — the cloud build uses system Chromium)* — [Download](https://www.google.com/chrome/)
3. **Git** *(optional, for cloning)* — [Download](https://git-scm.com/downloads)

---

## 📥 Installation

### Step 1 — Get the project

```bash
git clone https://github.com/musagithub1/iiui_survey_bot.git
cd iiui_survey_bot
```

…or download the ZIP from GitHub and extract it.

### Step 2 — Create a virtual environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `selenium` — browser automation
- `webdriver-manager` — auto-downloads the correct ChromeDriver
- `python-dotenv` — loads `.env` credentials
- `streamlit` — web frontend

---

## ⚙️ Configuration

Copy the example env file and fill in your credentials:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
IIUI_REG_NO=your_registration_number
IIUI_PASSWORD=your_password

# Optional
IIUI_HEADLESS=false        # true = hide browser window (auto on cloud)
IIUI_WAIT_TIMEOUT=20       # seconds (raise for slow networks)
```

> 🔒 `.env` is listed in `.gitignore` — it will never be uploaded to GitHub.
> 💡 Not needed for the Streamlit UI — credentials are entered in the form.

---

## ▶️ Usage

### Option A — Streamlit Web UI *(recommended)*

```bash
streamlit run app.py
```

Then open **http://localhost:8501**.

1. Enter your **Registration Number** and **Password**
2. Pick a **Rating** (default: *Strongly Agree*)
3. Optionally edit the **Comment**
4. Click **🚀 Start Survey Bot**
5. Watch the live log stream
6. The summary card shows surveys submitted / skipped / failed

### Option B — Command Line

```bash
# Windows
python iiui_survey_bot.py

# macOS / Linux
python3 iiui_survey_bot.py
```

1. A rating menu appears — pick 1–5 or press Enter for the default
2. Bot opens Chrome, logs in automatically
3. Navigates to the surveys page
4. Finds all pending surveys and fills + submits each one
5. Prints a summary when done

---

## ☁️ Deploy to Streamlit Cloud

The repo is ready to deploy as-is:

1. Push to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create a new app pointing at `app.py`.
3. The included `packages.txt` will install `chromium` and `chromium-driver`.
4. (Optional) Add `IIUI_REG_NO` and `IIUI_PASSWORD` under *Settings → Secrets* if you want them pre-filled.

> ⚠️ **Note about Streamlit Cloud:** The IIUI ERP may block or rate-limit traffic from cloud IPs. If logins consistently fail from the cloud build but succeed locally, run the bot locally instead.

---

## 🔁 How the Automation Works

```
Login → /student/student-survey
           ↓
   Scan table for pending rows
   (skips "Response Submitted" badges)
           ↓
   For each pending survey:
     Open survey link
     Fill radios / textareas / selects   ← exact-match first
     Click Submit
     Handle confirm dialogs
     Go back → re-scan
           ↓
   Print summary
```

The bot loops until no more pending surveys are found (up to 20 passes safety cap).

---

## 📁 Project Structure

```
iiui_survey_bot/
├── app.py                  # Streamlit web frontend
├── iiui_survey_bot.py      # Core bot engine (CLI + importable class)
├── requirements.txt        # Python dependencies
├── packages.txt            # System packages for Streamlit Cloud
├── .env.example            # Template for your credentials
├── .gitignore              # Excludes .env, venv/, debug_screenshots/
├── .streamlit/
│   └── config.toml         # Dark theme + headless server config
├── debug_screenshots/      # Auto-created; failure PNGs saved here
└── README.md               # This file
```

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `command not found: python` | Use `python3` on macOS/Linux, or reinstall Python with "Add to PATH" checked |
| `ModuleNotFoundError` | Activate the venv first, then `pip install -r requirements.txt` |
| Chrome doesn't open | Update Google Chrome — `webdriver-manager` auto-downloads the matching driver |
| Login fails | Check your `.env` for typos. A screenshot is saved to `./debug_screenshots/` |
| Survey fields not filled | Make sure a survey page is open; check `debug_screenshots/` for clues |
| Page times out | Set `IIUI_WAIT_TIMEOUT=40` in `.env` |
| "All surveys already submitted" | Nothing left to fill — all done! |
| Streamlit port in use | `streamlit run app.py --server.port 8502` |
| Cloud build fails to launch Chrome | Confirm `packages.txt` contains `chromium` and `chromium-driver`; redeploy |

---

## 🆕 What's Fixed in This Version

- **Exact-match radio selection** — *"Agree"* no longer accidentally selects *"Strongly Agree"* (and same fix for `<select>` dropdowns).
- **Removed fixed `--remote-debugging-port=9222`** — caused Chrome to fail to start when more than one bot launched in the same container.
- **Added `--disable-blink-features=AutomationControlled`** + automation flag exclusion — better cloud reliability.
- **Cloud detection broadened** — now also recognises `STREAMLIT_SERVER_HEADLESS=true` and Linux-without-DISPLAY.
- **Cleaned up `app.py`** — single source of truth for results (no more parallel `result` / `result_ref` mirrors).
- **Loop-safe survey processing** — tracks already-tried URLs so an un-submittable survey can't put the bot in an infinite loop.
- **Bumped `from __future__ import annotations`** — runs on Python 3.9 too.
- **Added `.streamlit/config.toml`** for consistent theming, **`.env.example`** for onboarding, **richer `.gitignore`**.
- **Stricter requirements pinning** (upper bounds) — protects against future breaking releases.

---

## 📄 License & Disclaimer

For **educational and personal automation** use only. Use responsibly and in accordance with IIUI's IT policies.
