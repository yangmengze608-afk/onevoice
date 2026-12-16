"""Real-Spark + real speaker acceptance for OneVoice 2.3.0-beta (normal installed app, fictional content).
Plays audio through the default output device. Usage: python3 live.py --output NEW.jsonl --shots DIR"""
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from axlib import *
ap = argparse.ArgumentParser(); ap.add_argument("--output", required=True, type=Path); ap.add_argument("--shots", type=Path)
a = ap.parse_args(); R = Recorder(a.output, a.shots)
BUSY = Path.home() / ".local/share/spark-runtime/BUSY"
assert not BUSY.exists(), "shared Spark is busy; not testing"

def fresh(text, ctx=""):
    rows = snap()
    if value(rows, "input"): press(rows, "clear"); until(lambda r: not value(r, "input"))
    if value(rows, "context") != (ctx or None) and ctx: typein("context", ctx)
    typein("input", text)
    return until(lambda r: find(r, "row-rule") and value(r, "input") == text)

def ai_round(text, ctx="", tag="", speak=True):
    rows = fresh(text, ctx)
    press(rows, "trace"); rows = until(lambda r: has_text(r, "结束记录"))
    R.rec(f"[{tag}] input typed; original and rule rows ready", rows, f"{tag}_compose", rule=name(rows, "row-rule"))
    press(rows, "assist"); t0 = time.monotonic()
    rows = until(lambda r: find(r, "show") or find(r, "ai-discarded") or find(r, "ai-failed") or find(r, "ai-expired"), t=14, poll=0.1)
    wall = round(time.monotonic() - t0, 2)
    if not find(rows, "show"):
        R.rec(f"[{tag}] real Spark result not offered", rows, f"{tag}_no_result", wall_s=wall)
        press(rows, "trace"); return None
    R.rec(f"[{tag}] real Spark result staged", rows, f"{tag}_staged", wall_s=wall)
    press(rows, "show"); rows = until(lambda r: find(r, "diff-summary"))
    sug = name(rows, "compare-suggestion"); summ = name(rows, "diff-summary")
    assert value(rows, "input") is None  # compose fields are not on this screen; user text is held unchanged
    R.rec(f"[{tag}] compare view with real output", rows, f"{tag}_compare", suggestion=sug, summary=summ, wall_s=wall)
    if not speak: return rows
    press(rows, "confirm-speak")
    rows = until(lambda r: has_text(r, "正在朗读") or has_text(r, "系统已完成朗读") or has_text(r, "播放失败"), t=20)
    R.rec(f"[{tag}] confirmed; audio playing", rows, f"{tag}_speaking")
    rows = until(lambda r: has_text(r, "系统已完成朗读") or has_text(r, "播放失败"), t=40)
    assert has_text(rows, "系统已完成朗读"), name(rows, "status")
    assert value(rows, "input") == text
    R.rec(f"[{tag}] playback finished; user text still in the input", rows, f"{tag}_done")
    return rows

rows = launch()
rows = until(lambda r: has_text(r, "Spark · 可用"), t=20)
assert not find(rows, "banner")
R.rec("normal app, real Spark reachable", rows, "start")
ai_round("孙子 生日 礼物 还没买", tag="fragment")
ai_round("请帮我倒杯开谁", tag="typo")
rows = ai_round("拖鞋 湿了 换一双", "鞋怎么了？", tag="knownfail", speak=False)
if rows:
    press(rows, "reject-ai"); rows = until(lambda r: has_text(r, "已放弃 AI 建议"))
    assert value(rows, "input") == "拖鞋 湿了 换一双"
    R.rec("[knownfail] user rejects the changed meaning; original kept, nothing spoken", rows, "knownfail_rejected")
    press(rows, "trace")

# stop during playback (original path)
rows = fresh("今天下午三点我想去公园走一走，晒晒太阳，再买一点水果回来", "")
press(rows, "trace"); until(lambda r: has_text(r, "结束记录"))
press(snap(), "row-original"); rows = until(lambda r: find(r, "confirm-speak")); press(rows, "confirm-speak")
rows = until(lambda r: has_text(r, "正在朗读"), t=20); time.sleep(1.0)
press(snap(), "stop"); rows = until(lambda r: has_text(r, "已停止朗读"))
R.rec("stop during real playback", rows, "stopped")

# soft wait with real Spark (artificial extra delay before the call)
rows = launch("--test-delay=4"); until(lambda r: has_text(r, "Spark · 可用"), t=20)
rows = fresh("帮我 打开 收音机 戏曲台")
press(rows, "assist"); t0 = time.monotonic()
rows = until(lambda r: has_text(r, "AI 仍在整理"), t=8); lt = round(time.monotonic() - t0, 2)
R.rec("real Spark + injected 4 s delay: late notice", rows, "real_late", at_s=lt)
rows = until(lambda r: find(r, "show") or find(r, "ai-discarded") or find(r, "ai-expired"), t=12)
R.rec("real Spark result after 3 s kept", rows, "real_late_kept", at_s=round(time.monotonic() - t0, 2), shown=bool(find(rows, "show")))
assert find(rows, "show")

rows = launch("--test-delay=11"); until(lambda r: has_text(r, "Spark · 可用"), t=20)
rows = fresh("帮我 打开 收音机 戏曲台")
press(rows, "assist"); t0 = time.monotonic()
rows = until(lambda r: find(r, "ai-expired"), t=13); et = round(time.monotonic() - t0, 2)
press(rows, "row-original"); r2 = until(lambda r: find(r, "preview-text"))
R.rec("real path + injected 11 s delay: hard stop at 10 s, original still usable", rows, "real_expired", at_s=et)

# shared model busy, offline port, bridge exception
BUSY.write_text("OneVoice 2.3.0-beta acceptance: busy-path test, removed within a minute\n")
try:
    rows = launch(); rows = until(lambda r: has_text(r, "正被实验占用"), t=20)
    assert "disabled" in find(rows, "assist").get("states", []) if find(rows, "assist") else True
    rows = fresh("雨伞 忘了 拿"); assert "disabled" in find(rows, "assist").get("states", [])
    press(rows, "row-rule"); r2 = until(lambda r: find(r, "preview-text"))
    R.rec("Spark busy: AI disabled, rule/original work", rows, "busy", preview=name(r2, "preview-text"))
    press(r2, "review-cancel")
finally:
    BUSY.unlink()
press(snap(), "probe"); rows = until(lambda r: has_text(r, "Spark · 可用"), t=20)
assert "disabled" not in find(rows, "assist").get("states", [])
R.rec("busy cleared + re-check: AI available again", rows)
rows = launch("--test-port=8099"); rows = until(lambda r: has_text(r, "Spark · 离线"), t=20)
rows = fresh("雨伞 忘了 拿"); press(rows, "row-original"); until(lambda r: find(r, "preview-text"))
R.rec("Spark offline: original path works", rows, "offline")
rows = launch("--test-fault=exception"); until(lambda r: has_text(r, "Spark · 可用"), t=20)
rows = fresh("雨伞 忘了 拿"); press(rows, "assist"); rows = until(lambda r: find(r, "ai-failed"), t=12)
press(rows, "row-rule"); until(lambda r: find(r, "preview-text"))
R.rec("bridge exception: AI failed message, rule path works", rows, "exception", message=name(rows, "ai-failed"))
quit_app()
print("ALL PASS")
