# REM & SAP Automation Portal (Prototype)

Python web prototype for finance automation: invoice extraction, REM contract booking, payment batch uploads, and inventory registration—with desktop RPA to SAP (no API integration).

## Features

| Area | Description |
|------|-------------|
| **Roles** | Admin (workflow configuration), Analyst (processing & RPA approval) |
| **Interfaces** | **PwC** — full operations UI; **Client** — status-oriented dashboard |
| **Admin** | Visio-style workflow designer (Drawflow) for four pipeline types |
| **Analyst** | Review extracted data and queue desktop RPA for SAP entry on the analyst machine |

### Workflows (admin-configurable)

1. Invoice extraction from shared mailbox (PDF, XML, email attachments)
2. REM contract extraction and booking
3. Payment batch creation → SAP upload
4. Purchased inventory extraction and asset registration

### Analyst modules

- **Invoices** — edit extracted fields, approve → RPA posts to local SAP GUI
- **REM contracts** — review lease data, approve → RPA books contract
- **Payments** — upload payment batches to SAP via RPA
- **Inventory** — register assets, set useful life and amortization, register in SAP

## Quick start

```bash
cd c:\Users\tkubanyi001\Projects\proposal-pptx-agent
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000

### Demo logins

| User | Password | Role |
|------|----------|------|
| `admin` | `admin123` | Admin — workflow designer |
| `analyst` | `analyst123` | Analyst — processing modules |

Choose **PwC interface** for full analyst/admin tools. Choose **Client interface** for the client-facing dashboard.

## Deploy to Render (public internet URL)

1. Push this project to a **GitHub** repository (branch `main`).
2. Sign in at [render.com](https://render.com) → **New** → **Blueprint**.
3. Connect the GitHub repo — Render reads `render.yaml` and creates the web service.
4. After deploy, open the URL Render gives you (e.g. `https://rem-sap-portal.onrender.com`).

**Manual deploy** (without Blueprint): New → Web Service → connect repo → set:

| Setting | Value |
|---------|--------|
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'` |
| Health Check Path | `/health` |

Add env var `PYTHON_VERSION` = `3.12.8` and `RENDER` = `true`. Let Render auto-generate `SECRET_KEY`.

**Notes**

- Free tier sleeps after ~15 min idle; first request may take 30–60s to wake.
- Data is re-seeded on each deploy (JSON storage is ephemeral on Render).
- Change demo passwords before sharing the public URL widely.

## Architecture (prototype)

- **FastAPI** + Jinja2 templates
- **JSON files** in `data/` for persistence (replace with DB in production)
- **Drawflow** for workflow diagrams
- **RPA** simulated via job log in `data/rpa_jobs.json` — integrate UiPath / Power Automate Desktop agent later

## Next iteration ideas

- Real shared mailbox connector (Microsoft Graph)
- OCR / document AI service for extraction
- RPA orchestrator webhook from analyst workstation
- SAP audit trail and error handling
- Client submission portal and notifications
- Auth (SSO), encryption, and role-based API guards
