# Hugging Face Discussion：2.3.0-beta 候选投稿正文（未发布）

- **发布位置**：https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF → Community → New discussion。
- **标题**：`[HER Hack-Astron #9] [Spark × SkillHub] OneVoice 2.3 beta — Type less, express more: local Spark repairs broken input, the user decides`
- **发布前由用户补充**：`[CODE_URL]`、`[MEDIA_URL]`、`[LICENSE]`、`[CONTRIBUTORS]`。
- **待定事项**：投 2.3.0-beta 还是 2.2.0，由 GPT 验收后决定；**未经用户明确授权，不得发布**。
- **证据标签**：
  - [real-model]：本机真实调用 Spark；
  - [fixture]：回放 V8/V9 记录的真实输出；
  - [state]：单元测试；
  - [AX]：辅助功能接口自动化，不是实体按键；
  - [keys-synth]：合成按键；
  - [playback]：系统播放器回调加音频路由，不是外部声学录音；
  - [AI-label]：AI 编写或评审，不是人工；
  - [post-hoc]：事后分析，不是预注册。

---

## English

### Project and track
**OneVoice 2.3.0-beta** (macOS) · Track: *Small screens and accessible interfaces*. The stable 2.2.0 build stays available as the fallback.

**Type less. Express more. AI assists, you decide.** People who talk by typing (AAC) often type a few keywords, or make typos, to save effort: "孙子 生日 礼物 还没买", "请帮我倒杯开谁".
- A deterministic rule can only add punctuation, and it can even turn "谁" into a question.
- The local Spark-X2.6-4B rebuilds the full sentence: "我还没给孙子买生日礼物。", "请帮我倒杯开水。".
- OneVoice then shows the user's own text next to the suggestion, with every change highlighted and written out in words. **Nothing is spoken until the user confirms.**

**What this entry is not.**
- No AAC user or any other person took part.
- It is an experimental design with controlled experiments and verifiable engineering, not a validated assistive product.
- It makes no medical, rehabilitation or typing-efficiency claims.

### Where Spark clearly helps (the evidence, including the failures)
We explored 5 directions with real local Spark (V7, development set). Spark beat both raw text and a strong rule only for **fragmented keywords** and **typos / word order**. It did not help with style rewriting.

We then ran **two fresh, frozen confirmation sets** (36 AI-written cases each; 30 broken plus 6 complete controls), each blind-judged by two AI judges. The figure is `fig_repair_v8_v9.png`.

| | Strong rule | Spark + guard | Paired test | Meaning changed (of 36) | Pre-registered verdict |
|---|---|---|---|---|---|
| V8 | 2/30 (J1) · 3/30 (J2) | **19/30 · 17/30** | p = 1.5e-5 · 5.2e-4 | 5 | **Not passed** (limit 3) |
| V9 | 1/30 · 0/30 | **18/30 · 18/30** | p = 1.5e-5 · 8e-6 | 5 · 6 | **Not passed** (meaning + p95 3.56 s under load) |

[real-model][AI-label]

**Honest reading.**
- **Large gain.** On this kind of input, Spark turns a near-zero usable rate into about 60%.
- **But it changes the meaning about once in six outputs.** Example: "拖鞋 湿了 换一双" → "请换一双湿的拖鞋。".
- **Not validated.** Both confirmations missed our own pre-registered bars. We stopped there, as pre-registered, and did not run a third round to fish for a pass.
- **Not a safety claim.** The statistics do not show product safety or real-user efficiency.

### What we built around it (OneVoice engineering, not Spark)
1. **Order of choices.** The **original** and a **rule** sentence appear instantly without any model. Either can be spoken at any time.
2. **"AI 帮我整理（实验）"** is optional. Its result lands in a **fixed slot**: nothing is inserted above it and nothing is reordered while the user scans.
3. **Frozen guard2 drops outputs** where:
   - a number changed;
   - a negation was lost;
   - "帮我/陪我" flipped;
   - the partner's words were echoed;
   - "请我" appears.
4. **Comparison view.**
   - The user's text and the suggestion are shown together.
   - Additions are underlined in green, replacements are orange, deletions are struck through in red.
   - A **plain-text change list** (e.g. "替换：「谁」改为「水」") is read out by assistive tech.
   - A warning that AI may change the meaning.
   - The user can confirm, edit and re-confirm, switch to the original, or reject.
5. **Soft wait.**

   | Time since request | Behaviour |
   |---|---|
   | 0–3 s | Normal |
   | 3–10 s | Keep the result, tell the user, offer the original |
   | > 10 s | Stop and fall back |

   Changed input, cancel or a finished turn invalidates old requests, and late results never overwrite anything. 10 s is an engineering parameter, not a user-validated value.

   A **[post-hoc]** replay of the recorded V9 times showed the old 3 s hard stop would have thrown away 5 usable results (J1 18 → 14, J2 18 → 13). It did not affect the meaning-change count.
6. **Fallback.** Busy model, offline, or a bridge exception: the original and rule paths keep working.

### SkillHub skill and the Spark model
**Skill.** `github/ios-accessibility` 0.0.0-git.90c957327253 (versionId 14222), installed with `@astron-team/skillhub` 0.3.1. SKILL.md sha256 `f591e77e…c8fd`.
- **Role.** It guided development and review. It is not called at runtime.
- **What its Review Checklist drove in 2.3:**
  - semantic controls;
  - focus return;
  - **`.isModal` plus Escape on review screens** (a gap in 2.2.0, now closed);
  - no reordering under Switch Control scanning;
  - not colour-only (text change list and strike/underline);
  - announcements;
  - 44 pt rows;
  - stable automation IDs;
  - no unsupported claims.
- **Clause-by-clause mapping:** `SKILLHUB_EVIDENCE_23.md`.

**Model.** `XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c84c2ce40aa97c6b1d4f12cc1390dc1a42`, `Spark-X2.6-4B-Q4_K_M.gguf` (sha256 `91cb2811…`). It runs on llama.cpp b12556 (Metal) on a MacBook Air M3 and is reached only at `127.0.0.1`.
- **Settings:** temperature 0, top_k 1, seed 724, max 100 tokens, thinking off.
- **Prompt:** `prompt_repair_p4.txt`, frozen in V8/V9 and byte-identical in the app.

### Demo (real run on the installed beta)
Media: [MEDIA_URL]. Each step has a screenshot, the app's own event log and the synthesized WAV.

| Step | Fragment case | Typo case |
|---|---|---|
| Typed | 孙子 生日 礼物 还没买 | 请帮我倒杯开谁 |
| Rule (instant) | 孙子，生日，礼物，还没买。 | 请帮我倒杯开谁？ |
| Spark (real) | **我还没给孙子买生日礼物。** (model 0.82 s, in-app 1.04 s) | **请帮我倒杯开水。** (0.53 s / 0.78 s) |
| Change list shown | 删除「还没买」；新增「我还没给」；位置调整… | 替换：「谁」改为「水」 |
| User confirms → speaker | `confirmed` → `playStarted` → `playFinished` on "MacBook Air扬声器" [playback] | same |

A real known failure was also run live: Spark wrote "请换一双湿了的拖鞋。" and it **passes guard2**. The change list shows "删除：「拖鞋湿了」", the user rejects it, and the original is kept with nothing spoken [real-model][AX].

**Curated showcase.** 13 hand-picked everyday cases were regenerated live through the app's bridge (0.50–0.79 s each). They are **curated, not a random sample**, and listed next to the failures in `SHOWCASE_LIVE.md`.

**Human review: not done.** The template asks for it. We only have programmatic and AI checks, which is a stated compliance and scoring risk.

### Who contributed what
| Contribution | Source |
|---|---|
| Sentence repair (+16 to +18 usable out of 30 vs the strong rule) | **Spark** |
| Original kept, guard2, fixed slot, diff, confirm-before-speak, soft wait, invalidation, offline rules, focus and error handling | **OneVoice engineering** |
| The accessibility review gates | **SkillHub skill** |

Earlier contrasts (V1–V6, GPT-A/B, V4/V5 negative results) are kept in `EVIDENCE_TABLE_23.md`.

### Reproduction
Package: [CODE_URL], see `REPRODUCE.md`.
- **Offline checks, no model:**
  - build;
  - unit tests (the rule matches `repair_v8.rule` on 136 inputs; 3 s / 10 s boundaries);
  - frozen-file hashes;
  - V8/V9 analyses and the [post-hoc] sensitivity script on the bundled rows.
- **With the model:**
  1. Download the fixed-revision GGUF and check its sha256.
  2. Start llama.cpp with `-ngl 99 -c 8192 -np 1 --jinja` on `127.0.0.1:8090`.
  3. Run `tests/live.py` (it plays audio) or the showcase batch.

**Manual checks for reviewers.**
1. With Switch Control on, the "AI 建议已就绪" result must never move existing rows.
2. With VoiceOver on, open the comparison and press Esc; focus should return to "AI 帮我整理".
3. Create `~/.local/share/spark-runtime/BUSY`: the original and rule paths must still work.

### Limitations
- **Data and people:**
  - All cases are fictional and AI-written, and all labels are AI.
  - No human, AAC user, physical key, VoiceOver, Switch Control or Full Keyboard Access test.
  - No acoustic recording.
- **Shortcuts:** synthesized shortcuts passed on the pre-final build. On the final build the passing run's log was lost, and later reruns were interrupted by window focus.
- **Accuracy:** about 1 in 6 outputs changed the meaning in V8/V9, and some pass guard2. The diff and confirmation help the user check but **cannot guarantee faithfulness**.
- **Not for** emergencies, medication or other high-risk messages.
- **Signing:** ad hoc only.

### Contributors and disclosure
[CONTRIBUTORS]. All code, tests, cases and documents were produced by AI agents: GPT (lead and audit), Codex (2.0–2.2.0 engineering), and Claude Code (experiments, 2.1.x, 2.3.0-beta, acceptance and materials). The agents are not listed as contributors, and AI labels are not human review. Dependencies: llama.cpp (MIT), the SkillHub skill (PolyForm Perimeter 1.0.0, not redistributed), Apple frameworks and the Python standard library. License: [LICENSE].

---

## 中文

### 作品与方向
**OneVoice 2.3.0-beta**（macOS）· 小屏交互与无障碍设备。稳定版 2.2.0 保留，可随时回退。

**少打字，说完整；AI 辅助，你来决定。** 靠打字“说话”的人为了省力，常常只打几个关键词，或者打错字，例如“孙子 生日 礼物 还没买”“请帮我倒杯开谁”。
- 确定性规则只能加标点，甚至会把“谁”误当成疑问句。
- 本地 Spark-X2.6-4B 能把句子补完整：“我还没给孙子买生日礼物。”“请帮我倒杯开水。”
- OneVoice 把用户原文和 AI 建议放在一起，每处改动都高亮，并用文字写明；**用户确认之前绝不发声**。

**本作品不是什么。**
- 没有 AAC 用户或任何真人参与。
- 这是一个实验性设计，配有对照实验和可核验的工程，不是经过验证的辅助产品。
- 不声称医疗、康复或输入效率方面的效果。

### Spark 真正有用的地方（证据，包括失败）
- **探索（V7，开发集）**：我们在 5 个方向上用本机 Spark 做了探索。只有“碎片关键词”和“错字/语序”这两类，Spark 同时好过原文和强规则；风格改写没有帮助。
- **确认**：随后做了**两批新的冻结确认集**，每批 36 例 AI 编写案例（30 例残缺输入，6 例完整对照），各由两位 AI 盲评，结果见上表和 `fig_repair_v8_v9.png`。
  - V8：强规则 2/3 → Spark + 守卫 **19/17**（共 30），配对检验 p = 1.5e-5 / 5.2e-4，改变原意 5/36。
  - V9：1/0 → **18/18**，改变原意 5/36、6/36。

**如实解读。**
- **提升很大**：在这类输入上，Spark 把接近 0 的可用率提高到约 60%。
- **但大约每 6 句有 1 句改变原意**，例如“拖鞋 湿了 换一双”→“请换一双湿的拖鞋。”
- **两批都未通过**：两批都没达到我们事先设定的门槛，V9 还因为机器负载导致 p95 达到 3.56 s。我们按预注册的停止规则就此打住，没有再做第三次去挑结果。
- **统计显著不等于安全**：显著性不代表产品安全，也不代表真人的输入效率。

### 我们围绕它做的工程（OneVoice 自研，不是 Spark 的能力）
1. **选项顺序**：不用任何模型，**原文**和**规则加标点**立即出现，随时可以说。
2. **“AI 帮我整理（实验）”是可选项**：结果放进**固定槽位**，上方不插入，用户扫描时不重排。
3. **冻结的 guard2 会舍弃以下输出**：
   - 数字变了；
   - 否定词丢了；
   - “帮我/陪我”方向反了；
   - 混入了对方的话；
   - 出现“请我”。
4. **对照界面**：
   - 原文和建议放在一起；
   - 新增用绿色下划线，替换用橙色，删除用红色删除线；
   - 有一段可以被辅助技术朗读的**文字改动说明**；
   - 提示“AI 可能改变你的意思”；
   - 用户可以确认、修改后再确认、改用原文或拒绝。
5. **柔性等待**：
   - 0–3 s：正常等待；
   - 3–10 s：保留结果，并提示用户可以先用原文；
   - 超过 10 s：停止等待并回退。

   改输入、取消或完成表达后，旧请求作废；迟到的结果不会覆盖任何内容。10 s 是工程参数，没有经过用户验证。用 V9 记录的时间做了一次 **[事后]** 重放：原来的 3 秒硬截止会丢掉 5 个可用结果（J1 18 → 14，J2 18 → 13），但不影响不忠实数。
6. **回退**：模型被占用、离线或桥接异常时，原文和规则照常可用。

### SkillHub 技能与 Spark 模型
- **技能**：`github/ios-accessibility` 0.0.0-git.90c957327253（versionId 14222），用 `@astron-team/skillhub` 0.3.1 安装，SKILL.md sha256 `f591e77e…c8fd`。
  - **角色**：只用于开发和审查，运行时不调用。
  - **它的 Review Checklist 在 2.3 中推动了**：
    - 语义控件；
    - 焦点回位；
    - **审查界面的 `.isModal` 加 Esc**（2.2.0 的缺口，已补上）；
    - 扫描时不重排；
    - 不只靠颜色；
    - 播报；
    - 44 点行高；
    - 稳定自动化标识；
    - 不做无依据的声明。
  - **逐条对应**：见 `SKILLHUB_EVIDENCE_23.md`。
- **模型**：`XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c8…`，Q4_K_M（sha256 `91cb2811…`），在 MacBook Air M3 上用 llama.cpp b12556（Metal）运行，只通过 `127.0.0.1` 访问。
  - **参数**：temperature 0，top_k 1，seed 724，最多 100 token，关闭 thinking。
  - **提示词**：`prompt_repair_p4.txt`，即 V8/V9 冻结的版本，App 内逐字节相同。

### Demo（安装版 beta 上的真实运行）
媒体：[MEDIA_URL]。每一步都有截图、App 自己的事件记录和合成的 WAV。

**样例一：碎片关键词。**
- 输入：“孙子 生日 礼物 还没买”。
- 规则结果：“孙子，生日，礼物，还没买。”
- Spark 结果：“**我还没给孙子买生日礼物。**”（模型 0.82 s，App 内 1.04 s）。
- 改动说明：“删除「还没买」；新增「我还没给」；位置调整…”
- 用户确认 → `confirmed` → `playStarted` → `playFinished`，路由为“MacBook Air扬声器”[playback]。

**样例二：错别字。**
- 输入：“请帮我倒杯开谁”。
- 规则结果：“请帮我倒杯开谁？”
- Spark 结果：“**请帮我倒杯开水。**”
- 改动说明：“替换：「谁」改为「水」”。
- 确认后同样播放。

**已知失败例（真实运行）。** Spark 输出“请换一双湿了的拖鞋。”，**可以通过 guard2**。改动说明显示“删除：「拖鞋湿了」”，用户拒绝后原文保留，没有发声 [real-model][AX]。

**精选展示。** 另外 13 个精选的日常案例通过 App 的桥接实时重新生成，每例 0.50–0.79 s。**它们是精选，不是随机样本**，与失败例一起列在 `SHOWCASE_LIVE.md` 中。

**人工核对：未完成。** 这是一项已说明的合规和评分风险。

### 贡献归属
| 贡献 | 来自 |
|---|---|
| 句子修复（比强规则多 16–18 句可用，共 30） | **Spark** |
| 原文保留、guard2、固定槽位、差异显示、确认后才发声、柔性等待、作废机制、离线规则、焦点与异常处理 | **OneVoice 自研工程** |
| 无障碍审查门槛 | **SkillHub 技能** |

更早的对照（V1–V6、GPT-A/B、V4 和 V5 的负结果）完整保留在 `EVIDENCE_TABLE_23.md`。

### 复现
公开包：[CODE_URL]，按 `REPRODUCE.md` 操作。
- **离线检查**：构建、单元测试、冻结文件哈希、V8/V9 分析和 [事后] 敏感性脚本。
- **在线运行**：
  1. 下载固定 revision 的 GGUF 并核对 sha256；
  2. 用 llama.cpp 在 `127.0.0.1:8090` 启动服务；
  3. 运行 `tests/live.py`（会播放声音）或精选批处理。

**评审可以亲手做的检查。**
1. 打开切换控制，AI 建议就绪时，已有的行不能移动。
2. 打开 VoiceOver，进入对照界面后按 Esc，焦点应回到“AI 帮我整理”。
3. 创建 `~/.local/share/spark-runtime/BUSY`，原文和规则路径必须仍然可用。

### 局限
- **数据与人员**：
  - 案例全部虚构，由 AI 编写，标注全部由 AI 完成；
  - 没有真人、AAC 用户、实体按键、VoiceOver、切换控制或全键盘控制的测试；
  - 没有声学录音。
- **快捷键**：合成快捷键在最终构建前一版完整通过；在最终构建上，通过那次的记录被意外覆盖，后续复跑又被前台切换打断。
- **准确性**：约 1/6 的输出改变原意，其中有的能通过 guard2。差异显示和确认只能帮助核对，**不能保证忠实**。
- **不可用于**紧急求助、用药等高风险表达。
- **签名**：只有 ad hoc 签名。

### 贡献者与披露
[CONTRIBUTORS]。全部代码、测试、案例和文档都由 AI Agent 完成：GPT 负责总体和审计，Codex 负责 2.0–2.2.0 工程，Claude Code 负责实验、2.1.x、2.3.0-beta、验收和材料。这些 Agent 不列为贡献者，AI 评审也不等于人工评审。依赖：llama.cpp（MIT）、SkillHub 技能（PolyForm Perimeter 1.0.0，不转载）、Apple 系统框架和 Python 标准库。许可证：[LICENSE]。
