# GPT 独立验收清单：OneVoice 2.3.0-beta（发布前历史记录）

> 本清单记录发布前的独立验收任务。项目已于 2026-12-16 发布；公开入口为 Hugging Face Discussion #22 与 GitHub Discussion #35。

逐项核对；路径相对于项目根 `#9/`（公开包内路径相同，前缀为包根）。

| # | 要求（来自 2.3.0-beta 指令） | 交付物 / 证据 | 建议核对方法 |
|---|---|---|---|
| 1 | 可直接启动的 2.3.0-beta.app，独立名称、Bundle ID 和日志，不覆盖 2.2.0 | `~/Applications/OneVoice Beta.app`；`OneVoiceMac/Beta23/Info.plist`；`evidence/final_20261214/stable_220_untouched.txt` | `tests/verify.py`；核对 2.2.0 哈希 |
| 2 | 复用 V9 冻结的提示词和 guard2 | `OneVoiceMac/Beta23/resources/`；`verify.txt` | 与 `OneVoice/v9_confirm/FREEZE_V9.txt` 对比哈希 |
| 3 | “AI 帮我整理”入口；原文对照；差异高亮加文字说明；确认后才朗读；可拒绝、编辑、改用原文、停止 | `evidence/final_20261214/fixture_shots/`、`live_shots/`、`ax_fixture.jsonl`、`live.jsonl` | 看截图 05、08、10，以及 live 04、09、14、16 |
| 4 | 柔性等待：0–3 / 3–10 / 超过 10 s；推理不阻塞；作废旧请求；迟到结果不覆盖 | `Core.swift` 中的 `WaitPolicy`；单元测试；`fixture_shots/11–12`；`live_shots/17–19` | 读 `ACCEPTANCE.md` 第 8–11 项 |
| 5 | 已更新 `GPT_BETA_DECISION_20261214.md` 中的性能要求，且没有修改历史判定 | 该文件末尾的“性能决策更新” | 对照原文：只追加，并在旧的 3 秒条目前加了“已被取代”标记 |
| 6 | 性能敏感性分析（3 / 5 / 10 / 不设上限）；复核 GPT 的数字；说明 6 次与 5 次的差异 | `OneVoice/v10_beta/sensitivity/` | `python3 sensitivity.py` |
| 7 | 用已知失败例验证用户能发现并拒绝 | 夹具 w04 和今天的真实输出（`live_shots/14–15`） | 不得据此宣称模型错误已消除 |
| 8 | 模型被占用、离线、异常；真实 Spark；真实扬声器；停止 | `live_shots/20–22`、`logs/*.jsonl` 和 WAV | 查看 `routeBefore`、`playFinished` 和 `stopped` |
| 9 | SkillHub 条款与 AX 验收 | `SKILLHUB_EVIDENCE_23.md` | **证据范围**：控件语义、焦点与顺序由 AX 自动化核验；最终构建的合成快捷键仍需一份干净的复跑记录 |
| 10 | 构建、签名、版本哈希、复现 | `codesign.txt`、`installed.sha256`、`source.sha256`；`repro/run_offline_checks_23.sh` | 在隔离环境运行，见 `PACKAGE_CHECK_23.txt` |
| 11 | 实验总表和对照图 | `EVIDENCE_TABLE_23.md`、`figures/fig_repair_v8_v9.png` | 数字取自冻结分析，作图脚本中有 assert |
| 12 | 精选 Before/After，实时重新生成，标为精选 | `OneVoice/v10_beta/showcase_live/` | 核对 jsonl 的时间戳与原始输出 |
| 13 | 中英文 HF 正文、GitHub 登记文本 | `HF_POST_23.md`、`GITHUB_REGISTRATION_23.md` | 发布前正文与登记草稿留档；线上入口见 Hugging Face Discussion #22 与 GitHub Discussion #35 |
| 14 | 独立、脱敏、可复现的公开候选包 | `Public_Beta23_20261214/` | 隐私 grep；MANIFEST；离线检查 |
| 15 | 2.2.0 回退说明 | `ROLLBACK_TO_220.md` | — |
| 16 | 贡献归属不混淆（Spark / 自研 / SkillHub） | `EVIDENCE_TABLE_23.md`“贡献归属”一节；HF 正文 | — |

## 需要 GPT 重点判断的风险
1. **改变原意**：V8/V9 中约 1/6 的输出改变了原意，其中有的能通过 guard2，例如 w04。产品只靠用户核对来拦截，这是 beta 能否作为投稿主版本的核心风险。
2. **门槛未过**：两次确认实验都没有通过预设门槛。正文中有“显著提升”的表述，但同时写明了未通过和局限，请审查措辞是否得当。
3. **10 s 上限**：10 s 是工程参数，没有经过用户研究。
4. **验证范围**：本次工程验收以 AX 自动化、合成键事件、本机 Spark 与系统播放器证据为主；模型案例与评审方法详见 V8/V9。
5. **合成快捷键**：最终构建上缺一次干净的合成快捷键记录。
6. **beta 的范围**：beta 去掉了 2.2.0 的意图选择器和受限二选一（理由见 `DESIGN_DECISIONS_23.md`）。
