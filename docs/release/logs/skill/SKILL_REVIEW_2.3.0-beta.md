# SkillHub `ios-accessibility` review of OneVoice 2.3.0-beta (public engineering summary)

## Invocation evidence
| Item | Value |
|---|---|
| When | 2026-12-15 19:04:39 CST (11:04:39Z), from the session transcript |
| Who | Main Claude Code session for the OneVoice project |
| How | Claude Code Skill tool, skill name `ios-accessibility` |
| Tool result | `Launching skill: ios-accessibility` |
| Skill version | `github/ios-accessibility` 0.0.0-git.90c957327253 (versionId 14222) |

## Review scope
- Source reviewed: frozen `OneVoiceMac/Beta23` implementation.
- Review method: read-only source review against the SkillHub Review Checklist.
- Existing engineering evidence includes macOS accessibility-API automation through agent-desktop. The automation reads the accessibility tree (names, identifiers, focus state and traversal order) and drives interface controls.
- This report describes implementation and engineering evidence. It does not make clinical, rehabilitation or user-efficiency claims.

## Findings

| Area | Finding | Evidence / implementation note |
|---|---|---|
| Semantics | Native controls with source-labelled names | Rows carry source-prefixed labels; the comparison view labels the user's text and AI suggestion. Full-sentence row labels can be long when spoken. |
| Change communication | Changes are not conveyed by colour alone | Deletions are struck through, additions are underlined, spaces are visible, and a text change list is provided. |
| Modal navigation | Modal and Escape semantics are present | Preview and comparison views expose `.isModal`, Escape actions and `onExitCommand`. |
| Focus | Return-to-trigger behavior is implemented | A central `focus()` helper is used after preview, back, reject and confirm transitions. |
| Traversal | Candidate order is stable | Original → rule → AI slot; the AI result changes in place rather than inserting or reordering rows. |
| Voice Control labels | A design improvement remains available | No `accessibilityInputLabels` are defined. Full-sentence row labels may be lengthy; short labels such as “原文”, “加标点” and “停止” would be easier to address. The frozen beta was not changed. |
| Switch interaction | Actions use buttons | The primary actions are buttons rather than gesture-only controls. |
| Keyboard interaction | Keyboard shortcuts and focusability are implemented | Controls have documented shortcuts and focusability; the available shortcut evidence is recorded in the acceptance report. |
| Text adaptation | System text styles are used | A fixed 52 pt label column may truncate under larger text settings. |
| Contrast and motion | No custom motion transitions are used | Highlight colours use partial opacity; stronger adaptation to Increase Contrast could be considered in a future version. |
| Target size | Main choice rows meet the intended row height | Choice rows are at least 44 pt; some secondary AI controls are smaller. |
| Automation | Stable accessibility identifiers are present | Automated checks cover modal exit paths and the recorded interface state. |
| Concurrency | Cross-isolation values are mostly explicit | `SharedSpark.Reply` is `Sendable`; two `@unchecked Sendable` wrappers rely on manual reasoning. |
| Claims | Public claims are bounded | The app makes no medical or rehabilitation claims and does not claim validated user-efficiency benefits. |

## Result
The review identified a Voice Control labelling improvement and several adaptation considerations. The product was frozen for this submission, so the review records these as future design considerations rather than changing the submitted build.

## Evidence references
- Engineering acceptance: `OneVoiceMac/Beta23/evidence/final_20261214/ACCEPTANCE.md`.
- Clause-to-source mapping: `docs/SKILLHUB_EVIDENCE_23.md`.
