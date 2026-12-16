"""Shared AX helpers for OneVoice 2.3.0-beta acceptance (agent-desktop, headless semantic AX actions).
These are automated AX actions, NOT physical key presses and NOT a VoiceOver user listening."""
import json, os, subprocess, time
from pathlib import Path
APP = "local.onevoice.beta"
APP_PATH = str(Path.home() / "Applications/OneVoice Beta.app")
env = dict(os.environ)

def call(*cmd):
    r = subprocess.run(["agent-desktop", *cmd], env=env, text=True, capture_output=True, timeout=25)
    v = json.loads(r.stdout)
    if not v.get("ok"): raise RuntimeError(v.get("error"))
    return v["data"]

def walk(n):
    yield n
    for c in n.get("children", []): yield from walk(c)

def snap(): return list(walk(call("snapshot", "--app", APP)["tree"]))
def nid(r): return (r.get("native_id") or {}).get("value")
def find(rows, key): return next((r for r in rows if nid(r) == key or r.get("name") == key), None)
def name(rows, key): return (find(rows, key) or {}).get("name")
def value(rows, key): return (find(rows, key) or {}).get("value")
def has_text(rows, part): return any(part in (r.get("name") or "") or part in str(r.get("value") or "") for r in rows)
def focused(rows): return [nid(r) or r.get("name") for r in rows if "focused" in r.get("states", [])]

def until(pred, t=15, poll=0.15):
    end = time.monotonic() + t; rows = []
    while time.monotonic() < end:
        try: rows = snap()
        except RuntimeError: time.sleep(0.3); continue
        if pred(rows): return rows
        time.sleep(poll)
    raise AssertionError("timeout; visible: " + json.dumps([r.get("name") for r in rows if r.get("name")][:90], ensure_ascii=False))

def press(rows, key):
    n = find(rows, key)
    assert n is not None and "disabled" not in n.get("states", []), f"not pressable: {key}"
    call("click", n["ref_id"])

def typein(key, text):
    n = find(snap(), key); call("focus", n["ref_id"]); call("type", find(snap(), key)["ref_id"], text)

def settext(key, text):
    n = find(snap(), key)
    try: call("set-value", n["ref_id"], text)
    except Exception:
        call("focus", n["ref_id"]); call("type", n["ref_id"], text)

def order(rows):
    """Visible order of the choice area: deterministic rows then the fixed AI slot."""
    ids = [nid(r) for r in rows if nid(r) in ("row-original", "row-rule", "ai-slot")]
    return ids

def launch(*args):
    quit_app()
    subprocess.run(["open", "-n", APP_PATH, "--args", *args], check=True)
    return until(lambda r: find(r, "input") is not None, t=20)

def quit_app():
    subprocess.run(["osascript", "-e", f'tell application id "{APP}" to quit'], capture_output=True)
    for _ in range(40):
        if subprocess.run(["pgrep", "-f", "OneVoice Beta.app/Contents/MacOS/OneVoiceBeta"], capture_output=True).returncode: return
        time.sleep(0.25)

class Recorder:
    def __init__(self, path: Path, shots: Path | None = None):
        self.f = path.open("x"); self.shots = shots; self.n = 0
    def rec(self, check, rows=None, shot=None, **kw):
        row = dict(check=check, t=round(time.time(), 3), **kw)
        if rows is not None:
            row.update(status=name(rows, "status"), focus=focused(rows), order=order(rows), input=value(rows, "input"))
        if shot and self.shots:
            self.n += 1; p = self.shots / f"{self.n:02d}_{shot}.png"
            subprocess.run(["agent-desktop", "screenshot", "--app", APP, str(p)], env=env, capture_output=True, timeout=25)
            row["shot"] = p.name
        print(json.dumps(row, ensure_ascii=False), file=self.f, flush=True)
        print("PASS", check)
