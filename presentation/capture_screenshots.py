"""Capture real screenshots of the challenge and CyberChef via headless Edge + CDP.

Usage (with the app running on 127.0.0.1:5000):
    pip install websocket-client
    python presentation/capture_screenshots.py [out_dir]
"""
import base64, json, os, subprocess, sys, tempfile, time, urllib.request
import websocket

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "screenshots")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9333
prof = tempfile.mkdtemp(prefix="edgeprof-")
proc = subprocess.Popen([EDGE, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}",
                         "--window-size=1400,860", "--hide-scrollbars", "--no-first-run", "about:blank"])
time.sleep(3)
tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]
ws = websocket.create_connection(ws_url, timeout=60)
mid = 0


def cdp(method, **params):
    global mid
    mid += 1
    ws.send(json.dumps({"id": mid, "method": method, "params": params}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == mid:
            return m.get("result", m)


def go(url, wait=2.0):
    cdp("Page.navigate", url=url)
    time.sleep(wait)


def js(expr):
    return cdp("Runtime.evaluate", expression=expr, awaitPromise=True)


def shot(name, w=1400, h=860, scale=1):
    cdp("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=False)
    time.sleep(0.6)
    data = cdp("Page.captureScreenshot", format="png")["data"]
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(base64.b64decode(data))
    print("saved", name)


cdp("Page.enable")
cdp("Runtime.enable")
cdp("Emulation.setDeviceMetricsOverride", width=1400, height=860, deviceScaleFactor=1, mobile=False)

BASE = "http://127.0.0.1:5000"
go(BASE + "/")
shot("01_site_home.png", 1100, 620)

js("document.getElementById('order_id').value='1001'; document.querySelector('button').click();")
time.sleep(1.5)
shot("02_site_result.png", 1100, 620)

go("view-source:" + BASE + "/")
js("window.scrollTo(0, document.body.scrollHeight)")
shot("03_source.png", 1100, 620)

go(BASE + "/robots.txt")
shot("04_robots.png", 700, 220)

# Get the real secret from the vault for CyberChef
req = urllib.request.Request(BASE + "/api/v2/order", data=json.dumps({"order_id": "0000", "role": "admin"}).encode(),
                             headers={"Content-Type": "application/json"}, method="POST")
secret = json.load(urllib.request.urlopen(req))["secret"]
recipe = "From_Hex('Auto')From_Base64('A-Za-z0-9%2B/%3D',true,false)ROT13(true,true,false,13)"
inp = base64.b64encode(secret.encode()).decode().rstrip("=")
cdp("Emulation.setDeviceMetricsOverride", width=1600, height=900, deviceScaleFactor=1, mobile=False)
go(f"https://gchq.github.io/CyberChef/#recipe={recipe}&input={inp}", wait=10)
cdp("Page.reload")
time.sleep(10)
shot("05_cyberchef.png", 1600, 900)

ws.close()
proc.terminate()
