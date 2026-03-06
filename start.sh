#!/bin/bash
# VideoSnap — Setup & Run Script
# Works on macOS and Linux

echo ""
echo "  ██╗   ██╗██╗██████╗ ███████╗ ██████╗ ███████╗███╗   ██╗ █████╗ ██████╗ "
echo "  ██║   ██║██║██╔══██╗██╔════╝██╔═══██╗██╔════╝████╗  ██║██╔══██╗██╔══██╗"
echo "  ██║   ██║██║██║  ██║█████╗  ██║   ██║███████╗██╔██╗ ██║███████║██████╔╝"
echo "  ╚██╗ ██╔╝██║██║  ██║██╔══╝  ██║   ██║╚════██║██║╚██╗██║██╔══██║██╔═══╝ "
echo "   ╚████╔╝ ██║██████╔╝███████╗╚██████╔╝███████║██║ ╚████║██║  ██║██║     "
echo "    ╚═══╝  ╚═╝╚═════╝ ╚══════╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝     "
echo ""
echo "  Local YouTube & Instagram Downloader"
echo "  ─────────────────────────────────────────────────────"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
  echo "  ✗  Python 3 not found. Install from https://python.org"
  exit 1
fi

echo "  ✓  Python found: $(python3 --version)"

# Install dependencies
echo ""
echo "  Installing dependencies…"
pip3 install -q -r requirements.txt

if [ $? -ne 0 ]; then
  echo ""
  echo "  ✗  Installation failed. Try: sudo pip3 install -r requirements.txt"
  exit 1
fi

echo "  ✓  Dependencies installed"
echo ""
echo "  ─────────────────────────────────────────────────────"
echo "  🚀  Starting VideoSnap at http://localhost:8080"
echo "  📁  Downloads → ~/Downloads/VideoDownloader/"
echo "  ─────────────────────────────────────────────────────"
echo ""
echo "  Opening browser…"
echo "  (Press Ctrl+C to stop)"
echo ""

# Open browser after slight delay
(sleep 1.5 && open http://localhost:8080 2>/dev/null || xdg-open http://localhost:8080 2>/dev/null) &

python3 app.py
