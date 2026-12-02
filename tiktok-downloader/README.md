# TikTok Downloader

Paste a TikTok link → press Download → get an MP4 without the watermark.

## Run (on any computer with Python 3.10+)

```
pip install -r requirements.txt
python app.py
```

- On the same computer: open http://localhost:5000
- On your tablet (same Wi-Fi): open `http://<computer-IP>:5000`
  (find the IP with `ipconfig` on Windows or `ipconfig getifaddr en0` on Mac).

If downloads start failing one day, TikTok probably changed something — update yt-dlp:
`pip install -U yt-dlp`
