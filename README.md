# OneVoice 2.3 beta: type less, express more

**AI assists, you decide.** 少打字，说完整；AI 辅助，你来决定。

OneVoice is a macOS app for people who talk by typing (AAC). The user types a few keywords or makes typos, and **Spark-X2.6-4B running on the same Mac** suggests a complete sentence. The user compares it with what they typed and checks every highlighted change. The built-in speaker says the sentence only after the user confirms it.

> **Beta safety notice:** AI suggestions can change the intended meaning, even when guard2 accepts them. Review the exact text before confirming speech. Use your original text or reject the suggestion if anything is wrong. Do not use this beta for high-risk messages.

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
- **Test sets.** V8 and V9 were two independent frozen sets of 36 AI-authored cases each (30 broken inputs and 6 complete controls), blind-rated by two AI judges.
- **Results.**
  - Spark adds **14–18 usable sentences out of 30** over the rule.
  - **Both sets failed the pre-registered meaning-change gate** (at most 3 of 36 cases): V8 had 5/36 flagged by each judge; V9 had 5/36 and 6/36, respectively. These are AI-judged model-output results, not real-user safety rates.
  - **Concrete guard2 miss:** `拖鞋 湿了 换一双` (“the slippers got wet; change them”) became `请换一双湿的拖鞋。` (“please put on a pair of wet slippers”) in a recorded V9 case. guard2 accepted it despite the altered intent. The live demo also shows a variant of this error.
  - V9 also exceeded its pre-registered p95 latency threshold. The beta remains experimental; confirmation and a visible diff do not eliminate semantic errors.
- **Evaluation method.** The two frozen test sets use AI-authored fictional inputs, independently blind-rated by two AI judges. Interface behavior was checked through macOS accessibility-API automation, including semantic elements, focus and traversal order.
- The highlighted diff helps the user check but **does not guarantee the meaning is kept**.
- **Not for high-risk use.** Do not use it for emergencies, medication or other high-risk messages.
- **Full details:** [docs/HF_POST_23.md](docs/HF_POST_23.md), [docs/EVIDENCE_TABLE_23.md](docs/EVIDENCE_TABLE_23.md), and [acceptance report](OneVoiceMac/Beta23/evidence/final_20261214/ACCEPTANCE.md).

## Beta.2 disclosure update (2026-12-17)

The new build (2300.2) adds a short, accessible reminder directly above the compare-and-speak controls: “AI 可能改变原意。朗读前请核对上方将要说出的完整文字。” It does not change the frozen prompt, guard2, model, speech-confirmation logic, or evaluation results. The screenshots, demo and historical acceptance report below were recorded on build 2300.1; they are retained as historical evidence. The new build has a separate release record and [targeted engineering checks](OneVoiceMac/Beta23/evidence/reviewer_20261217/REVIEW_CHECK.md).

![New confirmation reminder on the recorded wet-slippers failure (fixture replay, build 2300.2)](media/11_compare_warning_2300.2.png)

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
