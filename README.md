# OneVoice 2.3 beta: type less, express more

**AI assists, you decide.** 少打字，说完整；AI 辅助，你来决定。

OneVoice is a macOS app for people who talk by typing (AAC). The user types a few keywords or makes typos, and **Spark-X2.6-4B running on the same Mac** suggests a complete sentence. The user compares it with what they typed and checks every highlighted change. The built-in speaker says the sentence only after the user confirms it.

![Curated before/after](media/01_showcase_board.png)
*13 curated cases generated live on-device. This is not a random sample; overall results and failures are in [Results](#results-and-limits).*

▶ **Demo video (2:49)**: `media/OneVoice_2.3beta_demo_v3.mp4`, with subtitles in `.zh.srt` and `.en.srt`.
- The app was operated by accessibility-API automation, not by a person.
- The voice-over is AI-generated (Alibaba Cloud Qwen3-TTS, voice "Ethan"); it is used only for this video, not in the app.
- The app's own speech in the video is the WAV recorded in the same run.

## What it does
- **Spark suggests a repaired sentence for fragments, typos and homophones; the user must check it.** For example, `孙子 生日 礼物 还没买` → `我还没给孙子买生日礼物。`, and `请帮我倒杯开谁` → `请帮我倒杯开水。` Suggestions can be wrong: in our tests about 1 in 6 changed the meaning.
- **Before and after on one screen.**
  - The user's text, a punctuation-only rule and the Spark suggestion appear together.
  - Changes are highlighted and also listed as text that screen readers can read.
- **The user decides.**
  - The user can confirm, edit and re-confirm, use the original, or reject.
  - Nothing is spoken before confirmation, and the AI never overwrites or reorders anything.
- **On-device.**
  - Inference runs on llama.cpp at `127.0.0.1`.
  - When the model is offline, busy or failing, the original and rule rows keep working.

| Step | Screenshot |
|---|---|
| Type keywords, and the original and rule rows appear instantly | ![](media/02_type_keywords.png) |
| Spark's suggestion waits in a fixed slot | ![](media/03_spark_ready.png) |
| Compare and check every change | ![](media/04_compare.png) |
| Confirm, and the built-in speaker plays the sentence ([audio](media/05_speech.wav)) | ![](media/05_speaking.png) |
| Typo repair suggestion, confirmed by the user ([audio](media/06_speech.wav)) | ![](media/06_typo_compare.png) |
| Known failure: the meaning changed and the user rejects it | ![](media/07_knownfail_compare.png) ![](media/08_knownfail_rejected.png) |
| Model busy: the original and rule rows still work | ![](media/09_model_busy.png) |

## Results and limits
![Results](media/10_results_chart.png)

- **Baseline.** The rule splits the input on spaces, joins the pieces with commas and adds 。 or ？ at the end. It never changes a character. We did not compare against spell-checkers or input-method correction.
- **Test set.** Two frozen sets of 30 broken inputs each, written by AI and blind-judged by two AI judges.
- **Results.**
  - Spark adds **14–18 usable sentences out of 30** over the rule.
  - About **1 output in 6 changed the meaning**.
  - **Both sets missed our pre-registered bars.**
- **Evaluation method.** The two frozen test sets use AI-authored fictional inputs, independently blind-rated by two AI judges. Interface behavior was checked through macOS accessibility-API automation, including semantic elements, focus and traversal order.
- The highlighted diff helps the user check but **does not guarantee the meaning is kept**.
- **Not for high-risk use.** Do not use it for emergencies, medication or other high-risk messages.
- **Full details:** [docs/HF_POST_23.md](docs/HF_POST_23.md), [docs/EVIDENCE_TABLE_23.md](docs/EVIDENCE_TABLE_23.md), and [acceptance report](OneVoiceMac/Beta23/evidence/final_20261214/ACCEPTANCE.md).

## Build and reproduce
- **Offline checks** (no model needed): `PY=<python ≥ 3.10> ./repro/run_offline_checks_23.sh`
- **Live run**: start the model with `repro/start_spark.sh`, then follow [REPRODUCE.md](REPRODUCE.md).
- **Source**: `OneVoiceMac/Beta23/` (SwiftUI app and Python standard-library bridge).
- **Experiments**: `OneVoice/` (V7–V9 and the analyses).
- **Package details**: [PACKAGE_README.md](PACKAGE_README.md).

**Model and runtime**
- **Model**: `XHToken/Spark-X2.6-4B-GGUF` @ `0f8445c8`, Q4_K_M, running on llama.cpp b12556 (Metal) on a MacBook Air M3.
- **SkillHub skill**: `github/ios-accessibility` 0.0.0-git.90c957327253, used to guide development (see [docs/SKILLHUB_EVIDENCE_23.md](docs/SKILLHUB_EVIDENCE_23.md)).

**Stable fallback**: OneVoice 2.2.0 (see [docs/ROLLBACK_TO_220.md](docs/ROLLBACK_TO_220.md)).

## Contributors and licence
- **Author**: Ykmmz (<https://github.com/yangmengze608-afk>). Code, tests and documents were produced with AI agents (GPT, Codex, Claude Code), which are disclosed in the HF post.
- **Code licence**: MIT ([LICENSE](LICENSE)). Third-party material keeps its own licence; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
