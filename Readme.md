# 🎬 VideoSnap — Web App

Download YouTube & Instagram videos directly to any device.

---

## Deploy to Railway (Free)

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "VideoSnap"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/videosnap.git
git push -u origin main
```

### Step 2 — Deploy on Railway
1. Go to [railway.app](https://railway.app) and sign in with GitHub
2. Click **New Project → Deploy from GitHub repo**
3. Select your `videosnap` repo
4. Railway auto-detects everything via `nixpacks.toml` — no config needed
5. Click **Deploy** — done in ~2 minutes

### Step 3 — Get your URL
- Go to your project → **Settings → Networking → Generate Domain**
- You'll get a URL like `https://videosnap-production.up.railway.app`
- Open it on any device — phone, desktop, tablet ✅

---

## File Structure
```
videosnap/
├── app.py              # Flask backend
├── requirements.txt    # Python deps
├── Procfile            # Gunicorn start command
├── railway.json        # Railway config
├── nixpacks.toml       # Installs ffmpeg + Python
└── static/
    └── index.html      # Frontend UI
```

## How downloads work
- Server downloads video to its temp storage
- Streams file directly to your browser/phone
- Temp file auto-deletes 60 seconds after download
- Nothing is stored permanently

## Notes
- Railway free tier: ~$5 credit/month (a Flask app uses very little)
- For heavy use, upgrade to Hobby plan ($5/month)
- Keep yt-dlp updated in requirements.txt for best compatibility
