# OneVoice 2.3.0-beta: "AI 帮我整理" (experimental)

**Type less. Express more. AI assists, you decide.** 少打字，说完整；AI 辅助，你来决定。

## How this beta relates to stable 2.2.0
- This is an **experimental competition candidate**. The stable version is still 2.2.0 (`OneVoiceMac/Release22`, `~/Applications/OneVoice.app`, `local.onevoice.product`).
- The beta is kept separate from stable:

| | Beta (2.3.0) | Stable (2.2.0) |
|---|---|---|
| App name | `OneVoice Beta.app` | `OneVoice.app` |
| Bundle ID | `local.onevoice.beta` | `local.onevoice.product` |
| Executable | `OneVoiceBeta` | `OneVoice` |
| Source folder | `OneVoiceMac/Beta23` | `OneVoiceMac/Release22` |
| Logs | `~/Library/Logs/OneVoiceBeta` | `~/Library/Logs/OneVoice` |

- Both can be installed at the same time. To go back to stable, see `../../Submission23/ROLLBACK_TO_220.md`.

## What it does
1. The user types a sentence or a few keywords. The "原文" and "加标点" rows appear immediately, without any model, and can be confirmed and spoken.
2. **"AI 帮我整理（实验）"** is optional. The local Spark-X2.6-4B uses the **frozen V9 prompt** (`resources/prompt_repair_p4.txt`) to turn fragments, typos and jumbled word order into a complete sentence.
3. **guard2** (`resources/guard2.py`, frozen V9 pre-registration) discards outputs where:
   - a number changes;
   - a negation is lost;
   - a direction such as "帮我" or "陪我" flips;
   - the output echoes the partner's words;
   - "请我" appears;
   - the length is abnormal.
4. **Where the result appears.** It goes into a fixed AI slot and is never inserted between items or reordered. The user opens the **compare view** to see their own text next to the suggestion, with additions, replacements and deletions highlighted and a readable change list.
5. **What the user can do next.** Confirm and speak, edit and confirm again, switch to the original, or reject the suggestion. Nothing is spoken before confirmation, and the user's text is never overwritten.

## Waiting rules (soft waiting; supersedes 2.2.0's 3 s hard stop)
| Elapsed | Behaviour |
|---|---|
| 0–3 s | Normal generation, with a progress indicator. |
| 3–10 s | Generation continues and the result is not discarded. The user is told the AI is still working and can keep waiting, cancel, or use the original or rule row. |
| Over 10 s | The app stops waiting and falls back to the basic path. 10 s is an engineering parameter chosen for this beta. |

**Late or stale results are ignored when:**
- the input or the partner's text has changed;
- the user cancelled;
- the expression is finished.

**Basic functions always work.** Inference never blocks typing or the basic path. Even when Spark is busy (BUSY file), offline or failing, typing and the original and rule rows still work.

## Limits (the beta UI says this too)
- **Meaning can change.** Both frozen confirmation sets failed the pre-registered meaning-change gate (at most 3/36): V8 had 5/36 flagged by each AI judge; V9 had 5/36 and 6/36. The recorded V9 case "拖鞋 湿了 换一双" (the slippers got wet; change them) → "请换一双湿的拖鞋。" (put on a pair of wet slippers) passed guard2 despite changing the meaning. The diff and user confirmation help the user check, but **cannot guarantee the meaning is kept**.
- **Review exact text before speaking.** Build 2300.2 adds a short reminder directly above the compare-and-speak controls, in addition to the existing warning at the top of the view. Use the original, edit or reject if the suggestion is wrong. The model and frozen guard are unchanged. Historical screenshots and acceptance evidence are from build 2300.1.
- **Not for high-stakes use.** Do not use it for emergency calls for help, medication doses or other high-risk messages.
- **Evidence scope.** V8 and V9 are model-quality confirmation sets built from AI-authored cases and AI judging. Both missed their pre-registered thresholds; these results describe model-output and engineering behavior, not user-efficiency or clinical benefits.

## Build and test
```zsh
app=$(./build.sh)                      # build into a new temporary directory; does not overwrite any installed app
python3 -B tests/verify.py "$app"      # frozen-file hashes / separate identity / speech only after confirm / reproducible build
xcrun swiftc Core.swift tests/main.swift -o /tmp/ov23unit && /tmp/ov23unit tests/rule_parity.json
ditto "$app" ~/Applications/"OneVoice Beta.app"   # only when you want to install
python3 tests/ax_fixture.py --output NEW.jsonl [--shots DIR]   # fixture: replays recorded outputs, no model, no sound
python3 tests/keys.py --output NEW.jsonl                       # synthetic shortcuts; the app must be frontmost
python3 tests/live.py --output NEW.jsonl --shots DIR           # real Spark + real speaker + BUSY/offline/fault
```

**Requirements**
- macOS 14+ and Xcode command-line tools.
- Python 3.10+ at `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3`, `/opt/homebrew/bin/python3` or `/usr/local/bin/python3`.
- The shared local Spark service at `127.0.0.1:8090/v1`, model `spark-x2.6-4b-q4km`.

**Test launch options** (each one shows an orange banner in the app):

| Option | Effect |
|---|---|
| `--fixture` | Replays recorded outputs instead of calling the model |
| `--fixture-delay=S` | Adds a delay to fixture replies |
| `--fixture-error=guard\|busy\|offline` | Fixture returns the named error |
| `--test-delay=S` | Waits S seconds before calling the real Spark |
| `--test-port=N` | Points the bridge at port N (used for the offline test) |
| `--test-fault=exception` | Makes the bridge raise an exception |

**Acceptance results:** `evidence/final_20261214/ACCEPTANCE.md`.

## Keyboard shortcuts
| Action | Shortcut |
|---|---|
| Original | ⌘1 |
| Punctuated | ⌘2 |
| Ask AI to tidy | ⇧⌘G |
| Cancel AI | ⇧⌘K |
| Open AI suggestion | ⌘3 |
| Confirm and speak | ⇧⌘↩ |
| Edit | ⇧⌘E |
| Back / reject | Esc |
| Stop speaking | ⌘. |

The acceptance report documents the shortcut implementation and the available automated evidence.
