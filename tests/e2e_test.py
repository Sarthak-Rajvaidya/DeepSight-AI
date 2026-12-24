"""Browser end-to-end test. Needs the backend on :8000, `npm run dev` on :5173 and
`pip install playwright && playwright install chromium`. It deletes stored history first.

A fake camera plays sample_data/street_bus_people.jpg, so this checks the plumbing,
not real-world accuracy. Run: python tests/e2e_test.py [screenshot_dir]
"""
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://localhost:5173"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
SPY = """window.__spoken = [];
if (window.speechSynthesis) window.speechSynthesis.speak = (u) => window.__spoken.push(u.text);"""


def fake_camera_file() -> Path:
    frame = cv2.resize(cv2.imread(str(ROOT / "sample_data/street_bus_people.jpg")), (600, 800))
    canvas = np.zeros((800, 1066, 3), np.uint8)
    canvas[:, 233:833] = frame
    path = Path(tempfile.mkdtemp()) / "camera.y4m"
    yuv = cv2.cvtColor(canvas[:, :1064], cv2.COLOR_BGR2YUV_I420).tobytes()
    with path.open("wb") as handle:
        handle.write(b"YUV4MPEG2 W1064 H800 F10:1 Ip A1:1 C420jpeg\n")
        for _ in range(20):
            handle.write(b"FRAME\n" + yuv)
    return path


def main() -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    args = ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream",
            f"--use-file-for-fake-video-capture={fake_camera_file()}"]
    with sync_playwright() as p:
        browser = p.chromium.launch(args=args)
        context = browser.new_context(viewport={"width": 1440, "height": 950}, permissions=["camera"])
        context.add_init_script(SPY)
        context.request.delete(f"{BASE}/api/history")
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        shot = lambda name: page.screenshot(path=SHOTS / f"{name}.png")

        for transport in ("rest", "websocket"):
            page.goto(f"{BASE}/live")
            page.get_by_label("Transport").select_option(transport)
            page.get_by_role("button", name="Open camera").click()
            page.get_by_role("button", name="Start detection").click()
            expect(page.locator("[data-testid=overlay] rect").first).to_be_visible(timeout=30000)
            expect(page.get_by_text("history saved")).to_be_visible(timeout=15000)
            page.wait_for_timeout(2500)
            assert page.evaluate("window.__spoken.length") > 0, "nothing was announced"
            shot(f"live_{transport}")
            print(f"PASS live camera over {transport}:", page.evaluate("window.__spoken[0]"))

        page.evaluate("document.querySelector('video').srcObject.getVideoTracks()[0].dispatchEvent(new Event('ended'))")
        expect(page.get_by_text("Camera disconnected")).to_be_visible()
        assert "stop and assess" in page.evaluate("window.__spoken.at(-1)")
        expect(page.locator("[data-testid=overlay] rect")).to_have_count(0)
        print("PASS camera disconnect fails safe")

        page.get_by_role("button", name="street bus people").click()
        expect(page.get_by_text("bus", exact=True).first).to_be_visible(timeout=30000)
        print("PASS demo image detection")
        page.get_by_role("link", name="Environment").click()
        expect(page.get_by_text("Vehicles (1)")).to_be_visible()
        shot("environment")
        print("PASS environment page")

        page.goto(f"{BASE}/ocr")
        page.locator("input[type=file]").set_input_files(ROOT / "sample_data/synthetic_sign_hospital.png")
        expect(page.get_by_text("CITY HOSPITAL")).to_be_visible(timeout=30000)
        assert page.evaluate("window.__spoken.at(-1)") == "Text detected: CITY HOSPITAL"
        shot("ocr")
        page.get_by_role("button", name="Clear").click()
        expect(page.get_by_text("CITY HOSPITAL")).to_have_count(0)
        print("PASS OCR upload, announcement, clear")

        page.goto(f"{BASE}/traffic")
        page.get_by_role("button", name="synthetic light red").click()
        expect(page.get_by_text("RED", exact=True)).to_be_visible(timeout=30000)
        shot("traffic")
        print("PASS traffic image")

        page.goto(f"{BASE}/settings")
        page.get_by_label("Larger text").check()
        page.get_by_role("button", name="Save settings").click()
        expect(page.get_by_text("Saved", exact=True)).to_be_visible()
        page.reload()
        expect(page.get_by_label("Larger text")).to_be_checked(timeout=10000)
        page.get_by_label("Larger text").uncheck()
        page.get_by_role("button", name="Save settings").click()
        expect(page.get_by_text("Saved", exact=True)).to_be_visible()
        shot("settings")
        print("PASS settings persist")

        for route, marker in (("/", "Logged detections"), ("/history", "Detection frequency"), ("/about", "AI architecture")):
            page.goto(BASE + route)
            expect(page.get_by_text(marker).first).to_be_visible()
            page.wait_for_timeout(1500)
            shot(route.strip("/") or "dashboard")
        print("PASS dashboard, history, about")

        page.set_viewport_size({"width": 390, "height": 844})
        for route in ("/", "/live", "/history", "/settings", "/environment"):
            page.goto(BASE + route)
            page.wait_for_timeout(800)
            width = page.evaluate("document.documentElement.scrollWidth")
            assert width <= 390, f"{route} scrolls sideways on a phone ({width}px)"
        page.goto(BASE + "/live")
        shot("mobile_live")
        print("PASS phone layout")

        page.route("**/api/detection/frame", lambda r: r.fulfill(status=503, json={"detail": "Model unavailable"}))
        page.get_by_role("button", name="Open camera").click()
        page.get_by_role("button", name="Start detection").click()
        expect(page.get_by_text("Detection failed: Model unavailable")).to_be_visible(timeout=15000)
        page.wait_for_function("window.__spoken.some(t => t.includes('stop and assess'))", timeout=15000)
        print("PASS inference failure fails safe")

        page.unroute("**/api/detection/frame")
        page.goto(BASE + "/live")
        held = []
        page.route("**/api/detection/frame", lambda r: held.append(r))  # never answers
        page.get_by_role("button", name="Open camera").click()
        page.get_by_role("button", name="Start detection").click()
        page.wait_for_function("window.__spoken.some(t => t.includes('stop and assess'))", timeout=9000)
        page.goto("about:blank")
        for route in held:
            try:
                route.abort()
            except Exception:
                pass  # the page already dropped the request
        page.unroute_all(behavior="ignoreErrors")
        print("PASS hung backend fails safe")
        browser.close()

        browser = p.chromium.launch(args=["--use-fake-device-for-media-stream", "--deny-permission-prompts"])
        page = browser.new_page()
        page.goto(f"{BASE}/live")
        page.get_by_role("button", name="Open camera").click()
        expect(page.get_by_role("alert").filter(has_text="amera")).to_be_visible(timeout=10000)
        expect(page.get_by_role("button", name="Start detection")).to_be_disabled()
        print("PASS camera permission denied")
        browser.close()
    assert not errors, errors
    print("Screenshots:", SHOTS)


if __name__ == "__main__":
    main()
