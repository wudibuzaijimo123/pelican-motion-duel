"""Render the 1080x1920 30fps 3-model multi-cursor process replay MP4 via Playwright + FFmpeg."""
from __future__ import annotations

import argparse
import functools
import http.server
import shutil
import socketserver
import subprocess
import threading
import urllib.parse
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "site"
MEDIA_DIR = ROOT / "media"
SITE_MEDIA_DIR = SITE_DIR / "media"
KEYFRAMES_DIR = ROOT / "previews" / "video-keyframes"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def start_local_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 1080x1920 30fps H.264 process replay MP4.")
    parser.add_argument("--fps", type=int, default=30, help="Output frame rate (default: 30)")
    parser.add_argument("--duration", type=float, default=28.0, help="Duration in seconds (default: 28.0)")
    parser.add_argument("--gpt", choices=["gpt", "codex"], default="gpt", help="GPT artwork source (default: gpt)")
    parser.add_argument("--ds-name", default="", help="Override DeepSeek model name label")
    parser.add_argument("--ds-tier", default="", help="Override DeepSeek model tier label")
    parser.add_argument("--out", default="pelican-process-replay-3models.mp4", help="Output filename")
    args = parser.parse_args()

    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    SITE_MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)

    out_mp4 = MEDIA_DIR / args.out
    site_mp4 = SITE_MEDIA_DIR / args.out
    total_frames = int(round(args.duration * args.fps))
    keyframe_secs = {2.0, 6.0, 11.0, 15.0, 21.0, 25.5}
    keyframe_indices = {int(round(s * args.fps)): s for s in keyframe_secs}

    httpd, port = start_local_server(SITE_DIR)
    params = {"render": "1", "gpt": args.gpt}
    if args.ds_name:
        params["dsName"] = args.ds_name
    if args.ds_tier:
        params["dsTier"] = args.ds_tier
    url = f"http://127.0.0.1:{port}/replay.html?{urllib.parse.urlencode(params)}"

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ffmpeg_cmd = [
        ffmpeg_exe,
        "-y",
        "-f", "image2pipe",
        "-vcodec", "png",
        "-framerate", str(args.fps),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "medium",
        "-crf", "18",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(f"[render] Serving {SITE_DIR} on 127.0.0.1:{port}")
    print(f"[render] Rendering {total_frames} frames ({args.duration:.1f}s @ {args.fps}fps) -> {out_mp4}")

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--disable-background-networking"])
            page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            errors: list[str] = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(url, wait_until="networkidle")
            page.wait_for_function("() => window.replayClock && window.replayClock.isReady()", timeout=20000)

            for idx in range(total_frames):
                t = idx / args.fps
                page.evaluate("t => window.replayClock.seek(t)", t)
                png_bytes = page.screenshot(type="png")
                proc.stdin.write(png_bytes)

                if idx in keyframe_indices:
                    sec = keyframe_indices[idx]
                    kf_path = KEYFRAMES_DIR / f"kf-{sec:04.1f}s.png"
                    kf_path.write_bytes(png_bytes)
                    print(f"[render] Saved keyframe {kf_path.name}")

                if (idx + 1) % 60 == 0 or idx + 1 == total_frames:
                    print(f"[render] Frame {idx + 1}/{total_frames} ({(idx + 1) / total_frames * 100:.0f}%)")

            browser.close()
            if errors:
                raise RuntimeError(f"Page errors during render: {errors}")
    finally:
        proc.stdin.close()
        rc = proc.wait()
        httpd.shutdown()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    shutil.copyfile(out_mp4, site_mp4)
    print(f"[render] Done! Exported:\n  - {out_mp4}\n  - {site_mp4}\n  - Keyframes: {KEYFRAMES_DIR}")


if __name__ == "__main__":
    main()
