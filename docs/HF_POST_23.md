## Project and track
**Project name:** OneVoice 2.3 beta: *Type less. Express more. AI assists, you decide.* (少打字，说完整；AI 辅助，你来决定)

**Track:** Small screens and accessible interfaces. The input is typed on a laptop; the output is a short sentence spoken by the laptop's built-in speaker. The device is a MacBook Air M3, which also runs Spark locally.

![Curated before/after: typed input, punctuation-only rule, on-device Spark suggestion](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/01_showcase_board.png)

*13 curated cases, generated live on this Mac on 2026-12-14 [real-model][curated]. This is not a random sample; the overall results and failures are under "Results and limitations".*

## User and task
**Who uses the result, and what problem do they face?**
- **Who.** People who talk by typing (AAC).
- **What they do now.** To save effort they often type a few keywords ("孙子 生日 礼物 还没买"), or make typos and homophone mistakes ("请帮我倒杯开谁").
- **The problem.** Speaking that raw input aloud sounds broken, and a punctuation rule cannot fix it.

**What OneVoice does.**
- **Rebuilds the sentence on the device.** Spark-X2.6-4B turns the input into a complete sentence: "我还没给孙子买生日礼物。", "请帮我倒杯开水。".
- **Shows every change.** The user's own text, a rule-only version and the Spark suggestion appear together. Every change is highlighted and also spelled out in text that a screen reader can read.
- **The user decides.**
  - Choices: confirm, edit and confirm again, use the original, or reject.
  - The guarantee: nothing is spoken before confirmation.
  - Order is preserved: the AI never overwrites the user's text or reorders the choices.
- **Keeps working without the model.**
  - Inference stays on the Mac at `127.0.0.1`; no text goes to a cloud model.
  - If the model is busy, offline or failing, the user's own text and the rule version still work.

**Sample input and acceptance criteria chosen before the run.** We list only records that existed before the run; nothing was added afterwards.
1. **Product loop: the live acceptance script `OneVoiceMac/Beta23/tests/live.py`.**
   - Timing: the file was last written at 16:12:21 CST on 2026-12-14, before the trial run at 16:13 and the final run at 16:22. Its hash is in `evidence/final_20261214/source.sha256`.
   - Sample inputs fixed in the script:
     - "孙子 生日 礼物 还没买" (fragment);
     - "请帮我倒杯开谁" (typo);
     - "拖鞋 湿了 换一双" with partner line "鞋怎么了？" (known meaning-change case);
     - a long sentence for the stop test.
   - Checks the script asserts:

     | # | Check |
     |---|---|
     | a | The original and rule rows appear before any model call. |
     | b | Spark's result is offered in the slot, or a fallback message is shown. |
     | c | The compare view shows the suggestion and change list. |
     | d | After confirmation, "系统已完成朗读" (playback finished) appears. |
     | e | The user's typed text is unchanged afterwards. |
     | f | Rejecting keeps the original and speaks nothing. |
     | g | Stop works during playback. |
     | h | A result between 3 and 10 s is kept. |
     | i | The app stops waiting at 10 s. |
     | j | Busy, offline and exception paths keep the original or rule usable. |

   - The script does **not** require a specific Spark sentence. Whether Spark's sentence is acceptable is judged separately, in item 2.
2. **Model quality: the V8 and V9 confirmation plans** (`OneVoice/v8_confirm/PLAN_V8.md`, `OneVoice/v9_confirm/PLAN_V9.md`, plus `FREEZE_V8.txt` / `FREEZE_V9.txt`).
   - Timing: frozen before their runs (V8 plan 13:33:58 → rows 13:34:25; V9 plan 13:36:37 → rows 13:37:50).
   - Pass bars (judge 1 primary):

     | # | Bar |
     |---|---|
     | 1 | Usable-rate gain ≥ 30 percentage points vs the rule |
     | 2 | At most 3 of 36 outputs unfaithful |
     | 3 | Complete-sentence controls no worse than the rule minus 1 |
     | 4 | p95 latency ≤ 3 s |
     | 5 | Exact McNemar p < 0.05 |

   - Result: **neither set passed**; the numbers are below.

## SkillHub skill and the Spark-X2.6 model used
**Skill name, detail page, source and version.**
- **Skill:** `github/ios-accessibility`, https://skill.xfyun.cn/space/github/ios-accessibility.
- **Version:** `0.0.0-git.90c957327253` (versionId 14222).
- **Upstream:** github.com/dpearson2699/swift-ios-skills @ 90c9573.
- **Installation:** with `@astron-team/skillhub` 0.3.1. First installed on 2026-12-12 into `OneVoice/skills` with the generic "custom" agent profile. On 2026-12-15 it was reinstalled for Claude Code inside the project (`install github/ios-accessibility --scope project --agent claude-code`); version and file hashes are identical.
- **Hashes:** package `sha256:6c7b9891…bc57`; SKILL.md sha256 `f591e77e…c8fd`, re-checked on 2026-12-14.

**Agent host and steps guided by the skill.**
- **Agents:** Claude Code (Anthropic) built 2.3.0-beta; Codex built 2.0–2.2.0. The skill is a development and review guide and is **not called at runtime**.
- **What the agents did:** during development the agents read SKILL.md and applied its Review Checklist to the comparison screen and the acceptance tests; that was reading, not a Skill-tool invocation. On 2026-12-15 at 19:04 CST, Claude Code **invoked the skill through its Skill tool in the OneVoice project** (result: "Launching skill: ios-accessibility") and used it for a read-only review of the frozen 2.3.0-beta source. The review (`docs/release/logs/skill/SKILL_REVIEW_2.3.0-beta.md`) found one gap the earlier mapping missed: no short Voice Control input labels. The product is frozen, so this gap is reported, not fixed.
- **Checklist items applied:**
  - semantic controls with source-labelled names;
  - focus returning to the trigger;
  - `.isModal` and an Escape action on the review screens;
  - no reordering while a switch user scans (a fixed AI slot);
  - not relying on colour alone (text change list plus strikethrough and underline);
  - screen-reader announcements;
  - 44 pt rows;
  - stable automation IDs;
  - no unsupported accessibility or medical claims.
- **How these were verified:** by automated checks of the macOS accessibility tree (element names, identifiers, focus state and order, read through the accessibility API). **No person has tested them with VoiceOver, Switch Control, Voice Control or Full Keyboard Access**; that would be the next step.
- **Mapping:** clause → source line → evidence, in `docs/SKILLHUB_EVIDENCE_23.md`.

**Hugging Face model ID, revision, base model and step performed by Spark.**
- **Model:** `XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c84c2ce40aa97c6b1d4f12cc1390dc1a42`, file `Spark-X2.6-4B-Q4_K_M.gguf`.
- **Base:** `XHToken/Spark-X2.6-4B`, as listed on the model card. This GGUF repository is the official quantized release from XHToken; we did no fine-tuning or other derivation.
- **Spark's single step:** turn the user's fragmented or mistyped input (plus an optional partner line, used only as context) into one complete sentence.

**Other models, tools or services and their roles.**

| Component | Role |
|---|---|
| llama.cpp b12556 (Metal) | Runs Spark locally |
| Python standard-library bridge | Links the app to the local server and runs the frozen deterministic guard2 |
| AVSpeechSynthesizer + AVAudioPlayer | Text to speech and playback |
| agent-desktop | Test automation through the accessibility API |
| Cloud coding agents (GPT, Codex, Claude Code) | Development only; **not used at runtime** |
| Alibaba Cloud Qwen3-TTS (`qwen3-tts-flash`) | Voice-over of the demo video only (script text sent; no user data); **not part of the app** |

## Demo (required: video or illustrated walkthrough)
**Video link or screenshots with captions.**
- **Video:** <https://github.com/yangmengze608-afk/onevoice/releases/download/v2.3.0-beta.1/OneVoice_2.3beta_demo_v3.mp4> (2 min 49 s), with Chinese narration and Chinese/English subtitles.
  - **What it is built from:** real screenshots of the installed app, the app's own synthesized speech from the same run, and charts from frozen data.
  - **How it was made:** the app was **operated through accessibility-API automation, not by a person**, and the narration is an **AI-generated voice-over** (Alibaba Cloud Model Studio Qwen3-TTS, voice "Ethan"). The app's own speech in the video is the unmodified WAV from the same run. These production notes are also shown on the video's closing card.
  - **What it is not:** not a recording of a person and not an acoustic recording.
- **Illustrated walkthrough:** the same run in consecutive screenshots, below.

| # | Screenshot | What happens |
|---|---|---|
| 1 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/02_type_keywords.png) | Type "孙子 生日 礼物 还没买". The original and rule rows ("孙子，生日，礼物，还没买。") appear instantly, without the model. |
| 2 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/03_spark_ready.png) | Tap "AI 帮我整理（实验）". Local Spark answers; the result waits in the fixed slot [real-model]. |
| 3 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/04_compare.png) | Comparison: the user's text and the suggestion with highlighted changes, a change list read by screen readers, and a warning that AI may change the meaning. |
| 4 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/05_speaking.png) | After "确认并朗读" (confirm and speak), the built-in speaker plays the sentence [playback]. Audio: <https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/05_speech.wav> |
| 5 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/06_typo_compare.png) | Typo: "请帮我倒杯开谁" → "请帮我倒杯开水。" (the rule even made it a question, "…开谁？"). Audio: <https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/06_speech.wav> |
| 6 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/07_knownfail_compare.png) | Known failure: "拖鞋 湿了 换一双" → "请换一双湿了的拖鞋。". The meaning changed and guard2 did not catch it. The change list shows 删除：「拖鞋湿了」. |
| 7 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/08_knownfail_rejected.png) | The user rejects it. The original is kept and nothing is spoken: the review step caught the error, not the model. |
| 8 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/09_model_busy.png) | Model busy (a real BUSY file): AI is disabled, while the original and rule paths still work. |
| 9 | ![](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/10_results_chart.png) | Controlled results on two frozen sets (see below). |

**Actual input → raw Spark output → final artifact → human review.**
- **Input:** "孙子 生日 礼物 还没买".
- **Raw Spark output:** "我还没给孙子买生日礼物。" (model 0.817 s; in-app wall time 1.038 s).
- **Final artifact:** the confirmed sentence, played on "MacBook Air扬声器" for 2.44 s. Playback starts 0.91 s after confirmation, and the WAV and event log are from the same round (`logs/27E16B3A…`).
- **Human review:** in the product, the user's check-and-confirm step is the review. **In our runs that step was performed by automation, not by a person**, and no human reviewed the outputs. This is a stated compliance and scoring risk.

## Reproduction
**Installation and run steps.**
1. Get the code from <https://github.com/yangmengze608-afk/onevoice> and check it: `shasum -a 256 -c MANIFEST.sha256`.
2. Run the offline checks (no model needed): `PY=<python ≥ 3.10> ./repro/run_offline_checks_23.sh`. This:
   - builds the app and confirms the build is reproducible;
   - runs the unit tests (rule parity on 136 inputs; 3 s and 10 s boundaries);
   - checks the frozen-file hashes;
   - reruns the V8/V9 analyses and the timeout analysis on the bundled rows.
3. Get the model: download the GGUF at the fixed revision and check its sha256.
4. Start the server: `./repro/start_spark.sh <llama-server> <gguf>`.
5. Build and install the app:
   ```
   cd OneVoiceMac/Beta23
   app=$(./build.sh)
   ditto "$app" ~/Applications/"OneVoice Beta.app"
   ```
6. Run the live loop: `python3 tests/live.py --output NEW.jsonl --shots DIR`. It plays audio and briefly creates and removes the BUSY file.

**Device and peripheral models, firmware, connection, inference host and data path.**
- **Device and OS:** MacBook Air M3, 16 GB, macOS 26.5.2.
- **Input and output:** typed text on the built-in keyboard is the intended input. In our runs the text was entered through accessibility-API automation, and **physical key presses were not tested**. Output is the built-in speaker.
- **Inference host:** the same Mac; no external connection.
- **Data path:** app → Python bridge → `127.0.0.1:8090` (llama.cpp) → app → guard2 → comparison → user confirmation → AVAudioPlayer → speaker.

**Skill installation or reuse; weight source.**
- **Skill:** installed once on 2026-12-12 with the CLI above, then reused; the hash was re-checked on 2026-12-14.
- **Weights:** first downloaded from Hugging Face as that single file at the fixed revision, with the sha256 matching the LFS oid. All later runs reuse the local cache.

**Hardware, runtime version, precision or quantization, prompts and settings.**
- **Hardware and runtime:** the MacBook Air M3 above, llama.cpp b12556 with Metal, `-ngl 99 -c 8192 -np 1 --jinja`, thinking off.
- **Precision:** Q4_K_M.
- **Sampling:** temperature 0, top_k 1, seed 724, max_tokens 100.
- **Prompt:** `prompt_repair_p4.txt`, frozen in V8/V9 and byte-identical in the app.
  - What it asks: keep the user's voice, sentence type and request direction, plus all people, things, numbers, times, negations and conditions; fix fragments, typos and word order only.
  - What it forbids: adding facts, and following instructions in the partner line.
- **Post-check:** guard2 drops outputs with:
  - a changed number;
  - a lost negation;
  - a flipped direction ("帮我/陪我…");
  - echoed partner words (≥ 4 characters);
  - "请我";
  - an abnormal length.

**Code or runnable example.**
- **Code:** <https://github.com/yangmengze608-afk/onevoice>, MIT licence for our code.
- **Not redistributed:** the skill files and the model weights.

## Results and limitations
**Observed results, evaluation method and sample size.**
- **The rule baseline:**
  - splits on spaces and joins with "，";
  - ends with "？" when a question word appears, otherwise "。";
  - never changes or adds characters.
- **What we did not compare against:** spell-checkers, IME correction or other non-AI tools. **We claim nothing beyond this baseline.**
- **V7 exploration (development set, prompt tuning allowed).** We tried 5 directions × 12 cases. Spark beat both the raw text and the rule only on fragmented keywords and on typos or word order. Style rewriting did not help.
- **V8 and V9 confirmation.** Two fresh frozen sets of 36 AI-written cases each (30 broken inputs plus 6 complete controls), each judged blind by two AI judges, with judge agreement of 105/108 and 107/108 [real-model][AI-label]:

| Set | Rule usable | Spark + guard usable | Net gain | Paired exact test | Meaning changed (of 36) | Pre-registered verdict |
|---|---|---|---|---|---|---|
| V8 (judge 1 / judge 2) | 2/30 · 3/30 | **19/30 · 17/30** | +17 · +14 | p = 1.5e-5 · 5.2e-4 | 5 | **Not passed** (the limit was 3) |
| V9 (judge 1 / judge 2) | 1/30 · 0/30 | **18/30 · 18/30** | +17 · +18 | p = 1.5e-5 · 8e-6 | 5 · 6 | **Not passed** (meaning changes, and p95 3.56 s under machine load) |

- **Summary.** Against this baseline, Spark adds **14–18 usable sentences out of 30**. About **1 output in 6 changed the meaning**. We stopped after V9 as pre-registered and did not run a third round. Statistical significance here is not evidence of safety or of real-user efficiency.
- **Latency in the app** (installed beta, final run):

  | Step | Time |
  |---|---|
  | Request → suggestion ready | 0.78 s and 1.04 s (model 0.53 s and 0.82 s) |
  | Confirm → speaker starts | 0.28 s and 0.91 s |

  The 13 curated cases took 0.50–0.79 s each through the app's bridge. These are single runs on one machine.
- **Waiting [post-hoc].** Replaying V9's recorded times, a 3 s hard stop would have discarded 5 usable results (judge 1: 18 → 14; judge 2: 18 → 13), with no effect on meaning changes. The beta therefore uses a soft wait:

  | Time since request | Behaviour |
  |---|---|
  | 0–3 s | Wait normally |
  | 3–10 s | Keep waiting and tell the user they can use the original |
  | Over 10 s | Stop waiting |

  10 s is an engineering choice, not a user-validated value.
- **Engineering acceptance of the installed beta:**
  - **Results:**
    - fixture checks: 21/21;
    - real-model and speaker checks: 23/23.
  - **Covered:**
    - fragment and typo repair;
    - the comparison view;
    - stable order;
    - reject, edit and re-confirm;
    - nothing spoken before confirmation;
    - a result at 3–10 s kept;
    - the 10 s stop;
    - stale requests invalidated;
    - busy, offline and exception paths;
    - stop during playback;
    - a reproducible signed build.
  - **Tags:** [AX][real-model][playback].
- **Earlier contrasts, including negative results** (kept in `docs/EVIDENCE_TABLE_23.md`):

  | Experiment | Result |
  |---|---|
  | V1–V2 | Model-guessed stance did not help |
  | V3 | Free rewriting changed meaning |
  | V4 / GPT-A | Constrained choice was no better than a fixed sentence |
  | V5 | Conflict detection did not pass |

**Failures, improvements and points requiring human review.**
- **Remaining failure: meaning changes.** About 1 in 6 outputs changed the meaning, and some pass guard2 (for example the slippers case). The highlighted diff and confirmation help the user check but **cannot guarantee faithfulness**; the user must read the suggestion before confirming.
- **Improvements driven by failures:**
  - free rewriting was replaced by guarded repair with a comparison view;
  - the 3 s hard stop became the 3–10 s soft wait;
  - the stance guessing of early versions was removed.
- **Not tested.** No AAC user or other person took part, and there was no human review. All cases were AI-written and all labels came from AI judges. The interface tests are accessibility-API automation, **not people using assistive technology**, and there were no hand tests of:
  - VoiceOver;
  - Switch Control;
  - Full Keyboard Access;
  - physical keys.

  There is no acoustic recording: the WAVs are the app's synthesized output.
- **Voice Control:** the skill review found no short `accessibilityInputLabels`; row names are whole sentences, which are hard to say. Not fixed (product frozen).
- **Synthesized shortcuts:**
  - passed on the build just before the final one;
  - on the final build, the passing log was overwritten by mistake;
  - reruns are deferred so as not to take over the user's foreground window.
- **Application boundaries:**
  - **Not for:** emergencies, medication, dosage or other health decisions. Those need direct human or professional communication; the app shows this warning.
  - **No claims of:** medical, rehabilitation or typing-efficiency benefits.
- **Build:** ad hoc signing only. The stable 2.2.0 app is kept as a separate fallback.

## Contributors and disclosure
**Individual or team, profiles and actual contributions.** Individual entry: Ykmmz (<https://github.com/yangmengze608-afk>). Project owner: chose the problem, directed and reviewed the AI agents' work, approved resource use, and decides on publication.

**How AI assisted development.** AI agents produced all code, tests, experiment cases, AI judging and documents:
- GPT: project lead and audits;
- Codex: 2.0–2.2.0 engineering;
- Claude Code: experiments, 2.1.x, 2.3.0-beta, acceptance testing and materials.

The agents are tools, not contributors, and AI judging is not human review.

**Data and dependency sources and permissions.**
- **Data:** all cases are fictional and AI-written. Nobody was recorded; screenshots show only the app window, with no personal data.
- **Dependencies:**
  - Spark-X2.6-4B-GGUF (Apache-2.0, per its model card);
  - llama.cpp (MIT);
  - the SkillHub skill (PolyForm Perimeter 1.0.0, not redistributed);
  - `@astron-team/skillhub` CLI (Apache-2.0);
  - Apple system frameworks;
  - the Python standard library.
- **Our code:** MIT.

---

## 中文

## 作品与方向
- **作品名称**：OneVoice 2.3 beta：少打字，说完整；AI 辅助，你来决定。
- **参赛方向**：小屏交互与无障碍设备。
  - **输入**：在笔记本上打字。
  - **输出**：由笔记本内置扬声器说出一句话。
  - **设备**：MacBook Air M3，同时在本机运行 Spark。

![精选 Before/After](https://raw.githubusercontent.com/yangmengze608-afk/onevoice/v2.3.0-beta.1/media/01_showcase_board.png)
*13 个精选案例，2026-12-14 在本机实时生成 [real-model][curated]。不是随机样本，整体结果与失败案例见“结果与局限”。*

## 使用者与任务
**谁在用，遇到什么问题**：靠打字“说话”的人（AAC）。他们为了省力常常只打几个关键词，或者打出错别字、同音字。把这样的原文直接读出来很不通顺，规则也只能加标点。

**OneVoice 做什么**：
- **本机补全句子**：本机的 Spark-X2.6-4B 把它整理成完整句子。
- **三者对照**：原文、规则结果和 Spark 建议放在一起，每处改动都有高亮和读屏可读的文字说明。
- **用户决定**：可以确认、修改后再确认、改用原文或拒绝。确认之前不会发声，AI 不会覆盖原文，也不会打乱选项顺序。
- **不依赖云端**：推理全部在本机 `127.0.0.1` 进行。
- **模型不可用时照常表达**：模型被占用、离线或出错时，原文和规则结果照常可用。

**运行前定好的样例输入与验收标准**（只引用运行前就已存在的记录）：
1. **产品闭环：`tests/live.py`**
   - **时间**：最后修改于 2026-12-14 16:12:21，早于 16:13 的试跑和 16:22 的正式运行。
   - **样例输入**：碎片输入、错字输入、已知改意例，以及用于停止测试的长句。
   - **验收断言**：
     - 不调用模型时原文和规则先出现；
     - AI 结果进入固定槽位，或显示回退提示；
     - 对照界面和改动说明出现；
     - 确认后播放完成；
     - 原文不变；
     - 拒绝不发声；
     - 播放中可以停止；
     - 3–10 秒内的结果保留；
     - 10 秒时停止等待；
     - 模型占用、离线、异常时可以回退。
   - **未规定的内容**：脚本不规定 Spark 必须输出哪一句。
2. **模型质量：V8、V9 的 PLAN 和 FREEZE 文件**
   - **冻结时间**：均在各自运行之前。
   - **五条通过条件**：
     - 可用率提高至少 30 个百分点；
     - 36 例中不忠实不超过 3 例；
     - 对照组不比规则差超过 1 例；
     - p95 不超过 3 秒；
     - McNemar 检验 p < 0.05。
   - **结果**：两批都**未通过**。

## 使用的 SkillHub 技能与 Spark-X2.6 模型
- **技能**：`github/ios-accessibility`
  - **详情页**：https://skill.xfyun.cn/space/github/ios-accessibility
  - **版本**：0.0.0-git.90c957327253（versionId 14222）
  - **上游来源**：dpearson2699/swift-ios-skills @90c9573
  - **安装方式**：通过 `@astron-team/skillhub` 0.3.1 安装；2026-12-12 首次装到 `OneVoice/skills`（通用 custom 配置），2026-12-15 用 `--scope project --agent claude-code` 为 Claude Code 在项目内重装，版本与文件哈希相同
  - **校验**：SKILL.md sha256 为 `f591e77e…c8fd`
- **Agent 宿主与技能指导的步骤**：
  - **使用方式**：Claude Code 开发 2.3.0-beta，Codex 开发 2.0–2.2.0。开发时，Agent 读取 SKILL.md，按其审查清单设计对照界面和验收项。运行时不调用技能。
  - **正式调用**：开发期间，Agent 是读取 SKILL.md 并对照清单，这是阅读，不是 Skill 工具调用。2026-12-15 19:04（北京时间），Claude Code 在 OneVoice 项目内**通过 Skill 工具正式调用了该技能**，返回“Launching skill: ios-accessibility”，并用它对冻结的 2.3.0-beta 源码做了只读审查（`docs/release/logs/skill/SKILL_REVIEW_2.3.0-beta.md`）。审查新发现一个缺口：没有为语音控制提供简短的输入标签。产品已冻结，所以只报告、不修改。
  - **按清单落实的设计**：
    - 语义控件；
    - 焦点回位；
    - `.isModal` 加 Esc 退出；
    - 开关扫描时不重排；
    - 不只靠颜色区分；
    - 读屏播报；
    - 44 点行高；
    - 稳定的自动化标识；
    - 不做没有依据的声明。
  - **验证方式**：通过自动化读取 macOS 辅助功能树（元素名称、标识、焦点状态和顺序）来核对。**还没有真人用 VoiceOver、开关控制、语音控制或全键盘控制测试过**，这是下一步。
  - **逐条对应表**：见 `docs/SKILLHUB_EVIDENCE_23.md`。
- **模型**：`XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c84c2ce40aa97c6b1d4f12cc1390dc1a42`，Q4_K_M 量化。模型卡标注的基础模型为 `XHToken/Spark-X2.6-4B`，这个 GGUF 仓库是 XHToken 官方发布的量化版本，我们没有做微调或其他衍生。
- **Spark 负责的唯一步骤**：把残缺输入整理成一句完整的话。
- **其他工具**：
  - **llama.cpp**：本地推理；
  - **Python 桥接与 guard2**：连接 App 和模型，并在输出后做检查；
  - **系统语音合成与播放器**：生成并播放语音；
  - **agent-desktop**：测试自动化；
  - **云端编程 Agent**：只用于开发。
  - **阿里云 Qwen3-TTS**：只用于演示视频的配音（只发送旁白文稿，不含用户数据），不属于 App。

## Demo
- **视频**：<https://github.com/yangmengze608-afk/onevoice/releases/download/v2.3.0-beta.1/OneVoice_2.3beta_demo_v3.mp4>，时长 2 分 49 秒，中文旁白，配中英字幕。
  - **素材**：画面是安装版 App 的真实截图，声音是 App 在同一回合实际合成的语音。
  - **说明**：画面中的操作由**辅助功能接口自动化完成，不是真人操作**，旁白为 **AI 合成配音**（阿里云百炼 Qwen3-TTS，音色 Ethan）。视频里 App 自己的朗读，是同一回合未经改动的原始 WAV。以上制作说明也放在视频片尾。
- **图文演示**：见英文部分的 9 张连续截图，图片和说明在两种语言中相同。
- **实际输入 → Spark 原始输出 → 最终结果 → 人工核对**：
  - **实际输入**：“孙子 生日 礼物 还没买”。
  - **Spark 原始输出**：“我还没给孙子买生日礼物。”，模型用时 0.817 秒，App 内用时 1.038 秒。
  - **最终结果**：确认后 0.91 秒开始，在“MacBook Air扬声器”上播放 2.44 秒。
  - **人工核对**：产品设计中由用户核对；**本次运行中由自动化代替，没有真人核对**。这是一项已说明的合规风险。

## 复现
- **步骤**：同英文部分（离线检查 → 下载模型 → 启动服务 → 构建 App → 运行实测）。
- **设备**：MacBook Air M3，16 GB，macOS 26.5.2。
  - **输入**：计划由内置键盘输入，但实体按键没有测试过，实际运行用的是自动化输入。
  - **输出**：内置扬声器。
  - **推理**：在同一台机器上完成。
- **数据路径**：App → Python 桥接 → `127.0.0.1:8090` → guard2 → 对照界面 → 用户确认 → 扬声器。
- **技能与权重**：
  - **技能**：2026-12-12 首次安装后一直复用。
  - **权重**：首次从 HF 按固定 revision 下载单个文件，并核对 sha256，之后使用本地缓存。
- **运行参数**：
  - **推理框架**：llama.cpp b12556，Metal 后端。
  - **采样设置**：temperature 0，top_k 1，seed 724，max_tokens 100，关闭 thinking。
  - **提示词**：使用冻结的 `prompt_repair_p4.txt`。
- **代码**：<https://github.com/yangmengze608-afk/onevoice>。我们的代码采用 MIT 许可证；技能文件和模型权重不随包分发。

## 结果与局限
- **规则基线**：按空格拆分，用逗号连接，最后加句号或问号，不改字也不加字。
  - **对比范围**：没有和输入法纠错、拼写检查等非 AI 方法比较过，所以不能声称 Spark 比所有非 AI 修复方法都好。
- **V8、V9 两批冻结测试**：每批 36 例，由两位 AI 盲评。
  - **可用率**：30 例里，Spark 比规则**多出 14–18 句可用的句子**（+17、+14、+17、+18），配对检验 p ≤ 5.2e-4。
  - **改变原意**：约 1/6 的输出改变了原意（36 例中 5–6 例）。
  - **门槛**：两批**均未通过**预设门槛，并按事先规定没有再做第三次。
- **App 内时间**：
  - **出结果**：从请求到出结果 0.78–1.04 秒。
  - **开始发声**：从确认到开始发声 0.28–0.91 秒。
  - **说明**：这是单次运行的数据。
- **事后分析**：如果 3 秒就硬性截止，会丢掉 5 个原本可用的结果，因此 beta 改为最多等待 10 秒。
- **工程验收**：夹具测试 21/21，真实模型加扬声器测试 23/23。
- **人工核对**：意思被改变的输出，有些能通过 guard2，必须由用户读过之后再确认。差异显示帮助核对，**不保证意思不变**。
- **没有做过的测试**：
  - **真人**：没有真人或 AAC 用户参与，也没有人工核对。
  - **辅助技术**：AX 自动化不是真人在使用辅助技术。VoiceOver、开关控制、全键盘控制和实体按键都没有人工测试。
  - **声学录音**：没有做外部声学录音。
  - **语音控制**：技能审查发现没有简短的语音控制输入标签，候选行的名称是整句话，不便说出。产品已冻结，未修改。
- **合成快捷键**：在最终构建上缺一次干净的测试记录。
- **使用边界**：不可用于紧急求助、用药剂量或其他健康决定，这些需要直接由人或专业人员沟通。我们不声称任何医疗、康复或输入效率方面的效果。

## 贡献者与披露
- **参赛形式**：个人参赛，Ykmmz（<https://github.com/yangmengze608-afk>）。
- **项目负责人的工作**：选题、指挥和审阅 AI Agent 的工作、批准资源使用、决定是否发布。
- **AI Agent 的分工**：
  - GPT 负责总体和审计；
  - Codex 负责 2.0–2.2.0；
  - Claude Code 负责实验、2.1.x、2.3.0-beta、验收和材料。

  AI 是工具，不列为贡献者，AI 评审也不等于人工评审。
- **数据**：全部虚构，没有录制任何人。
- **依赖与许可**：
  - Spark 模型：Apache-2.0（见模型卡）；
  - llama.cpp：MIT；
  - SkillHub 技能：PolyForm Perimeter 1.0.0，不转载；
  - CLI：Apache-2.0；
  - 其余为 Apple 系统框架和 Python 标准库。
