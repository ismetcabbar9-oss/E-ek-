"""Minimal personal TikTok downloader: paste link -> get MP4 (no watermark)."""
import os
import tempfile

from flask import Flask, after_this_request, request, send_file
from yt_dlp import YoutubeDL

app = Flask(__name__)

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

    tmp = tempfile.mkdtemp()
    opts = {
        "outtmpl": os.path.join(tmp, "%(id)s.%(ext)s"),
        # Skip the watermarked variant; prefer H.264 MP4 for device compatibility.
        "format": "best[format_note!*=watermark][vcodec^=h264][ext=mp4]"
                  "/best[format_note!*=watermark][ext=mp4]/best[ext=mp4]/best",
        "quiet": True,
        "noplaylist": True,
    }
    try:
        with YoutubeDL(opts) as ydl:
            path = ydl.prepare_filename(ydl.extract_info(url, download=True))
    except Exception as e:  # noqa: BLE001
        return f"Could not download: {str(e).splitlines()[0][:200]}", 400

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
    # 0.0.0.0 so your tablet on the same Wi-Fi can open it.
    app.run(host="0.0.0.0", port=5000)
