import os
import threading
from functools import wraps
from flask import Flask, jsonify, request, Response, make_response
from flask_cors import CORS
from playwright.sync_api import sync_playwright

app = Flask(__name__)
PORTAL_URL = "https://schmgr.unn.edu.ng/LoginHostel.aspx?sent=e01a1733-1f93-4214-b6a5-7964ae2eda21"
ACCESS_PIN = os.environ.get("ACCESS_PIN", "")
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "").rstrip("/")
if not ACCESS_PIN:
    raise RuntimeError("Set ACCESS_PIN in the hosting provider's environment variables.")
if not FRONTEND_ORIGIN:
    raise RuntimeError("Set FRONTEND_ORIGIN to your GitHub Pages website URL.")

CORS(app, resources={r"/api/*": {"origins": FRONTEND_ORIGIN}}, supports_credentials=False)

lock = threading.RLock()
pw = browser = context = page = None
last_error = ""

def authorized(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if request.headers.get("X-Access-Pin", "") != ACCESS_PIN:
            return jsonify({"error": "Access denied. Check your private access PIN."}), 401
        return fn(*args, **kwargs)
    return wrapper

def get_page():
    global pw, browser, context, page
    if browser and browser.is_connected() and page and not page.is_closed():
        return page
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    page.set_default_timeout(10000)
    return page

@app.get("/api/health")
def health():
    return jsonify({"ok": True, "service": "UNN Hostel Assistant API"})

@app.post("/api/start")
@authorized
def start():
    global last_error
    with lock:
        try:
            p = get_page()
            if not p.url or p.url == "about:blank":
                p.goto(PORTAL_URL, wait_until="domcontentloaded", timeout=60000)
            return jsonify({"ok": True, "url": p.url})
        except Exception as exc:
            last_error = str(exc)
            return jsonify({"error": "Could not open UNN portal: " + str(exc)}), 500

@app.get("/api/screenshot")
@authorized
def screenshot():
    with lock:
        if not page or page.is_closed():
            return jsonify({"error": "Open the portal first."}), 409
        try:
            return Response(page.screenshot(type="jpeg", quality=65), mimetype="image/jpeg",
                            headers={"Cache-Control": "no-store"})
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

@app.post("/api/click")
@authorized
def click():
    with lock:
        if not page or page.is_closed():
            return jsonify({"error": "Open the portal first."}), 409
        try:
            page.mouse.click(float(request.json["x"]), float(request.json["y"]))
            return jsonify({"ok": True})
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400

@app.post("/api/type")
@authorized
def type_text():
    with lock:
        if not page or page.is_closed():
            return jsonify({"error": "Open the portal first."}), 409
        value = str((request.json or {}).get("text", ""))
        if len(value) > 2000:
            return jsonify({"error": "Text too long."}), 400
        try:
            page.keyboard.type(value, delay=15)  # Never log or persist typed credentials.
            return jsonify({"ok": True})
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

@app.post("/api/press")
@authorized
def press():
    allowed = {"Enter", "Tab", "Shift+Tab", "Backspace", "Escape", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"}
    key = str((request.json or {}).get("key", ""))
    if key not in allowed:
        return jsonify({"error": "Key not enabled."}), 400
    with lock:
        if not page or page.is_closed():
            return jsonify({"error": "Open the portal first."}), 409
        try:
            page.keyboard.press(key)
            return jsonify({"ok": True})
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

@app.get("/api/status")
@authorized
def status():
    with lock:
        if not page or page.is_closed():
            return jsonify({"connected": False, "url": "", "title": "", "visibleText": "", "error": last_error})
        try:
            return jsonify({"connected": True, "url": page.url, "title": page.title(),
                            "visibleText": page.locator("body").inner_text(timeout=4000)[:7000],
                            "error": last_error})
        except Exception as exc:
            return jsonify({"connected": True, "url": page.url, "title": "",
                            "visibleText": "", "error": str(exc)})

@app.post("/api/stop")
@authorized
def stop():
    global pw, browser, context, page
    with lock:
        try:
            if browser: browser.close()
            if pw: pw.stop()
        except Exception:
            pass
        browser = context = page = pw = None
        return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
