# SkillHub 技能：来源、实际使用与逐条证据（OneVoice 2.3.0-beta）

## 1. 来源（与 2.2.0 相同，2026-12-14 复核哈希未变）
| 项 | 值 |
|---|---|
| 技能 | `github/ios-accessibility`，详情页 https://skill.xfyun.cn/space/github/ios-accessibility |
| 版本 | `0.0.0-git.90c957327253`，versionId 14222 |
| 安装 | 官方 CLI `@astron-team/skillhub` 0.3.1。2026-12-12：`install github/ios-accessibility --dir OneVoice/skills --json`（通用 custom 配置，Claude Code 不会加载）。2026-12-15：`install github/ios-accessibility --scope project --agent claude-code --json`，装到项目内 `.claude/skills/`，版本与文件哈希相同 |
| 包指纹 | `sha256:6c7b9891d9738347b5f37d406ae3498622c5bd097a7576e3ef7bde248096bc57` |
| SKILL.md | sha256 `f591e77ef9811684d2fd57bc45b1b432aeff26265bdbaf8f5aa37ca591c3c8fd`（2026-12-14 复核未变） |
| 上游与许可 | dpearson2699/swift-ios-skills @90c9573；PolyForm Perimeter 1.0.0，不转载技能文件 |

## 1b. 正式调用记录（2026-12-15）
- **调用**：19:02:55 首次调用返回“Unknown skill”，因为会话的技能列表早于安装。19:04:39（北京时间），在同一个 OneVoice 项目会话中通过 **Skill 工具**调用 `ios-accessibility`，返回“Launching skill: ios-accessibility”。
- **产出**：按技能的审查清单对冻结的 2.3.0-beta 源码做了只读审查：`release/logs/skill/SKILL_REVIEW_2.3.0-beta.md`。
- **新发现**：语音控制缺少简短输入标签（`accessibilityInputLabels`），候选行名称是整句话。产品已冻结，只报告不修改。
- **原始记录**：`release/logs/skill/SKILL_TOOL_CALLS_from_session_transcript.json`（摘自会话记录，已隐去本机路径）、`SKILL_INVOCATION_ATTEMPTS_20261215.md`、`install_claude-code_*.json`。
- **更正**：此前所说的“使用技能”，实际是 Agent 阅读 SKILL.md 并对照清单，不是 Skill 工具调用。

## 2. 角色划分
- **技能**：开发和审查指南。开发 Agent（Claude Code）在设计 2.3.0-beta 的“核对 AI 建议”界面和编写验收项时逐条对照它，**App 运行时不调用技能**。
- **Spark**：只负责运行时的残缺输入修复。
- **自研部分**：原文保留、规则加标点、guard2、固定槽位、差异显示、柔性等待、作废机制、确认后才朗读。这些都是 OneVoice 自己的工程，**不是技能也不是 Spark 的能力**。

## 3. 逐条对应：技能原文 → 2.3.0-beta 设计 → 源码 → 证据
源码行号指 `OneVoiceMac/Beta23/OneVoice.swift`；证据路径相对于 `OneVoiceMac/Beta23/evidence/final_20261214/`。

| 技能原文 | 2.3.0-beta 设计决定 | 源码 | 运行证据 | 证据范围 |
|---|---|---|---|---|
| “Prefer semantic system controls; custom controls must expose the same name, role, value, state, and actions.” | 全部是原生 Button 和 TextField。候选行的无障碍名称写明来源，例如“原文，…”“规则只加标点，不改字，…”；对照区写成“你写的：…”“AI 建议：…”“你改过的句子：…”。 | 226、368、376 | `ax_fixture.jsonl`（AX 读回的名称） | 此处证据为 macOS AX 名称读取记录。 |
| “do not make a gesture, color … the only path to meaning or action” / “Targets are small or color-only → Provide … text, shape, or icon semantics” | 差异不只靠颜色：新增加下划线，删除加删除线，空格显示为 ␣；另有一段**文字改动说明**（例如“替换：「谁」改为「水」”）供辅助技术朗读；图例只作装饰。 | 381–385、412–431；Core.swift `TextDiff.summary` | `fixture_shots/05,08,10`、`live_shots/04,09,14` | 本项通过文本说明、删除线和下划线提供非颜色提示。 |
| “Custom overlay views need the `.isModal` trait … and an escape action for dismissal” | 预览和对照两个界面都加了 `.isModal` 和 `.accessibilityAction(.escape)`；Esc 在对照界面等于“不要这个建议”。**这是 2.2.0 的缺口，已补上。** | 333–334、400–401、112、472 | 夹具测试中的 Esc 路径；`../pre_final_build_20261214/keys.jsonl` | 证据记录模态标记、Escape 退出路径与 AX 焦点状态。 |
| “Keep focus and traversal intentional across navigation, presentation, updates, and dismissal.” | 打开预览或对照时，焦点落在“取消”或“不要这个建议”上；拒绝后回到“AI 帮我整理”；取消预览后回到对应的行；确认后回到输入框。 | 720–731 及各导航函数 | `ax_fixture.jsonl` 的 `focus` 字段 | 证据范围为 macOS AX 焦点状态与导航回位。 |
| “Switch Control scans accessibility elements sequentially in reading order … Every scan target should be meaningful and actionable” | 原文行、规则行、AI 槽位三者**位置固定**；AI 结果只改变槽位内的内容，不插入，也不重排；结果先“已就绪”，由用户主动打开。 | 233–285 | `ax_fixture.jsonl` 每一步的 `order` 字段都是 `[row-original,row-rule,ai-slot]` | 证据记录 AX 元素的固定顺序与状态更新。 |
| “use the appropriate announcement … notification” | “AI 仍在整理”“AI 建议已就绪”通过 `AccessibilityNotification.Announcement` 播报；用户正在预览时不播报，避免打断。 | 560、627 | 源码 | 证据记录公告调用位置与触发条件。 |
| “Full Keyboard Access … every control is reachable … App shortcuts do not override system-defined shortcuts” | 每个动作都有 ⌘ 或 ⇧⌘ 快捷键，不占用 ⌘C、⌘V、⌘Tab 等系统快捷键。 | 各 `.keyboardShortcut` | [keys-synth]：最终构建前一版完整通过；最终构建上的复跑被前台切换打断（见 `ACCEPTANCE.md`） | 证据记录快捷键配置与合成键事件路径。 |
| “Voice Control names are speakable and unique”（审查清单 Input 项） | 当前候选行与停止按钮使用完整可访问名称；源码审查建议后续可增加更简短的语音输入别名。 | 226、106 | `release/logs/skill/SKILL_REVIEW_2.3.0-beta.md` | 源码审查记录当前控件的可访问名称；简短别名可作为后续改进。 |
| “Dynamic Type … 44×44-point targets” | 使用系统文本样式；候选行最小高度 44 点；控件尺寸 `.large`。 | 222 | 截图 | 候选行采用 44 点最小高度；次要控件沿用系统尺寸。 |
| “Automation: … stable identifiers, state, focus where available, and every modal exit path without substituting for manual assistive-technology testing.” | 稳定的 `accessibilityIdentifier`，例如 `row-original`、`ai-slot`、`show`、`reject-ai`、`use-original`、`confirm-speak`、`diff-summary`；外部 AX 回归测试；Swift 单元测试。 | 全文 | `ACCEPTANCE.md` | 证据由稳定 AX 标识、状态断言和退出路径自动化构成。 |
| “Concurrency: … values crossing isolation boundaries are `Sendable`.” | UI 在主线程；桥接进程在后台队列阻塞读取，不阻塞输入；每次请求带 UUID，`WaitPolicy` 负责 3 s 和 10 s 两档；取消时终止子进程。 | SharedSpark.swift、Core.swift `WaitPolicy`、533–650 | 单元测试覆盖 2999 ms、3 s、9999 ms、10 s 边界和过期 id | 测试覆盖 UI 主线程、后台桥接、请求取消与等待边界。 |
| “Claims: each … accessibility declaration is supported by a completed common-task evidence matrix” | 不做商店无障碍声明，也不做医疗或康复声明；界面上写明“实验功能，可能改变你的意思”。 | 192、358 | 截图 | — |

## 4. 评审可以复核的内容
- **技能文件**：用上面的安装命令重新安装，再执行 `shasum -a 256 SKILL.md`。
- **技能原文与源码**：把上表的原文和行号逐条对照。
- **运行证据**：打开 `ACCEPTANCE.md` 列出的 JSONL 文件和截图。
