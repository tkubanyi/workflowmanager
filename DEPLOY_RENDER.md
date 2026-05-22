# Deploy to Render (public URL)

## 1. Push code to GitHub

From this folder in PowerShell:

```powershell
cd c:\Users\tkubanyi001\Projects\proposal-pptx-agent
git init
git add render.yaml requirements.txt runtime.txt build.sh app templates static README.md DEPLOY_RENDER.md run.py .gitignore
git commit -m "Deploy REM SAP portal to Render"
git branch -M main
```

Create an **empty** repo on GitHub (no README), then:

```powershell
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

## 2. Create the service on Render

1. Go to [dashboard.render.com](https://dashboard.render.com) and sign in.
2. Click **New +** → **Blueprint**.
3. Connect your GitHub account and select the repository you pushed.
4. Render detects `render.yaml` — click **Apply**.
5. Wait for the build to finish (green **Live**).

Your public URL will look like:

`https://rem-sap-portal.onrender.com`

(or similar — shown on the service **Settings** page).

## 3. Verify

- Open `https://YOUR-SERVICE-URL/health` → should return `{"status":"ok"}`
- Open `https://YOUR-SERVICE-URL/` → login page
- Demo logins: `admin` / `admin123` or `analyst` / `analyst123`

## Notes

- **Free plan**: service sleeps after ~15 minutes idle; first request after sleep can take 30–60 seconds.
- **Data**: stored in ephemeral disk; sample data is re-created on each deploy/restart.
- **Security**: change demo passwords before sharing the URL externally.

## Manual setup (without Blueprint)

If you prefer not to use Blueprint:

| Field | Value |
|-------|--------|
| Environment | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'` |
| Health Check Path | `/health` |

Environment variables:

- `PYTHON_VERSION` = `3.12.8`
- `RENDER` = `true`
- `SECRET_KEY` = (generate random value in Render dashboard)
