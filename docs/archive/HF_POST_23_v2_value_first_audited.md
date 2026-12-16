# Hugging Face Discussion：OneVoice 2.3.0-beta 正式参赛正文（待 GPT 审查，未发布）

- **发布位置**：https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF → Community → New discussion
- **标题**：`[HER Hack-Astron #9] [Spark × SkillHub] OneVoice 2.3 beta — Type less, express more: on-device Spark turns fragments and typos into full sentences, and the user decides`
- **发布前需用户填写**：`[CODE_URL]`、`[MEDIA_URL]`、`[LICENSE]`、`[CONTRIBUTORS]`
- **发布条件**：未经用户明确授权，不得发布。
- **媒体清单**：见 `FINAL_SUBMISSION_CHECKLIST.md` 第 2 节。
- **证据标签**：

  | 标签 | 含义 |
  |---|---|
  | [real-model] | 在本机真实调用 Spark |
  | [AX] | 辅助功能接口自动化，不是真人使用辅助技术 |
  | [playback] | 系统播放器回调加音频路由，不是外部声学录音 |
  | [AI-label] | 由 AI 编写或评审 |
  | [post-hoc] | 事后分析 |
  | [curated] | 精选案例 |

---

## English

### Type less. Express more. AI assists, you decide.
People who talk by typing (AAC) often save effort by typing a few keywords, or make typos on the way. OneVoice 2.3 beta turns that input into a complete sentence with **Spark-X2.6-4B running on the laptop itself**. The user checks every change before the Mac speaks.

![Curated before/after](showcase_board.png) — *13 curated cases, regenerated live on-device on 2026-12-14 (not a random sample; overall results and failures below).*

| You type | Rule baseline (adds punctuation only) | Spark suggestion (you confirm) |
|---|---|---|
| 超市 去 想 我 明天 | 超市，去，想，我，明天。 | **我想明天去超市。** |
| 遥控器 沙发 缝里 (partner: 你在找什么？) | 遥控器，沙发，缝里。 | **我在沙发缝里找遥控器。** |
| 孙子 生日 礼物 还没买 | 孙子，生日，礼物，还没买。 | **我还没给孙子买生日礼物。** |
| 请帮我倒杯开谁 | 请帮我倒杯开谁？ | **请帮我倒杯开水。** |
| 我想给女儿打电化 | 我想给女儿打电化。 | **我想给女儿打电话。** |

[real-model][curated], 0.50–0.79 s per case.

### What the user gets
- **Fragments become sentences**, and **typos and homophones get fixed**.
- **Before/after in one view.** The user sees their own text, a rule-only version and the Spark suggestion. Every change is highlighted and also spelled out in words, for example 替换：「谁」改为「水」. A screen reader can read that list.
- **The user decides.** The user can:
  - confirm the suggestion;
  - edit it and confirm again;
  - switch to their own text;
  - reject it.

  Nothing is spoken until the user confirms, and the AI never overwrites what the user typed or reorders the choices.
- **Runs on the device.** Spark runs on the device through llama.cpp at `127.0.0.1`, and no text is sent to a cloud model.
- **Works without the model.** The user's own text and the rule version are always available, even when the model is offline, busy or failing.
- **The app never waits long.**

  | Time since request | What the app does |
  |---|---|
  | 0–3 s | Normal wait |
  | 3–10 s | Keeps waiting and offers the original |
  | Over 10 s | Stops waiting |

  The 10 s limit is an engineering choice, not a user-validated value.

### Live demo on the installed app
Media: [MEDIA_URL]. Screenshots, the app's event logs and the synthesized WAVs from the same run.
1. **Type.** "孙子 生日 礼物 还没买". The original and rule rows appear instantly without a model.
2. **Ask.** Tap "AI 帮我整理（实验）". Spark (real, on-device) returns "我还没给孙子买生日礼物。" in 0.82 s, or 1.04 s measured inside the app. The result waits in a fixed slot.
3. **Compare.** Open the comparison: the user's text and the suggestion side by side, with a change list and a warning that AI may change the meaning.
4. **Confirm.** The log records `confirmed` → `playStarted` → `playFinished` on "MacBook Air扬声器" [real-model][AX][playback].
5. **Typo case.** "请帮我倒杯开谁" → "请帮我倒杯开水。" goes through the same flow.
6. **Known failure.** "拖鞋 湿了 换一双" → Spark wrote "请换一双湿了的拖鞋。" (a meaning change that our guard does not catch).
   - The change list shows 删除：「拖鞋湿了」.
   - The user rejects it, the original stays, and nothing is spoken.
   - Here the review step is what catches the error; the model did not get it right.
7. **Fallbacks.** Busy model, unreachable port and a crashing bridge were each run: the original and rule rows kept working.

### Evidence behind the claim
**The rule baseline**, stated exactly:
- It splits on spaces and joins with "，".
- It ends with "？" if a question word such as 吗/呢/什么 appears, and "。" otherwise.
- It **never changes or adds characters**, so it cannot fix a typo by construction.

**What we compared and what we did not.** We compared Spark against this rule and against the raw text. **We did not compare against spell-checkers, IME correction or other non-AI language tools.** We therefore claim nothing beyond this baseline.

**Exploration (V7, development set).** We tried 5 directions with real Spark. Spark beat both the raw text and the rule only on fragmented keywords and on typos or word order.

**Confirmation (V8, V9).** Two fresh frozen sets of 36 AI-written cases each (30 broken inputs plus 6 complete controls). Each set was judged blind by two AI judges. Figure: `fig_repair_v8_v9.png`.

| | Rule | Spark + guard | Net gain (cases) | Paired test | Meaning changed (of 36) | Pre-registered verdict |
|---|---|---|---|---|---|---|
| V8, judge 1 / judge 2 | 2/30 · 3/30 | **19/30 · 17/30** | +17 · +14 | p = 1.5e-5 · 5.2e-4 | 5 | **Not passed** (limit 3) |
| V9, judge 1 / judge 2 | 1/30 · 0/30 | **18/30 · 18/30** | +17 · +18 | p = 1.5e-5 · 8e-6 | 5 · 6 | **Not passed** (meaning; p95 3.56 s under load) |

[real-model][AI-label]

**Reading this honestly.**
- **Large gain.** Against this rule baseline, Spark adds **14–18 usable sentences out of 30**.
- **Meaning changes.** About **1 output in 6 changed the meaning**.
- **Both sets failed.** Neither set met our own pre-registered bar. We stopped as planned and did not run a third round.
- **Not a safety claim.** Statistical significance here is not evidence of safety or of real-user efficiency.

**Timeouts [post-hoc].** Replaying the recorded V9 times shows that a 3 s hard stop would have dropped 5 usable results, which is why the beta waits up to 10 s. Timeout length does not change the meaning-change count.

**Earlier work.** Earlier experiments, including negative ones, are kept in `EVIDENCE_TABLE_23.md`:
- V1–V2: guessing the user's stance did not help.
- V3: free rewriting changed the meaning.
- V4/GPT-A: constrained choice was no better than a fixed sentence.
- V5: conflict detection did not pass.

### Who contributed what
| Part | Contribution |
|---|---|
| **Spark-X2.6-4B** (frozen prompt) | Sentence repair: the net gain above |
| **OneVoice engineering** | Keeping the original; guard2 (drops changed numbers and negations, flipped "帮我/陪我", echoed partner words); a fixed result slot; the diff and change list; confirm-before-speak; soft wait and cancelling stale requests; offline rule fallback; focus and error handling. **The diff helps the user check; it does not guarantee the meaning is preserved.** |
| **SkillHub `github/ios-accessibility`** 0.0.0-git.90c957327253 (versionId 14222, SKILL.md sha256 `f591e77e…c8fd`) | Used during development only. Its review checklist set our gates: semantic controls, focus return, `.isModal` and Escape on the review screens, no reordering while a switch user scans, not relying on colour alone (text change list, strike and underline), announcements, 44 pt rows, stable automation IDs, no unsupported claims. Mapping: `SKILLHUB_EVIDENCE_23.md`. |

### Technical details
- **Model.** `XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c84c2ce40aa97c6b1d4f12cc1390dc1a42`, file `Spark-X2.6-4B-Q4_K_M.gguf`, sha256 `91cb2811…`.
- **Runtime.** llama.cpp b12556 with Metal on a MacBook Air M3 with 16 GB.
- **Sampling.** Temperature 0, top_k 1, seed 724, at most 100 tokens, thinking off.
- **Prompt.** `prompt_repair_p4.txt`, frozen in V8/V9 and byte-identical in the app.
- **Data path.** App → Python standard-library bridge → `127.0.0.1:8090` → app → AVAudioPlayer → built-in speaker. Cloud coding agents were used during development only, not at runtime.
- **App.** OneVoice Beta.app, bundle `local.onevoice.beta`, ad hoc signed.
- **Fallback.** The stable 2.2.0 app is kept as a separate fallback.
- **Reproduction.** Package [CODE_URL]:
  - Offline: `PY=<python ≥ 3.10> ./repro/run_offline_checks_23.sh` builds the app, checks it is byte-identical to the shipped binary, runs the unit tests and frozen-file hashes, and reruns the V8/V9 analyses and the sensitivity analysis.
  - With the model: `repro/start_spark.sh`, then `tests/live.py` (plays audio).
- **Manual checks for reviewers.**
  - **Switch Control:** a ready suggestion must never move existing rows.
  - **VoiceOver:** Esc on the comparison returns focus, and the change list is read.
  - **`BUSY` file:** creating it must leave typing and the rule row working.

### Limitations
- **Who wrote and judged the data.** All cases are fictional and AI-written, and all labels are AI judgements. No AAC user or other person took part, and there was **no human review**. The template asks for human review, so this is a stated compliance and scoring risk.
- **What the automated tests do not cover.** The interface tests are **accessibility-API automation, not people using assistive technology**. We did not test physical keys, VoiceOver, Switch Control or Full Keyboard Access by hand, and made no acoustic recording.
- **Synthesized shortcuts.**
  - They passed on the build just before the final one.
  - On the final build, the passing log was overwritten by mistake.
  - Reruns were deferred so as not to take over the user's foreground window.
- **Meaning changes.** About 1 in 6 outputs changed the meaning, and some pass guard2. The diff and confirmation help but **cannot guarantee faithfulness**.
- **Not for high-risk use.** Do not use it for emergencies, medication or other high-risk messages.

### Contributors and disclosure
**Contributors:** [CONTRIBUTORS].

**AI agents.** All code, tests, cases and documents were produced by AI agents:
- GPT: lead and audit;
- Codex: 2.0–2.2.0 engineering;
- Claude Code: experiments, 2.1.x, 2.3.0-beta, acceptance and materials.

The agents are not listed as contributors.

**Dependencies.** llama.cpp (MIT), the SkillHub skill (PolyForm Perimeter 1.0.0, not redistributed), Apple frameworks and the Python standard library.

**License:** [LICENSE].

---

## 中文

### 少打字，说完整；AI 辅助，你来决定。
靠打字交流的人（AAC 用户）常常只打几个关键词，或者打出错别字。OneVoice 2.3 beta 用**在笔记本上本地运行的 Spark-X2.6-4B** 把这些输入补成完整的话。用户核对每一处改动、确认之后，Mac 才会说出来。

![精选 Before/After](showcase_board.png) —— *13 个精选案例，2026-12-14 在本机实时重新生成。它们不是随机样本，整体结果和失败案例见下文。*

| 你输入 | 规则（只加标点） | Spark 建议（由你确认） |
|---|---|---|
| 超市 去 想 我 明天 | 超市，去，想，我，明天。 | **我想明天去超市。** |
| 遥控器 沙发 缝里（对方：你在找什么？） | 遥控器，沙发，缝里。 | **我在沙发缝里找遥控器。** |
| 孙子 生日 礼物 还没买 | 孙子，生日，礼物，还没买。 | **我还没给孙子买生日礼物。** |
| 请帮我倒杯开谁 | 请帮我倒杯开谁？ | **请帮我倒杯开水。** |
| 我想给女儿打电化 | 我想给女儿打电化。 | **我想给女儿打电话。** |

[real-model][curated]，每例用时 0.50–0.79 秒。

### 用户得到什么
- **补全与纠错**：零散的关键词能变成完整的句子，错别字和同音字也会被改正。
- **一屏对照 Before/After**：同一屏上并排显示原文、规则结果和 Spark 建议。每处改动都会高亮，并配一段文字说明（例如“替换：「谁」改为「水」”），读屏软件也能朗读这段说明。
- **由用户决定**：用户可以选择：
  - 确认 AI 建议；
  - 修改后再确认；
  - 改用自己的原文；
  - 拒绝建议。

  用户确认之前不会发声。AI 不会覆盖用户写的内容，也不会打乱选项的顺序。
- **本地运行**：Spark 通过 llama.cpp 在 `127.0.0.1` 本地运行，文字不会发送到云端模型。
- **离线也能用**：模型离线、被占用或出错时，原文和规则结果照样可以使用。
- **不会让用户久等**：

  | 请求后经过的时间 | App 的处理 |
  |---|---|
  | 0–3 秒 | 正常等待 |
  | 3–10 秒 | 继续等待，同时提示用户可以先用原文 |
  | 超过 10 秒 | 停止等待 |

  10 秒是工程设定，没有经过用户验证。

### 安装版实机演示
媒体：[MEDIA_URL]。截图、App 事件记录和合成的 WAV 都来自同一次运行。
1. **输入**：输入“孙子 生日 礼物 还没买”。原文和规则结果立即出现，不需要模型。
2. **请求 AI**：点击“AI 帮我整理（实验）”。本地真实的 Spark 用 0.82 秒（App 内计时 1.04 秒）给出“我还没给孙子买生日礼物。”，结果放在固定位置等候。
3. **核对**：打开对照界面，左右对比原文和建议，下方列出改动说明，并提示“AI 可能改变你的意思”。
4. **确认播放**：确认后，记录依次出现 `confirmed` → `playStarted` → `playFinished`，路由为“MacBook Air扬声器”[real-model][AX][playback]。
5. **错字例**：“请帮我倒杯开谁”被修复为“请帮我倒杯开水。”，流程相同。
6. **已知失败例**：输入“拖鞋 湿了 换一双”，Spark 输出“请换一双湿了的拖鞋。”，意思变了，而守卫没有拦住。
   - 改动说明显示“删除：「拖鞋湿了」”。
   - 用户拒绝后，原文保留，没有发声。
   - 这个错误是在用户核对时被拦下的，模型本身并没有做对。
7. **回退**：模型被占用、端口无法连接、桥接程序崩溃这几种情况都实际运行过，原文和规则结果始终可以使用。

### 支撑结论的证据
**规则基线（准确定义）**：
- 按空格切分，用“，”连接；
- 出现“吗、呢、什么”等疑问词时以“？”结尾，否则以“。”结尾；
- **从不改字、也不加字**，所以无论如何都修不了错别字。

**对比范围**：我们只和这条规则、以及用户原文做了比较，**没有和输入法纠错、拼写检查等非 AI 工具比较**。因此，不能声称 Spark 优于所有非 AI 的修复方法。

**探索阶段（V7，开发集）**：用真实的 Spark 试了 5 个方向。只有碎片关键词、错字和语序这两类，Spark 同时好过原文和规则。

**确认实验（V8、V9）**：两批新冻结的案例，每批 36 个，由 AI 编写（30 个残缺输入 + 6 个完整句对照），每批由两位 AI 盲评。结果见上表，图为 `fig_repair_v8_v9.png`。
- **可用句数**：在 30 个残缺输入中，Spark 比规则**多出 14–18 句**可用的句子，按两批、两位评审分别计算的净增益是 +17、+14、+17、+18。
- **意思改变**：约每 6 句中有 1 句意思被改变。
- **门槛**：两批都没有达到事先设定的门槛。我们按计划在此停止，没有再做第三次实验。
- **统计显著性**：p 值很小，但这不代表产品安全，也不代表真实用户的输入效率。

**超时规则 [post-hoc]**：用 V9 的实际计时重放发现，如果 3 秒就硬性截止，会丢掉 5 个原本可用的结果；因此 beta 最多等 10 秒。等待时长不影响意思被改变的次数。

**早期研究**：早期实验（包括负结果）完整保留在 `EVIDENCE_TABLE_23.md`。
- V1–V2：猜测用户立场没有帮助。
- V3：自由改写会改变意思。
- V4/GPT-A：从候选中受限选择，并不比固定句子好。
- V5：冲突检测没有通过。

### 贡献归属
| 组成部分 | 贡献 |
|---|---|
| **Spark** | 修复句子，带来上面的净增益。 |
| **OneVoice 自研工程** | 保留原文；guard2（拦截数字或否定词被改、“帮我/陪我”方向颠倒、照搬对方原话等情况）；固定的结果位置；差异高亮和改动说明；确认后才发声；柔性等待和作废过期请求；离线时回退到规则；焦点与异常处理。**差异显示只能帮助用户核对，不能保证意思不变。** |
| **SkillHub 技能**（`github/ios-accessibility`） | 只在开发阶段使用。它的审查清单定下了我们的设计门槛：语义控件、焦点回位、`.isModal` 加 Esc、开关扫描时不重排、不只靠颜色、读屏播报、44 点行高、稳定的自动化标识、不做无依据的声明。逐条对应见 `SKILLHUB_EVIDENCE_23.md`。 |

### 技术细节
- **模型**：`XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c8…`，Q4_K_M。
- **运行环境**：llama.cpp b12556（Metal），MacBook Air M3。
- **推理参数**：temperature 0，top_k 1，seed 724，最多输出 100 个 token，关闭 thinking。
- **提示词**：`prompt_repair_p4.txt`，即 V8/V9 冻结的版本，App 内的版本与之逐字节相同。
- **云端用途**：云端编程 Agent 只在开发时使用，运行时不调用。
- **回退**：2.2.0 稳定版单独保留，可以回退。
- **复现**：公开包见 [CODE_URL]。
  - 离线检查：`run_offline_checks_23.sh` 会构建 App 并核对与随包二进制逐字节一致、运行单元测试、校验冻结文件哈希，并重新计算 V8/V9 分析和敏感性分析。
  - 在线运行：先用 `start_spark.sh` 启动模型，再运行 `tests/live.py`（会播放声音）。
- **评审可以亲手做的检查**：
  - **开关控制**：AI 建议就绪时，已有的行不移动。
  - **VoiceOver**：在对照界面按 Esc，焦点应回到原处，改动说明能被朗读。
  - **`BUSY` 文件**：创建后，输入和规则结果仍然可用。

### 局限
- **数据与评审**：所有案例都是虚构的，由 AI 编写，也由 AI 评审，没有 AAC 用户或真人参与，也**没有人工核对**。官方模板要求人工核对，所以这是一项合规和评分风险。
- **自动化测试的边界**：界面测试都是**辅助功能接口的自动化，不是真人使用辅助技术**。实体按键、VoiceOver、开关控制和全键盘控制都没有人工测试过，也没有做声学录音。
- **合成快捷键**：在最终构建的前一版上通过了测试。在最终构建上，通过的那次记录被意外覆盖，补测因为不想抢占用户正在使用的前台窗口而暂缓。
- **意思改变**：约 1/6 的输出改变了原意，其中有的能通过 guard2。差异显示和确认能帮助用户核对，但**不能保证意思不变**。
- **使用范围**：不可用于紧急求助、用药等高风险表达。

### 贡献者与披露
- **贡献者**：[CONTRIBUTORS]。
- **AI Agent 分工**：全部代码、测试、案例和文档都由 AI Agent 完成。
  - GPT：总体负责与审计。
  - Codex：2.0–2.2.0 的工程实现。
  - Claude Code：实验、2.1.x、2.3.0-beta、验收与材料。

  这些 Agent 不列为贡献者。
- **依赖**：llama.cpp（MIT）、SkillHub 技能（PolyForm Perimeter 1.0.0，不转载）、Apple 系统框架、Python 标准库。
- **许可证**：[LICENSE]。
