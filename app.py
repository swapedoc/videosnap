import os
import json
import threading
import subprocess
import uuid
import glob
import tempfile
from flask import Flask, request, jsonify, send_from_directory, send_file, after_this_request
from flask_cors import CORS

app = Flask(__name__, static_folder="static")
CORS(app)

TEMP_DIR = tempfile.gettempdir()

# Track active jobs
jobs = {}
jobs_lock = threading.Lock()


def cleanup_job_files(job_id):
    """Delete all temp files for a job."""
    for f in glob.glob(os.path.join(TEMP_DIR, f"{job_id}_*")):
        try:
            os.remove(f)
        except:
            pass


def run_download(job_id, url, quality, download_type):
    with jobs_lock:
        jobs[job_id] = {
            "status": "starting",
            "progress": 0,
            "filepath": "",
            "filename": "",
            "error": ""
        }

    output_template = os.path.join(TEMP_DIR, f"{job_id}_%(title)s.%(ext)s")

    if download_type == "audio":
        cmd = [
            "yt-dlp",
            "-f", "bestaudio/best",
            "-x", "--audio-format", "mp3",
            "--audio-quality", "0",
            "-o", output_template,
            "--newline", "--progress",
            "--no-playlist",
            url
        ]
    else:
        if quality == "best":
            format_str = "bestvideo[vcodec^=avc]+bestaudio[ext=m4a]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
        elif quality == "1080":
            format_str = "bestvideo[vcodec^=avc][height<=1080]+bestaudio[ext=m4a]/bestvideo[height<=1080][ext=mp4]+bestaudio/best[height<=1080]"
        elif quality == "720":
            format_str = "bestvideo[vcodec^=avc][height<=720]+bestaudio[ext=m4a]/bestvideo[height<=720][ext=mp4]+bestaudio/best[height<=720]"
        elif quality == "480":
            format_str = "bestvideo[vcodec^=avc][height<=480]+bestaudio[ext=m4a]/bestvideo[height<=480][ext=mp4]+bestaudio/best[height<=480]"
        else:
            format_str = "bestvideo[vcodec^=avc]+bestaudio[ext=m4a]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"

        cmd = [
            "yt-dlp",
            "-f", format_str,
            "--merge-output-format", "mp4",
            "--postprocessor-args", "ffmpeg:-vcodec libx264 -acodec aac -movflags +faststart",
            "-o", output_template,
            "--newline", "--progress",
            "--no-playlist",
            url
        ]

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        for line in process.stdout:
            line = line.strip()
            if "[download]" in line and "%" in line:
                try:
                    for p in line.split():
                        if "%" in p:
                            pct = float(p.replace("%", ""))
                            with jobs_lock:
                                jobs[job_id]["progress"] = min(pct * 0.85, 85)
                                jobs[job_id]["status"] = "downloading"
                            break
                except:
                    pass
            if "Merging formats" in line:
                with jobs_lock:
                    jobs[job_id]["progress"] = 88
                    jobs[job_id]["status"] = "processing"
            if "[ffmpeg]" in line or "Recoding video" in line or "Converting" in line:
                with jobs_lock:
                    jobs[job_id]["progress"] = 93
                    jobs[job_id]["status"] = "processing"
            if "Deleting original file" in line:
                with jobs_lock:
                    jobs[job_id]["progress"] = 98
                    jobs[job_id]["status"] = "processing"

        process.wait()

        if process.returncode == 0:
            matches = glob.glob(os.path.join(TEMP_DIR, f"{job_id}_*"))
            matches = [f for f in matches if not f.endswith('.part') and not f.endswith('.ytdl')]
            if matches:
                filepath = max(matches, key=os.path.getsize)
                clean_name = os.path.basename(filepath).replace(f"{job_id}_", "")
                with jobs_lock:
                    jobs[job_id]["filepath"] = filepath
                    jobs[job_id]["filename"] = clean_name
                    jobs[job_id]["status"] = "done"
                    jobs[job_id]["progress"] = 100
            else:
                with jobs_lock:
                    jobs[job_id]["status"] = "error"
                    jobs[job_id]["error"] = "File not found after download."
        else:
            with jobs_lock:
                jobs[job_id]["status"] = "error"
                jobs[job_id]["error"] = "Download failed. Check the URL or try a different quality."

    except FileNotFoundError:
        with jobs_lock:
            jobs[job_id]["status"] = "error"
            jobs[job_id]["error"] = "yt-dlp not installed on server."
    except Exception as e:
        with jobs_lock:
            jobs[job_id]["status"] = "error"
            jobs[job_id]["error"] = str(e)


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/info", methods=["POST"])
def get_info():
    data = request.json or {}
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"error": "URL required"}), 400
    try:
        result = subprocess.run(
            ["yt-dlp", "--dump-json", "--no-playlist", url],
            capture_output=True, text=True, timeout=25
        )
        if result.returncode == 0:
            info = json.loads(result.stdout)
            return jsonify({
                "title": info.get("title", "Unknown"),
                "thumbnail": info.get("thumbnail", ""),
                "duration": info.get("duration_string", ""),
                "uploader": info.get("uploader", ""),
                "platform": info.get("extractor_key", ""),
            })
        return jsonify({"error": "Could not fetch video info. Check the URL."}), 400
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Request timed out. Try again."}), 408
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/download", methods=["POST"])
def start_download():
    data = request.json or {}
    url = data.get("url", "").strip()
    quality = data.get("quality", "best")
    download_type = data.get("type", "video")

    if not url:
        return jsonify({"error": "URL is required"}), 400

    job_id = str(uuid.uuid4())
    thread = threading.Thread(target=run_download, args=(job_id, url, quality, download_type))
    thread.daemon = True
    thread.start()

    return jsonify({"job_id": job_id})


@app.route("/api/status/<job_id>")
def get_status(job_id):
    with jobs_lock:
        job = jobs.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    # Don't expose server filepath to client
    return jsonify({
        "status": job["status"],
        "progress": job["progress"],
        "filename": job["filename"],
        "error": job["error"]
    })


@app.route("/api/file/<job_id>")
def serve_file(job_id):
    with jobs_lock:
        job = jobs.get(job_id)

    if not job or job["status"] != "done":
        return jsonify({"error": "File not ready"}), 404

    filepath = job["filepath"]
    filename = job["filename"]

    if not os.path.exists(filepath):
        return jsonify({"error": "File no longer exists"}), 404

    @after_this_request
    def cleanup(response):
        def delete_later():
            import time
            time.sleep(60)  # Give 60s buffer after sending
            cleanup_job_files(job_id)
            with jobs_lock:
                jobs.pop(job_id, None)
        t = threading.Thread(target=delete_later)
        t.daemon = True
        t.start()
        return response

    return send_file(
        filepath,
        as_attachment=True,
        download_name=filename
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"\n🎬  VideoSnap running at http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=False)
