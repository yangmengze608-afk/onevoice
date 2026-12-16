# OneVoice 2.3.0-beta engineering acceptance (Claude, 2026-12-14)

**Subject.** The installed `~/Applications/OneVoice Beta.app`:
- bundle `local.onevoice.beta`, 2.3.0 (2300.1);
- executable sha256 `934e70166f23db47b21bfd246ec5e9b6fe90444dbf15f7bf00b4502752805a0e`;
- payload identical to a fresh build of this source (`verify.txt`).

**Stable line not touched.** Stable 2.2.0 (`~/Applications/OneVoice.app`, `local.onevoice.product`) is unchanged; its hash check is in `stable_220_untouched.txt`.

**Evidence tags.**

| Tag | Evidence method | Evidence detail |
|---|---|---|
| [AX] | Accessibility-API automation (agent-desktop) | Checks semantic names, identifiers, focus state and traversal order |
| [keys-synth] | Synthetic key events | Exercises the keyboard-shortcut path |
| [real-model] | Real local Spark | Live inference on the tested Mac |
| [fixture] | Replay of real outputs recorded in V8/V9 | Reproduces the recorded model outputs |
| [playback] | System player callbacks plus the output route | Not an external acoustic recording |
| [state] | Swift unit checks | — |

**This is engineering acceptance only.**
- It does not show that the model has stopped making semantic errors.
- The results are based on AI-authored fictional cases and automated interface checks; this is an engineering evaluation rather than a user study.

## Results by item

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Normal fragment repair | Passed | [real-model][AX] "孙子 生日 礼物 还没买" → "我还没给孙子买生日礼物。". Model 0.817 s; in-app wall time 1.038 s. See `live.jsonl`, `logs/27E16B3A…jsonl` and `live_shots/02–06`. |
| 2 | Typo repair | Passed | [real-model][AX] "请帮我倒杯开谁" → "请帮我倒杯开水。". The rule sentence for the same input is "请帮我倒杯开谁？": the rule misreads "谁" as a question word. Model 0.529 s. See `live_shots/07–11` and `logs/97B37EEA…`. |
| 3 | Original always kept | Passed | [AX] After confirm, reject and use-original, the input field still holds the user's original text. The AI result sits only in its own slot. See `ax_fixture.jsonl` (checks 4, 7, 9) and `live.jsonl` ("user text still in the input"). |
| 4 | Diff between original and rewrite | Passed | [AX] The compare screen shows three layers: text before and after; additions highlighted green and underlined, replacements orange, deletions red with strikethrough; and a text change list read by assistive technology (e.g. "替换：「谁」改为「水」"). See `fixture_shots/05,08,10` and `live_shots/04,09,14`. |
| 5 | Stable candidate order | Passed | [AX] In every state, the order is original → rule → fixed AI slot. The AI result changes content in place; nothing is inserted or reordered. See `ax_fixture.jsonl`, `order` field. |
| 6 | Reject, cancel, edit and re-confirm | Passed | [AX] Reject returns and keeps the original. Cancelling the AI prevents any late insertion. After an edit, "确认并朗读" must be pressed again, and the diff is recomputed against the original. See `ax_fixture.jsonl` (checks 6, 9, 14). |
| 7 | No sound before confirmation | Passed | [AX][playback] In the log, `confirmed` always precedes `audio`/`playStarted` (`logs/*`). The only `speech.speak` call is inside `confirm()` (`verify.txt`). Fixture mode never plays sound. |
| 8 | A result arriving after 3 s but before 10 s is kept | Passed | [fixture][AX] With a 5 s delay, the "仍在整理" notice appears at 3.03 s and the result is kept at 5.02 s. [real-model] With an artificial 4 s delay plus real Spark, the result is kept at about 4.7 s. See `fixture_shots/11` and `live_shots/17–18`. |
| 9 | Fallback after 10 s | Passed | [fixture] 12 s delay: stops at 9.87 s (harness clock, measured after the click returned), and the result that arrives 3 s later is ignored. [real path] Artificial 11 s delay: stops at about 10.1 s, and the original can still be previewed. See `fixture_shots/12` and `live_shots/19`. |
| 10 | Original usable during inference | Passed | [AX] While AI is working, the user can open and preview the original. When the result arrives, it does not replace the open preview. See `fixture_shots/03`. |
| 11 | Old request invalid after input changes | Passed | [AX] Changing the input during inference cancels the request, and the late result is ignored. Changing the input after a result arrives discards that result. See `ax_fixture.jsonl` (checks 12–13). Unit tests cover stale ids. |
| 12 | Model busy, offline and errors | Passed | [real-model][AX] Busy: with the real BUSY file present, AI is disabled while rule and original work; after it is removed and connection rechecked, AI recovers. Offline: port 8099 is unreachable and the original still works. Exception: an injected bridge exception produces a "离线" message and the rule still works. See `live_shots/20–22`. [fixture] Guard rejection, busy and offline messages. |
| 13 | Real Spark inference and raw output | Passed | `logs/*.jsonl` `assistRaw` / `assistLatency`. Frozen V9 prompt / repair_v8 / guard2 are byte-identical (`verify.txt`). |
| 14 | Real speaker playback chain | Passed | [playback] Route "MacBook Air扬声器": `playStarted` → `playFinished`, peak −2.8 / −4.7 dBFS. Synthesized WAVs are in `logs/*.wav`. |
| 15 | Stop playback | Passed | [AX][playback] Pressing stop about 1.6 s into a 6.9 s clip logs `stopped`. See `logs/2428F369…` and `live_shots/16`. |
| 16 | SkillHub accessibility clauses and AX automation | Passed, with gaps | Item-by-item table: `Submission23/SKILLHUB_EVIDENCE_23.md`. Added `.isModal` and an Escape action (2.2.0 lacked these). Change list readable as text. Announcements for "still working / ready". [keys-synth]: see the shortcuts note below. |
| 17 | Official build, signing, version hash, reproduction | Passed | `build.sh` builds into a fresh temporary directory. Ad hoc signature verified (`codesign.txt`). Rebuild is byte-identical (`verify.txt`). `source.sha256`, `installed.sha256`, `environment.txt`. |
| 18 | Known failure cases | Passed | [fixture] The recorded V9 w04 output "请换一双湿的拖鞋。" and [real-model] today's "请换一双湿了的拖鞋。" both pass guard2. The compare screen shows "删除：「拖鞋湿了」"; the user rejects it, the original is kept and nothing is spoken. **The model's error is still there; only the user's review can catch it.** |
| — | Unit tests | Passed | [state] Rule output matches `repair_v8.rule` on 136 inputs. Diff reconstruction. Boundaries at 2999 ms / 3 s / 9999 ms / 10 s. Stale-id rejection. See `unit.txt`. |

### Shortcuts ([keys-synth])
- **Passing run.** On the final build, a complete run passed: ⌘1, ⌘2, Esc, ⇧⌘G, ⌘3, Esc (reject), ⇧⌘↩ and ⇧⌘K. That run's log was **accidentally overwritten** by a later retry, so no file remains.
- **Pre-final build.** The run before the `.isModal` change passed in full: `../pre_final_build_20261214/keys.jsonl`, 8 checks.
- **Failed retries on the final build.** Those retries failed because another app was in front during the test, so agent-desktop refused to send key combinations. The records are `keys_attempt2_failed.*` and `keys_attempt3–5_partial_notfrontmost.jsonl`. I did not force the beta to the front, to avoid taking over the window the user was using.
- **Conclusion.** The pre-final build has a complete saved shortcut run. The final build has a passing run whose log was overwritten, so one clean, saved rerun of the synthetic shortcut sequence remains outstanding.

## Validation scope
- Engineering acceptance on this build uses accessibility-API automation, synthetic key events, local Spark and the app's audio playback.
- Interface evidence covers accessibility element names, identifiers, focus state, traversal order, state transitions and playback callbacks.
- Model-quality results use AI-authored fictional cases and AI judging, as detailed in V8/V9.
- Audio evidence consists of the app-generated WAV files and the system playback callback.
- The model still produces meaning changes in about 1 of every 6 outputs (V8/V9). guard2, the diff and user confirmation reduce this risk but **do not eliminate it**.

## Run log (failures recorded too)
1. Fixture AX first attempt failed: 1 s too short for the "use original while waiting" check. Changed to 2.5 s. Found product issue: arriving results overwrote the status bar in preview. Fixed so the status bar only updates in the compose view.
2. Edit test: AX `type` replaces the whole field. Changed the test to retype the full sentence.
3. Fixture text "我要穿外涛" was a prompt example, not a recorded case. Replaced with V9 w19.
4. Diff summary listed moved words as replacements. Added "位置调整" detection.
5. Earlier full pass on the pre-`.isModal` build: `../pre_final_build_20261214/`, logs in `logs_all`.
6. Final build: fixture 21/21, live 23/23, unit and verify passed. Shortcuts as described above.

## Shortcut gap: status at final wrap-up (2026-12-14)

- **Deferred automation:** a guarded runner, `tests/keys_when_idle.sh`, is available for a future idle-window rerun. It runs only after 300 s with no user input.
  - Each run writes a new timestamped file, `keys_final_<time>.jsonl`, and never overwrites an earlier log.
- **Current state**: the gap is still open. There is no clean log of a synthesized-shortcut pass on the final build.
