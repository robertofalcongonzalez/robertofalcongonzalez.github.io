"""HTTP/browser checks. Requires Python Playwright and Microsoft Edge.

Run: python tests/verify_homepage.py
Artifacts are written outside the repository, in the system temporary folder.
No real advertising request is allowed, including in future-route simulations.
"""
import json
import re
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(tempfile.mkdtemp(prefix="cineforge-homepage-"))
AD = re.compile(r"googlesyndication|doubleclick|googleadservices|fundingchoices|adservice\.google")


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        # SimpleHTTPRequestHandler lacks byte ranges. Media seeking needs them;
        # emulate the static host's media response, not an editor backend.
        if self.path.split("?")[0] == "/assets/el-mensaje.webm":
            data = (ROOT / "assets/el-mensaje.webm").read_bytes()
            match = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
            start, end = (int(match[1]), int(match[2] or len(data)-1)) if match else (0, len(data)-1)
            end = min(end, len(data)-1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{len(data)}")
                self.end_headers()
                return
            self.send_response(206 if match else 200)
            self.send_header("Content-Type", "video/webm")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(end-start+1))
            if match:
                self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
            self.end_headers()
            self.wfile.write(data[start:end+1])
            return
        super().do_GET()


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{server.server_port}"
checks = []


def passed(name):
    checks.append(name)
    print("PASS", name, flush=True)


try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="msedge")
        context = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = context.new_page()
        requests, failed, errors = [], [], []
        page.on("request", lambda r: requests.append(r.url))
        page.on("requestfailed", lambda r: failed.append((r.url, r.failure)))
        page.on("pageerror", lambda e: errors.append(str(e)))
        # Protect the test from ever sending an advertising request.
        page.route(AD, lambda route: route.abort())
        page.add_init_script("""localStorage.setItem('cineforge.byok.v1','test-only');
            localStorage.setItem('cineforge.projects.v1','preserve-test-project');""")
        assert page.goto(BASE).status == 200
        page.wait_for_load_state("networkidle")
        assert page.locator("html").get_attribute("data-adsense-ready") == "false"
        assert page.locator('meta[name="google-adsense-account"]').get_attribute("content") == "ca-pub-4434840104092492"
        assert page.evaluate("localStorage.getItem('cineforge.byok.v1')") is None
        assert page.evaluate("localStorage.getItem('cineforge.projects.v1')") == "preserve-test-project"
        assert page.evaluate("window.cineforgeStorageClean") is True
        scripts = page.locator("script[src]").evaluate_all("els=>els.map(e=>e.getAttribute('src'))")
        assert scripts == ["./storage-cleanup.js", "./adsense.js"]
        assert page.locator(".advertisement").is_hidden()
        passed("advertising OFF, verification meta, cleanup order and project preservation")

        assert page.request.get(BASE + "/ads.txt").status == 200
        assert "pub-4434840104092492" in page.request.get(BASE + "/ads.txt").text()
        for resource in ["/landing.css", "/favicon.svg", "/assets/studio.png", "/assets/el-mensaje.webm", "/assets/el-mensaje-poster.jpg"]:
            assert page.request.get(BASE + resource).status == 200, resource
        assert page.locator(".product img").evaluate("e=>e.complete && e.naturalWidth>0")
        assert page.locator(".guide-next a").get_attribute("href") == "https://cineforge-studio.robertofalcon-social.chatgpt.site/"
        passed("HTTP assets, ads.txt, real capture and editor link")

        video = page.locator("#exemplos video")
        assert video.get_attribute("controls") is not None
        assert video.get_attribute("autoplay") is None
        assert video.get_attribute("poster") == "./assets/el-mensaje-poster.jpg"
        video.evaluate("v=>v.load()")
        page.wait_for_function("document.querySelector('video').readyState>=2")
        duration = video.evaluate("v=>v.duration")
        assert 6.5 < duration < 7.5, duration
        assert video.evaluate("v=>v.videoWidth===1280 && v.videoHeight===720")
        video.focus()
        page.keyboard.press("Space")  # native media control, not an app replacement
        page.wait_for_function("document.querySelector('video').currentTime>.3 && !document.querySelector('video').paused")
        page.keyboard.press("Space")
        assert video.evaluate("v=>v.paused")
        video.evaluate("v=>v.currentTime=3.4")
        page.wait_for_function("Math.abs(document.querySelector('video').currentTime-3.4)<.1")
        video.screenshot(path=str(OUT / "video.png"))
        video.evaluate("v=>v.currentTime=0")
        video.evaluate("v=>v.play()")
        page.wait_for_function("document.querySelector('video').ended", timeout=15000)
        passed(f"WebM native keyboard play/pause, seek and complete playback ({duration:.2f}s)")

        page.goto(BASE)
        page.keyboard.press("Tab")
        assert page.locator(".skip").evaluate("e=>e===document.activeElement")
        page.keyboard.press("Enter")
        assert page.url.endswith("#conteudo")
        guide_link = page.get_by_role("navigation", name="Navegação principal").get_by_role("link", name="Guia prática")
        guide_link.focus()
        assert guide_link.evaluate("e=>getComputedStyle(e).outlineStyle==='solid'")
        page.keyboard.press("Enter")
        assert page.url.endswith("#exemplos")
        faq = page.locator("summary").first
        faq.focus()
        page.keyboard.press("Enter")
        assert faq.evaluate("e=>e.parentElement.open")
        passed("keyboard skip link, visible focus, guide anchor and FAQ")

        for width in [1440, 390, 320]:
            page.set_viewport_size({"width": width, "height": 900})
            page.goto(BASE)
            page.wait_for_load_state("networkidle")
            assert guide_link.is_visible()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
            page.screenshot(path=str(OUT / f"homepage-{width}.png"), full_page=True)
            passed(f"layout and visible guide navigation at {width}px")

        for path in ["/", "/index.html", "/contact.html", "/privacy.html", "/terms.html", "/404.html", "/does-not-exist", "/cineforge-3d-studio/"]:
            response = page.goto(BASE + path)
            page.wait_for_load_state("networkidle")
            assert response.status == (404 if path in ["/does-not-exist", "/cineforge-3d-studio/"] else 200)
            if path not in ["/", "/index.html"]:
                assert page.locator('script[src$="adsense.js"]').count() == 0
            assert not [u for u in requests if AD.search(u)]
        unexpected = [(url, reason) for url, reason in failed if not (url.endswith("/assets/el-mensaje.webm") and reason == "net::ERR_ABORTED")]
        assert not unexpected, unexpected
        assert not errors, errors
        passed("Network: zero advertising attempts on home, auxiliary pages, 404 and missing routes")

        for width in [1440, 390]:
            nojs = browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
            static = nojs.new_page()
            static.goto(BASE)
            assert static.get_by_role("heading", name="Como mudar o enquadramento de uma cena sem recriar os personagens").is_visible()
            assert static.locator(".tutorial>li").count() == 5
            assert '"shotType": "close_up"' in static.locator("#exemplos").inner_text()
            static.get_by_role("link", name="Guia prática", exact=True).click()
            assert static.url.endswith("#exemplos")
            assert static.locator("video").get_attribute("controls") is not None
            assert static.locator(".advertisement").is_hidden()
            nojs.close()
        passed("guide, navigation and media markup readable without JavaScript on mobile/desktop")

        # Execute the unchanged loader in a synthetic DOM. Capture script append
        # without making a network request or enabling ads on any served file.
        mock = browser.new_page()
        mock.route("**/*", lambda r: r.fulfill(content_type="text/html", body='<html><body><aside class="advertisement" hidden><ins class="adsbygoogle"></ins></aside></body></html>'))
        loader = (ROOT / "adsense.js").read_text(encoding="utf-8")
        for path in ["/", "/index.html", "/contact.html", "/privacy.html", "/terms.html", "/404.html", "/missing", "/cineforge-3d-studio/", "/editor/", "/nested/index.html"]:
            for clean, ready in [(True, True), (False, True), (True, False)]:
                mock.goto(BASE + path)
                mock.evaluate("""([clean,ready])=>{window.cineforgeStorageClean=clean;
                    document.documentElement.dataset.adsenseReady=String(ready);
                    window.appended=[];document.head.append=e=>window.appended.push(e.src)}""", [clean, ready])
                mock.evaluate(loader)
                expected = 1 if path in ["/", "/index.html"] and clean and ready else 0
                assert mock.evaluate("window.appended.length") == expected, (path, clean, ready)
        passed("future manual loader restricted to / and /index.html; cleanup and readiness fail closed (simulation only)")
        browser.close()
finally:
    server.shutdown()
    server.server_close()
    (OUT / "results.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print("Artifacts:", OUT)
