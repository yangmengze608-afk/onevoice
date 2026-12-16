# SkillHub `ios-accessibility` review of OneVoice 2.3.0-beta (read-only)

## How the skill was invoked
| Item | Value |
|---|---|
| When | 2026-12-15 19:04:39 CST (11:04:39Z), from the session transcript; see `SKILL_TOOL_CALLS_from_session_transcript.json` |
| Who | The main Claude Code session for the OneVoice project, working directory `…/Her Hackathon/#9` |
| How | Claude Code **Skill tool**, skill name `ios-accessibility`, after the skill appeared in the session's skill list. Earlier attempts failed; see `SKILL_INVOCATION_ATTEMPTS_20261215.md`. |
| Tool result, first line | `Launching skill: ios-accessibility` (base directory `…/#9/.claude/skills/ios-accessibility`) |
| Skill | `github/ios-accessibility` 0.0.0-git.90c957327253 (versionId 14222), installed with `@astron-team/skillhub` 0.3.1 `--scope project --agent claude-code`; SKILL.md sha256 `f591e77e…c8fd` |
| Arguments passed | Read-only audit of `OneVoiceMac/Beta23` against the Review Checklist; file:line evidence; separate what AX automation verified from what needs a human assistive-technology test; do not change source |

**Scope.**
- **Source reviewed:** frozen source in `OneVoiceMac/Beta23` (`OneVoice.swift`, `Core.swift`, `Audio.swift`, `SharedSpark.swift`). Line numbers refer to that source.
- **Nothing was changed.** The product is frozen, so gaps are reported here, not fixed.
- **Quotes:** only short fragments of the skill's wording appear (the skill is PolyForm Perimeter 1.0.0 and is not redistributed).

**Existing evidence.** Accessibility-API automation through agent-desktop (`OneVoiceMac/Beta23/evidence/final_20261214/ACCEPTANCE.md`). This automation reads the macOS accessibility tree (names, identifiers, focus state, order) and presses controls. **It is not a person using VoiceOver, Switch Control, Voice Control or Full Keyboard Access, and none of those were tested by a person.**

## Review Checklist (the skill's seven gates) applied to the main task
Main task: type → (optional) AI suggestion → compare → confirm → speak / stop.

| # | Gate (short quote) | Verdict | Evidence (`OneVoice.swift` unless noted) | AX-verified | Needs a human AT test |
|---|---|---|---|---|---|
| 1a | Semantics: "concise names, correct roles/states/values" | Partly met | Native `Button`/`TextField` throughout. Rows carry source-prefixed labels (226). The compare texts carry spoken labels "你写的：…" / "AI 建议：…" (368, 376). Section titles use `.isHeader` (136, 170, 178, 202, 314, 354). The decorative header icon is hidden (133–134). | Names, identifiers and enabled/disabled state read back in `ax_fixture.jsonl` / `live.jsonl` | VoiceOver reading order and verbosity. **Row labels contain the full sentence (226)**, which is long when read aloud. |
| 1b | "alternatives for … color-only" content | Met | The diff is not colour-only: deletions are struck through, additions underlined, spaces shown as ␣ (412–431), and a text change list is provided (381; `Core.swift` `TextDiff.summary`). The colour legend is hidden from AX as decorative (386). | `diff-summary` read back in fixture/live runs | Whether the change list reads well in VoiceOver; colour-blind and Increase Contrast check |
| 2a | Navigation: "modals expose modal and escape behavior" | Met in code | `.isModal` plus `.accessibilityAction(.escape)` on the preview (333–334) and compare (400–401) views, and `onExitCommand` (112, 472). | Esc paths in fixture tests; synthetic Esc in the shortcut test on the pre-final build | Whether VoiceOver focus actually stays inside the modal view, and the two-finger scrub escape gesture |
| 2b | "focus returns to the initiating control" | Met in code | Central `focus()` helper (720) used after every transition: preview → `reviewCancel` (663, 677, 700); back → the original or rule row (680–686); reject → the AI button (688–693); confirm → input (703–710). | `focus` field of `ax_fixture.jsonl` (keyboard/AX focus) | **The AX-reported focus is not the VoiceOver cursor**; needs VoiceOver |
| 2c | Grouping and traversal "intentional" | Met | Fixed order original → rule → AI slot. The AI result changes in place and never inserts or reorders (233–285). The slot is a contained group "AI 整理区" (284). | `order` field identical in every fixture/live step | Switch Control scan order with a real switch |
| 3a | Input: Voice Control "names are speakable and unique" | **Not met (gap)** | No `accessibilityInputLabels` anywhere. Long row labels (226) and "停止朗读  ⌘." (106, includes a symbol) are hard to say. "修改" appears once per screen (327 / 393), so it is unique per screen. | — | Voice Control "Show Names / Show Numbers" not tested |
| 3b | Switch Control "gesture alternatives" | Met (no gestures) | Every action is a button; no swipe, long-press or hover-only actions. | All actions pressed through AX | Real Switch Control scanning |
| 3c | Full Keyboard Access: "no unreachable controls, traps, or overridden system shortcuts" | Partly met | Every action has ⌘ or ⇧⌘ shortcuts (106, 161, 225, 243, 258, 267, 326–327, 343, 391–395). They do not use ⌘C, ⌘V or ⌘Tab. Rows and buttons are `.focusable` (228, 318, 364). | Synthetic shortcuts passed on the pre-final build. On the final build the clean rerun is missing (see `ACCEPTANCE.md`). | Tab traversal with Full Keyboard Access and physical keys, not tested |
| 4a | Adaptation: text styles / "Dynamic Type" | Partly met | System text styles throughout (`.title`, `.title3`, `.headline`, `.callout`). A fixed 52 pt label column (219) may truncate under larger text. macOS has no iOS-style Dynamic Type; macOS text-size settings are not tested. | Screenshots at default size only | Larger text, Bold Text |
| 4b | Reduce Motion / Reduce Transparency / Increase Contrast | Partly met | No custom animations or transitions are used (screens swap without `withAnimation`). Highlight colours use 0.35 opacity (406, 412–431) and are not strengthened under Increase Contrast; captions use `.secondary`. | — | Increase Contrast and Reduce Transparency visual check |
| 4c | "44x44-point targets" | Partly met | Choice rows are at least 44 pt tall (222). The AI buttons are at least 32 pt (240, 264) inside `.large` control size. Header and secondary buttons use the default size. | — | Target-size measurement |
| 5 | Automation: "stable identifiers, state, focus … every modal exit path" | Partly met | Stable `accessibilityIdentifier`s on every control. External AX tests cover every modal exit (cancel, reject, use original, edit, Esc). **Not XCTest.** | `tests/ax_fixture.py`, `tests/live.py`, `tests/keys.py` | The skill states automation does not substitute for manual AT testing |
| 6 | Concurrency: values crossing isolation are `Sendable` | Partly met | `SharedSpark.Reply` is `Sendable` (`SharedSpark.swift` 7). Announcements are posted from `@MainActor` tasks (560, 627). Two `@unchecked Sendable` boxes (`SharedSpark.swift` 27, `Audio.swift` 5) rely on manual reasoning. No full Swift 6 strict-concurrency audit. | Unit tests for stale-request rejection | — |
| 7 | Claims: "evidence matrix" for accessibility declarations | Met | No App Store accessibility declarations, and no medical or rehabilitation claims. The UI says "实验功能，可能改变你的意思" (192, 358). | — | — |

**Announcements.** "AI 仍在整理" and "AI 建议已就绪" are announced (560, 627), and not while a preview is open. The announcements are not AX-verified because the AX tree does not expose them. VoiceOver listening is needed.

## Real gaps (honest list; nothing here was tested by a person)
1. **Voice Control.** There are no `accessibilityInputLabels`. Row labels are whole sentences, and the stop button's name contains "⌘.". The fix would be short input labels such as "原文", "加标点" and "停止". Not changed, because the product is frozen.
2. **Human assistive-technology testing is entirely missing:** VoiceOver (focus return, modal trap, announcements), Switch Control scanning, Voice Control Show Names/Numbers, Full Keyboard Access Tab traversal, physical keys.
3. **Adaptation is not verified:** larger text and the fixed 52 pt column, Increase Contrast for the diff highlights, and target size below 44 pt for the secondary buttons.
4. **Automation is not XCTest.** The final-build synthetic shortcut log is missing (a gap already recorded).
5. **Concurrency** relies on two `@unchecked Sendable` wrappers. No strict-concurrency audit was done.

## How this maps to the submission
- **Where it's referenced:** `Submission23/SKILLHUB_EVIDENCE_23.md` (clause → source → evidence).
- **What it adds:** this review comes from an actual Skill-tool invocation, and it adds the Voice Control gap (3a) that the earlier mapping did not list.
- **How the HF post describes verification:** checked by automated accessibility-tree tests only; no person has tested with VoiceOver, Switch Control, Voice Control or Full Keyboard Access.
