# TikTok Downloader (Termux / Android)

Paste a TikTok link → Download → MP4 (no watermark) lands in the tablet's **Download** folder.

## One-time setup (paste into Termux)

```
termux-setup-storage; pkg install -y python git ffmpeg && git clone -b ccr-a02b390a-rpemay https://github.com/ismetcabbar9-oss/E-ek-.git ~/E-ek- && pip install -r ~/E-ek-/tiktok-downloader/requirements.txt
```

Tap **Allow** when Android asks for file access.

## Start

```
python ~/E-ek-/tiktok-downloader/app.py
```

Then open **http://localhost:5000** in Chrome. Keep Termux open in the background while downloading.
Stop with Ctrl+C (or close Termux).

## If downloads stop working

```
pip install -U yt-dlp
```
