# SkillHub skill invocation: attempts in the original Claude Code session (2026-12-15, Claude)

| Time (CST) | What | Result |
|---|---|---|
| Dec 12 21:00 | Original install: `@astron-team/skillhub` 0.3.1 `install github/ios-accessibility --dir OneVoice/skills --json` (recorded in `OneVoice/docs/skill_install_ios-accessibility.json`) | Installed with agent profile **custom**, in a folder Claude Code does not scan, so the Skill tool could never offer it. Earlier "use" of the skill was the agent reading its checklist, which is **not** a Skill tool invocation. |
| Dec 15 19:02 | Official reinstall for Claude Code: `npx @astron-team/skillhub@0.3.1 install github/ios-accessibility --scope project --agent claude-code --json` (`install_claude-code_*.json` in this folder) | Installed at `.claude/skills/ios-accessibility`. Same version `0.0.0-git.90c957327253`, versionId 14222, fingerprint `6c7b9891…`, and identical file hashes (SKILL.md `f591e77e…c8fd`). |
| Dec 15 19:02:55 | Skill tool, `ios-accessibility`, in the running session | `Unknown skill: ios-accessibility`. The session's skill list was built before the install. |
| Dec 15 19:03:13 | A fresh subagent asked to call the Skill tool first (`ios-accessibility`, then `github/ios-accessibility`) | `Unknown skill` for both. The subagent inherits the parent session's skill list. It did no review and wrote no file. |

| Dec 15 19:04:39 | Skill tool, `ios-accessibility`, in the same running session, after the harness added the newly installed project skill to the session's skill list | **Success:** `Launching skill: ios-accessibility`. The skill's instructions were loaded and used for the review in `SKILL_REVIEW_2.3.0-beta.md`. |

**Status:** the formal invocation is **done** (19:04:39 CST). The session that had been proposed as a fallback at 19:04:18 was withdrawn at 19:04:44 and never ran. Raw tool calls from the transcript are in `SKILL_TOOL_CALLS_from_session_transcript.json`, with the home path redacted.

**Licence handling:** `.claude/skills/` is not copied into any public package or repo. Release scans check that no SKILL.md is present.
