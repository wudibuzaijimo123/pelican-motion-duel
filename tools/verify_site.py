"""Verify the GitHub Pages static bundle under a repo subpath on desktop and mobile viewports."""
from __future__ import annotations

import http.server
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "site"
OUT_DIR = ROOT / "previews"
SUBPATH = "/pelican-duel/"


class SubpathHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE_DIR), **kwargs)

    def translate_path(self, path: str) -> str:
        if path.startswith(SUBPATH):
            path = "/" + path[len(SUBPATH):]
        return super().translate_path(path)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


class QuietServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True

    def handle_error(self, request, client_address) -> None:
        import sys
        _, exc, _ = sys.exc_info()
        if isinstance(exc, (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)


def start_server() -> tuple[socketserver.TCPServer, int]:
    httpd = QuietServer(("127.0.0.1", 0), SubpathHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}{SUBPATH}"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--disable-background-networking"])
            page_errors: list[str] = []
            external_reqs: list[str] = []
            failed_reqs: list[str] = []

            def attach_listeners(page) -> None:
                page.on("pageerror", lambda e: page_errors.append(str(e)))
                page.on(
                    "request",
                    lambda req: external_reqs.append(req.url)
                    if req.url.startswith("http") and not req.url.startswith(f"http://127.0.0.1:{port}")
                    else None,
                )
                page.on(
                    "response",
                    lambda res: failed_reqs.append(f"{res.status} {res.url}")
                    if res.status >= 400 and not res.url.endswith(".mp4")
                    else None,
                )

            # 1. Desktop verification
            desktop = browser.new_page(viewport={"width": 1440, "height": 960})
            attach_listeners(desktop)
            desktop.goto(base_url, wait_until="networkidle")
            desktop.wait_for_timeout(800)
            desktop.screenshot(path=str(OUT_DIR / "site-verify-desktop.png"), full_page=True)

            # Test unified controls & Gemini sunset toggle & zoom modal
            desktop.click("#btnSyncToggle")
            desktop.wait_for_timeout(200)
            desktop.click("#btnSyncReplay")
            desktop.wait_for_timeout(250)
            desktop.click("#btnGeminiSunset")
            desktop.wait_for_timeout(300)
            desktop.click('[data-zoom="gemini"]')
            desktop.wait_for_timeout(400)
            desktop.screenshot(path=str(OUT_DIR / "site-verify-zoom.png"))
            desktop.click("#modalClose")
            desktop.wait_for_timeout(200)
            desktop.close()

            # 2. Mobile verification
            mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
            attach_listeners(mobile)
            mobile.goto(base_url, wait_until="networkidle")
            mobile.wait_for_timeout(800)
            mobile.screenshot(path=str(OUT_DIR / "site-verify-mobile.png"), full_page=True)
            mobile.close()

            browser.close()

            print(f"[verify] Subpath tested: {base_url}")
            print(f"[verify] External requests: {len(external_reqs)} {external_reqs}")
            print(f"[verify] Failed non-MP4 requests: {len(failed_reqs)} {failed_reqs}")
            print(f"[verify] Page errors: {len(page_errors)} {page_errors}")
            if external_reqs or failed_reqs or page_errors:
                raise SystemExit(1)
            print("[verify] PASS! Screenshots written to previews/site-verify-*.png")
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
