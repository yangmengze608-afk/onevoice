"""Fixture-mode AX acceptance for OneVoice 2.3.0-beta. Fixture replays recorded Spark outputs (no Spark, no sound).
Usage: python3 ax_fixture.py --output NEW.jsonl [--shots DIR]"""
import argparse, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from axlib import *
ap = argparse.ArgumentParser(); ap.add_argument("--output", required=True, type=Path); ap.add_argument("--shots", type=Path)
a = ap.parse_args(); R = Recorder(a.output, a.shots)

def fresh(text, ctx=None):
    rows = snap()
    if value(rows, "input"): press(rows, "clear"); until(lambda r: not value(r, "input"))
    if ctx: typein("context", ctx)
    typein("input", text)
    return until(lambda r: find(r, "row-rule") and value(r, "input") == text)

# ---------- A. normal fixture (1 s) ----------
rows = launch("--fixture", "--fixture-delay=2.5")
assert has_text(rows, "测试夹具")
rows = fresh("孙子 生日 礼物 还没买")
base = order(rows)
assert base == ["row-original", "row-rule", "ai-slot"], base
assert name(rows, "row-original") == "原文，孙子 生日 礼物 还没买"
R.rec("deterministic rows appear instantly without Spark", rows, "compose", rule=name(rows, "row-rule"))
press(rows, "assist")
rows = until(lambda r: find(r, "cancel-ai"))
assert order(rows) == base
R.rec("AI working: slot changes in place, order unchanged", rows, "working")
press(rows, "row-original")
rows = until(lambda r: find(r, "preview-text"))
assert name(rows, "preview-text") == "孙子 生日 礼物 还没买" and has_text(rows, "AI 仍在后台整理")
time.sleep(2.6); rows = snap()
assert name(rows, "preview-text") == "孙子 生日 礼物 还没买" and not find(rows, "diff-summary")
R.rec("original usable during inference; late result does not replace the open preview", rows, "original_during_ai")
press(rows, "review-cancel")
rows = until(lambda r: find(r, "show"))
assert order(rows) == base and value(rows, "input") == "孙子 生日 礼物 还没买"
R.rec("result staged in the fixed slot; user text untouched", rows, "staged")
press(rows, "show")
rows = until(lambda r: find(r, "diff-summary"))
assert name(rows, "compare-suggestion") == "AI 建议：我还没给孙子买生日礼物。"
assert name(rows, "compare-original") == "你写的：孙子 生日 礼物 还没买"
assert find(rows, "warning") and "stop" in [nid(x) for x in rows if "disabled" in x.get("states", [])]
assert find(rows, "confirm-meaning-warning"), "Missing reminder next to compare confirmation"
assert "AI 可能改变原意" in name(rows, "confirm-meaning-warning")
assert "朗读前请核对" in name(rows, "confirm-meaning-warning")
assert "还没有朗读" in name(rows, "status")
R.rec("compare view: original + suggestion + readable change list + warning; nothing spoken", rows, "compare",
      summary=name(rows, "diff-summary"))
press(rows, "edit")
rows = until(lambda r: find(r, "edit-field"))
assert not find(rows, "confirm-speak")
typein("edit-field", "我还没给孙子买生日礼物，明天去买。")  # AX type replaces the selected field text
press(snap(), "finish-edit")
rows = until(lambda r: has_text(r, "已修改，请再次确认"))
assert name(rows, "compare-suggestion") == "你改过的句子：我还没给孙子买生日礼物，明天去买。", name(rows, "compare-suggestion")
R.rec("edit requires re-confirmation; diff recomputed against the original", rows, "edited", summary=name(rows, "diff-summary"))
press(rows, "confirm-speak")
rows = until(lambda r: has_text(r, "测试确认（AI 建议）：我还没给孙子买生日礼物，明天去买。"))
assert value(rows, "input") == "孙子 生日 礼物 还没买" and find(rows, "assist")
R.rec("explicit confirmation completes the turn; user text still there; AI request cleared", rows, "confirmed")

# known failure (recorded V9 output that changed meaning): user sees the change and rejects it
rows = fresh("拖鞋 湿了 换一双", "鞋怎么了？")
press(rows, "assist"); rows = until(lambda r: find(r, "show")); press(rows, "show")
rows = until(lambda r: find(r, "diff-summary"))
summ = name(rows, "diff-summary")
assert name(rows, "compare-suggestion") == "AI 建议：请换一双湿的拖鞋。" and "删除" in summ and "「拖鞋湿了」" in summ, summ
R.rec("known meaning-change case (V9 w04) shown with deletion highlighted", rows, "known_failure", summary=summ)
press(rows, "reject-ai")
rows = until(lambda r: has_text(r, "已放弃 AI 建议"))
assert value(rows, "input") == "拖鞋 湿了 换一双" and find(rows, "assist") and not find(rows, "show")
R.rec("reject returns to compose, keeps the user's words, discards suggestion", rows, "rejected")
press(rows, "assist"); rows = until(lambda r: find(r, "show")); press(rows, "show")
rows = until(lambda r: find(r, "use-original")); press(rows, "use-original")
rows = until(lambda r: find(r, "preview-text"))
assert name(rows, "preview-text") == "拖鞋 湿了 换一双" and name(rows, "preview-source") == "来源：原文"
press(rows, "confirm-speak")
rows = until(lambda r: has_text(r, "测试确认（原文）：拖鞋 湿了 换一双"))
R.rec("switch to original from the compare view, then confirm", rows)

# typo repair
rows = fresh("我的手机没点了")
press(rows, "assist"); rows = until(lambda r: find(r, "show")); press(rows, "show")
rows = until(lambda r: find(r, "diff-summary"))
assert "「点」改为「电」" in name(rows, "diff-summary")
R.rec("typo repair shown as a replacement", rows, "typo", summary=name(rows, "diff-summary"))
press(rows, "reject-ai"); until(lambda r: find(r, "assist"))

# stale requests
rows = fresh("扶我 起来 腿软")
press(rows, "assist"); until(lambda r: find(r, "cancel-ai"))
typein("input", " 快")
rows = until(lambda r: has_text(r, "之前的 AI 结果已作废"))
time.sleep(1.5); rows = snap()
assert not find(rows, "show") and find(rows, "assist")
R.rec("editing input during inference invalidates the request; late result ignored", rows)
press(rows, "assist"); rows = until(lambda r: find(r, "show"))
typein("input", "了")
rows = until(lambda r: has_text(r, "之前的 AI 结果已作废"))
assert not find(rows, "show")
R.rec("editing input after a result discards the ready suggestion", rows)
press(rows, "assist"); rows = until(lambda r: find(r, "cancel-ai")); press(rows, "cancel-ai")
rows = until(lambda r: has_text(r, "已取消 AI")); time.sleep(1.5); rows = snap()
assert not find(rows, "show")
R.rec("user cancel: no late insertion", rows)

# ---------- B. 5 s: soft wait keeps the result ----------
rows = launch("--fixture", "--fixture-delay=5")
rows = fresh("帮我 打开 收音机 戏曲台")
press(rows, "assist"); t0 = time.monotonic()
rows = until(lambda r: has_text(r, "AI 仍在整理"), t=6)
lt = round(time.monotonic() - t0, 2); assert 2.7 <= lt < 4.5, lt
R.rec("after 3 s the user is told AI is still working and can use the original", rows, "late", at_s=lt)
rows = until(lambda r: find(r, "show"), t=8)
rt = round(time.monotonic() - t0, 2)
press(rows, "show"); rows = until(lambda r: find(r, "diff-summary"))
assert name(rows, "compare-suggestion") == "AI 建议：帮我打开收音机的戏曲台。"
R.rec("result between 3 and 10 s is kept (not discarded)", rows, at_s=rt)

# ---------- C. 12 s: hard stop at 10 s ----------
rows = launch("--fixture", "--fixture-delay=12")
rows = fresh("孙子 生日 礼物 还没买")
press(rows, "assist"); t0 = time.monotonic()
rows = until(lambda r: find(r, "ai-expired"), t=13)
et = round(time.monotonic() - t0, 2); assert 9.5 <= et < 11.5, et
R.rec("over 10 s: stop waiting, fall back to the basic path", rows, "expired", at_s=et)
time.sleep(3); rows = snap()
assert find(rows, "ai-expired") and not find(rows, "show")
press(rows, "row-rule"); rows = until(lambda r: find(r, "preview-text"))
assert name(rows, "preview-text") == "孙子，生日，礼物，还没买。"
R.rec("late result after hard stop ignored; rule path still works", rows)

# ---------- D. faults ----------
for err, key in (("guard", "ai-discarded"), ("busy", "ai-failed"), ("offline", "ai-failed")):
    rows = launch("--fixture", f"--fixture-error={err}")
    rows = fresh("雨伞 忘了 拿")
    press(rows, "assist"); rows = until(lambda r: find(r, key))
    press(rows, "row-original"); r2 = until(lambda r: find(r, "preview-text"))
    assert name(r2, "preview-text") == "雨伞 忘了 拿"
    R.rec(f"fault '{err}': message shown, original path still works", rows, f"fault_{err}", message=name(rows, key))
quit_app()
print("ALL PASS")
