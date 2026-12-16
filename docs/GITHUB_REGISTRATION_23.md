# GitHub Discussion #35 登记回复草稿（2.3.0-beta 候选，未发布）

- **回复位置**：https://github.com/XHToken/Spark-X2.6/discussions/35
- **前提**：HF 帖子发布之后才能回复。
- **生成方式**：用 `release/fill_placeholders.py --registration` 生成填好的版本。
- **授权**：未经用户明确授权，不得发布。

---

**OneVoice 2.3 beta: type less, express more. Local Spark suggests repairs for fragmented or mistyped input; the user reviews and confirms before the Mac speaks.**
- **HF Discussion**: <{{HF_DISCUSSION_URL}}>
- **Track**: Small screens and accessible interfaces.
- **Code and media**: <https://github.com/yangmengze608-afk/onevoice> · demo video <https://github.com/yangmengze608-afk/onevoice/releases/download/v2.3.0-beta.1/OneVoice_2.3beta_demo_v3.mp4>
- **Skill**: SkillHub `github/ios-accessibility` 0.0.0-git.90c957327253 (versionId 14222).
- **Runs on-device**: no cloud inference; typing and the rule row still work when the model is offline.
- **Model**: `XHToken/Spark-X2.6-4B-GGUF` @ 0f8445c8, Q4_K_M, llama.cpp b12556, running locally on a MacBook Air M3.
- **Key result (AI-authored fictional cases, independently blind-rated by two AI judges)**:
  - Usable sentences out of 30, punctuation-only rule vs Spark with guard: 2/30 → 19/30 (V8) and 1/30 → 18/30 (V9), judge 1. Across both sets and both AI judges, the net gain is 14–18 sentences.
  - About 1 in 6 outputs changed the meaning, so both pre-registered confirmations failed.
  - The feature is experimental and opt-in, and every output goes through an explicit review step.
- **Contributors**: Ykmmz — <https://github.com/yangmengze608-afk> — individual entrant; project owner
- **AI-assisted development**: yes. Details are in the HF post.

**OneVoice 2.3 beta：少打字，说完整。本地 Spark 为碎片和错字输入提供修复建议，用户核对确认后才由 Mac 发声**
- **HF 帖子**：<{{HF_DISCUSSION_URL}}>
- **方向**：小屏交互与无障碍设备。
- **代码与媒体**：<https://github.com/yangmengze608-afk/onevoice> · 演示视频 <https://github.com/yangmengze608-afk/onevoice/releases/download/v2.3.0-beta.1/OneVoice_2.3beta_demo_v3.mp4>
- **技能**：SkillHub `github/ios-accessibility` 0.0.0-git.90c957327253（versionId 14222）。
- **本地运行**：不依赖云端推理；模型离线时仍可直接表达。
- **模型**：`XHToken/Spark-X2.6-4B-GGUF` @ 0f8445c8，Q4_K_M，llama.cpp b12556，MacBook Air M3 本地运行。
- **核心结果（AI 编写的虚构案例，由两位 AI 评审独立盲评）**：
  - 30 例中的可用句数，只加标点的规则 → Spark 加守卫：V8 为 2/30 → 19/30，V9 为 1/30 → 18/30（评审 1）。两批 × 两位 AI 评审的净增益为 14–18 句。
  - 约 1/6 的输出改变了原意，因此两次预注册的确认实验都没有通过。
  - 该功能是实验性的，需要用户主动开启，所有输出都要经过明确核对。
- **贡献者**：Ykmmz — <https://github.com/yangmengze608-afk> — 个人参赛，项目负责人
- **AI 辅助开发**：有，详见 HF 帖子。
