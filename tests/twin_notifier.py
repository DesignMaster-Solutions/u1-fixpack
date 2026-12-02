"""Run the night-alarm notifier recipe (docs/alarm-on-pause.md) on Snapmaker's pinned u1-moonraker,
driven by U1 Twin's simulated filament runout (github.com/coo001/u1-twin, forum topic 44609).

    python tests/twin_notifier.py --twin <u1-twin> --moonraker <u1-moonraker@ed7b375> --python <venv python>

Both [notifier] blocks of the doc are loaded, each pointed at a local json:// listener instead of
ntfy, so nothing leaves the machine. Exit 0 only if: recipe 1 (paused, error, cancelled) receives
paused then cancelled with the file name in the body, and recipe 2 (error, cancelled) stays silent on
the pause and receives cancelled. Klippy is simulated: the NIGHT_ALARM macro half is NOT exercised.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

HOOK_PORT = 18999
NOTIFIERS = f"""[notifier night_alarm]
url: json://127.0.0.1:{HOOK_PORT}/recipe1
events: paused, error, cancelled
title: Snapmaker U1
body: U1 {{event_name}}: {{event_args[1].filename}}
[notifier night_alarm_refill_safe]
url: json://127.0.0.1:{HOOK_PORT}/recipe2
events: error, cancelled
title: Snapmaker U1
body: U1 {{event_name}} {{event_message}}{{event_args[1].filename if event_args else ""}}
"""
got = []


class Hook(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        got.append((time.time(), self.path, json.loads(body or b"{}")))
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass


def call(base, path, method="GET"):
    req = urllib.request.Request(base + path, method=method, data=b"" if method == "POST" else None)
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.load(r)["result"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--twin", required=True)
    ap.add_argument("--moonraker", required=True)
    ap.add_argument("--python", required=True)
    ap.add_argument("--port", type=int, default=7126)
    ap.add_argument("--with-dashboard", action="store_true",
                    help="keep a websocket printer.objects.subscribe open (u1twin record), as Fluidd/an app would")
    a = ap.parse_args()
    threading.Thread(target=HTTPServer(("127.0.0.1", HOOK_PORT), Hook).serve_forever, daemon=True).start()
    data = tempfile.mkdtemp(prefix="twin-notifier-")
    launcher = (
        "import sys; from u1twin import cli; "
        f"cli.CONF += {NOTIFIERS.replace(chr(123), chr(123) * 2).replace(chr(125), chr(125) * 2)!r}; "  # CONF goes through str.format
        "sys.exit(cli.main(sys.argv[1:]))"
    )
    args = ["up", "--scenario", "idle", "--on-start", "filament_runout", "--data", data, "--port", str(a.port),
            "--moonraker", a.moonraker, "--python", a.python]
    if sys.platform == "darwin":
        args += ["--shim", os.path.join(a.twin, "shim")]
    log = open(os.path.join(data, "twin.log"), "w")
    twin = subprocess.Popen([a.python, "-c", launcher, *args], cwd=a.twin, stdout=log, stderr=subprocess.STDOUT,
                            env={**os.environ, "PYTHONPATH": a.twin})
    base = f"http://127.0.0.1:{a.port}"
    states = []
    try:
        for _ in range(60):
            try:
                if call(base, "/server/info")["klippy_state"] == "ready":
                    break
            except Exception:
                pass
            if twin.poll() is not None:
                break
            time.sleep(1)
        else:
            raise SystemExit(f"twin never became ready, log: {data}/twin.log")
        print("notifiers:", [n["name"] for n in call(base, "/server/notifiers/list")["notifiers"]])
        if a.with_dashboard:
            subprocess.Popen([a.python, "-m", "u1twin", "record", base, "--seconds", "60",
                              "--out", os.path.join(data, "dash.jsonl")], cwd=a.twin, stdout=log,
                             stderr=subprocess.STDOUT, env={**os.environ, "PYTHONPATH": a.twin})
            time.sleep(3)
        call(base, "/printer/print/start?filename=twin_4color_cube.gcode", "POST")
        for _ in range(90):
            st = call(base, "/printer/objects/query?print_stats")["status"]["print_stats"]["state"]
            if not states or states[-1] != st:
                states.append(st)
            if st == "paused":
                break
            time.sleep(1)
        time.sleep(3)  # recipe 2 must stay quiet on the pause
        call(base, "/printer/print/cancel", "POST")
        time.sleep(5)
    finally:
        twin.terminate()
        twin.wait(20)
    print("print_stats states:", states)
    for t, path, msg in got:
        print(f"{time.strftime('%H:%M:%S', time.localtime(t))} {path} title={msg.get('title')!r} body={msg.get('message')!r}")
    r1 = [m.get("message", "") for _, p, m in got if p.endswith("recipe1")]
    r2 = [m.get("message", "") for _, p, m in got if p.endswith("recipe2")]
    ok = ("paused" in states
          and [b.split(":")[0] for b in r1] == ["U1 paused", "U1 cancelled"]
          and all("twin_4color_cube.gcode" in b for b in r1)
          and len(r2) == 1 and r2[0].startswith("U1 cancelled"))
    print("PASS" if ok else f"FAIL (twin log: {data}/twin.log)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
