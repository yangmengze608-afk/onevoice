"""Synthetic keyboard-shortcut check (fixture mode). Key events are synthesized by agent-desktop for the app process:
this is NOT a physical keyboard test. Usage: python3 keys.py --output NEW.jsonl"""
import argparse, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from axlib import *
ap = argparse.ArgumentParser(); ap.add_argument("--output", required=True, type=Path)
R = Recorder(ap.parse_args().output)
def key(combo): call("press", "--app", APP, combo)
rows = launch("--fixture", "--fixture-delay=1")
typein("input", "孙子 生日 礼物 还没买"); until(lambda r: find(r, "row-rule"))
key("cmd+1"); rows = until(lambda r: find(r, "preview-text")); assert name(rows, "preview-text") == "孙子 生日 礼物 还没买"
R.rec("⌘1 previews the original", rows)
key("escape"); rows = until(lambda r: find(r, "row-original") and not find(r, "preview-text")); R.rec("Esc returns", rows)
key("cmd+2"); rows = until(lambda r: find(r, "preview-text")); assert name(rows, "preview-text") == "孙子，生日，礼物，还没买。"
R.rec("⌘2 previews the rule sentence", rows); key("escape"); until(lambda r: not find(r, "preview-text"))
key("cmd+shift+g"); rows = until(lambda r: find(r, "show"), t=6); R.rec("⇧⌘G asks AI; result staged", rows)
key("cmd+3"); rows = until(lambda r: find(r, "diff-summary")); R.rec("⌘3 opens the comparison", rows)
key("escape"); rows = until(lambda r: has_text(r, "已放弃 AI 建议")); R.rec("Esc in comparison rejects the suggestion", rows)
key("cmd+shift+g"); until(lambda r: find(r, "show"), t=6); key("cmd+3"); until(lambda r: find(r, "diff-summary"))
key("cmd+shift+return"); rows = until(lambda r: has_text(r, "测试确认（AI 建议）")); R.rec("⇧⌘↩ confirms (fixture: no sound)", rows)
key("cmd+shift+g"); until(lambda r: find(r, "cancel-ai")); key("cmd+shift+k"); rows = until(lambda r: has_text(r, "已取消 AI"))
R.rec("⇧⌘K cancels AI", rows)
quit_app(); print("ALL PASS")
