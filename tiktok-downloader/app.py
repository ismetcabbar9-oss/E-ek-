"""Minimal personal TikTok downloader: paste link -> get MP4 (no watermark)."""
import os
import shutil
import tempfile

from flask import Flask, after_this_request, request, send_file
from yt_dlp import YoutubeDL

app = Flask(__name__)

# On Termux, `termux-setup-storage` creates ~/storage/downloads -> the tablet's Download folder.
# If it exists, videos are saved straight there; otherwise they are sent to the browser.
SAVE_DIR = os.path.expanduser("~/storage/downloads")

PAGE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TikTok Downloader</title>
<style>
 body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
      font-family:system-ui,sans-serif;background:#111;color:#eee}
 .box{width:100%;max-width:520px;padding:24px;box-sizing:border-box}
 h1{font-size:1.6rem;text-align:center;margin:0 0 20px}
 input,button{width:100%;box-sizing:border-box;font-size:1.15rem;padding:16px;border-radius:12px;border:0}
 input{background:#222;color:#fff;margin-bottom:12px}
 button{background:#fe2c55;color:#fff;font-weight:600;cursor:pointer}
 button:disabled{opacity:.6}
 #msg{margin-top:16px;text-align:center;min-height:1.4em}
</style></head><body>
<form class="box" id="f">
 <h1>TikTok Downloader</h1>
 <input id="u" type="url" placeholder="Paste TikTok link" required autocomplete="off">
 <button id="b">Download</button>
 <div id="msg"></div>
</form>
<script>
f.onsubmit = async e => {
  e.preventDefault(); b.disabled = true; msg.textContent = "Downloading…";
  try {
    const r = await fetch("/download", {method:"POST", headers:{"Content-Type":"application/json"},
                                         body: JSON.stringify({url: u.value.trim()})});
    if (!r.ok) throw new Error(await r.text());
    if (r.headers.get("Content-Type").startsWith("text/plain")) {
      msg.textContent = await r.text(); u.value = ""; b.disabled = false; return;
    }
    const blob = await r.blob(), a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "tiktok.mp4"; a.click();
    msg.textContent = "Done ✓"; u.value = "";
  } catch (err) { msg.textContent = "Error: " + err.message; }
  b.disabled = false;
};
</script></body></html>"""


@app.get("/")
def index():
    return PAGE


@app.post("/download")
def download():
    url = (request.get_json(silent=True) or {}).get("url", "").strip()
    if "tiktok.com" not in url:
        return "Please paste a TikTok link.", 400

    save_here = os.path.isdir(SAVE_DIR)
    tmp = tempfile.mkdtemp()  # download here first, move to Download only once verified
    log = []

    class Logger:  # collect yt-dlp's warnings/errors so we can show them
        def debug(self, msg): pass
        def info(self, msg): pass
        def warning(self, msg): log.append(msg)
        def error(self, msg): log.append(msg)

    opts = {
        "outtmpl": os.path.join(tmp, "%(id)s.%(ext)s"),
        # Skip the watermarked variant; prefer H.264 MP4 for device compatibility.
        "format": "best[format_note!*=watermark][vcodec^=h264][ext=mp4]"
                  "/best[format_note!*=watermark][ext=mp4]/best[ext=mp4]/best",
        "noplaylist": True,
        "logger": Logger(),
    }
    details = lambda: (" | " + " | ".join(m[:300] for m in log[-3:])) if log else ""
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except Exception as e:  # noqa: BLE001
        return f"Could not download: {str(e).splitlines()[0][:300]}{details()}", 400

    # Use the path yt-dlp actually wrote, and make sure it is a real, non-empty file.
    path = next((d.get("filepath") for d in (info or {}).get("requested_downloads") or []
                 if d.get("filepath")), None)
    if not path or not os.path.isfile(path) or os.path.getsize(path) == 0:
        kind = (info or {}).get("_type", "video")
        return (f"Download failed: no video file was produced (result type: {kind}). "
                f"Make sure the link is a single TikTok video.{details()}"), 400

    if save_here:
        dest = os.path.join(SAVE_DIR, os.path.basename(path))
        shutil.move(path, dest)
        if not os.path.isfile(dest) or os.path.getsize(dest) == 0:
            return f"Download failed: could not write to {SAVE_DIR}", 500
        os.rmdir(tmp)
        size_mb = os.path.getsize(dest) / 1e6
        return f"Saved to Download: {os.path.basename(dest)} ({size_mb:.1f} MB) ✓", 200, {
            "Content-Type": "text/plain; charset=utf-8"}

    @after_this_request
    def cleanup(resp):
        try:
            os.remove(path); os.rmdir(tmp)
        except OSError:
            pass
        return resp

    return send_file(path, mimetype="video/mp4", as_attachment=True,
                     download_name=os.path.basename(path))


if __name__ == "__main__":
    # Local only: open http://localhost:5000 in the tablet's browser.
    app.run(host="127.0.0.1", port=5000)
