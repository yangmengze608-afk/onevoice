# OneVoice 2.3.0-beta 发布前检查清单（历史记录，2026-12-15）

> 本文件保留发布前的检查过程。项目已于 2026-12-16 发布；当前 GitHub 包与 Release 资产状态见仓库根目录的 `RELEASE_CHECKLIST_23.md`。

- **版本状态**：研发已结束，2.3.0-beta 已冻结，作为正式参赛主版本；2.2.0 作为稳定回退版本。
- **执行方式**：按 `release/RELEASE_RUNBOOK.md` 执行。
- **发布前提**：未经用户明确授权，不发布、不上传、不创建公开仓库。

## 1. 交付物位置
| 交付物 | 位置 | 校验 |
|---|---|---|
| 发布用公开包（v3 视频，第 2 版打包） | `Public_Beta23_Release_v3r2_20261215/OneVoice-2.3.0-beta-public.zip` | **245 个文件**（GPT 审计的 v3 第 1 版为 240 个）。zip 由 `zip_public.sh` 生成，**不含 AppleDouble（`._*`）元数据**，并保留可执行权限。zip 的 sha256、离线检查和逐文件对照结果见包外的 `PACKAGE_CHECK_RELEASE.txt`，不写进包内，以免自我引用。 |
| GitHub 仓库暂存（本地，未建仓） | `GitHub_Staging_Release_v3r2_20261215/onevoice/` | **264 个文件**（v3 第 1 版为 259 个），附 `MANIFEST.sha256`，隐私检查为 0 处。另含 `README.md`、`LICENSE`（**MIT 草案，尚未获批准，版权持有人待用户确定**）、`THIRD_PARTY_NOTICES.md` 和 `media/` |
| Release 资产 | `GitHub_Staging_Release_v3r2_20261215/release_assets/` | 公开包 zip、`OneVoice_2.3beta_demo_v3.mp4`（`21a20279…`）、App zip（`6789bc20…`，用 `ditto -x -k` 解压后签名有效，可执行文件 `934e7016…`）、`SHA256SUMS.txt` |
| HF 正文（模板版） | `Submission23/HF_POST_23.md` | 按官方 #35 模板的标题顺序组织；旧版本存于 `archive/` |
| GitHub #35 登记回复 | `Submission23/GITHUB_REGISTRATION_23.md` | HF 发帖后由填充脚本生成 |
| 演示视频（已批准） | `OneVoice/v10_beta/video/OneVoice_2.3beta_demo_v3.mp4`（v1、v2 保留） | 2:49，没有贯穿全片的横幅；**披露放在片尾 6 秒“制作说明”卡**；AI 配音为 Qwen3-TTS 的 Ethan，项目负责人已试听并认可；配中英字幕 |
| SkillHub 正式调用证据 | `release/logs/skill/` | 2026-12-15 19:04:39，在本项目内通过 Claude Code 的 **Skill 工具**调用 `ios-accessibility`，返回“Launching skill: ios-accessibility”；只读审查见 `SKILL_REVIEW_2.3.0-beta.md`；会话记录摘录和失败尝试也一并保存 |
| 回退说明 | `Submission23/ROLLBACK_TO_220.md` | — |

## 2. 官方 #35 模板字段对照
| 模板字段 | 正文位置 | 依据 |
|---|---|---|
| Project name / Track | Project and track | 小屏交互与无障碍设备 |
| Sample input and acceptance criteria chosen before the run | User and task | 只引用运行前已存在的记录：`tests/live.py` 和 V8、V9 的 PLAN/FREEZE |
| Skill name, detail page, source, version | SkillHub skill… | 详情页、版本、versionId、上游、两次安装命令、哈希 |
| Agent host and steps guided by the skill | 同上 | 开发期间是阅读清单；2026-12-15 通过 Skill 工具正式调用并做了审查，两者如实区分 |
| Model ID, revision, base model, Spark's step | 同上 | 实际运行 `XHToken/Spark-X2.6-4B-GGUF`；基础模型 `XHToken/Spark-X2.6-4B`；Apache-2.0 |
| Video or illustrated walkthrough | Demo | v3 视频，另附 9 张连续截图 |
| Input → raw output → artifact → review flow | Demo | 产品交互包含用户核对步骤；本次演示由 AX 自动化完成 |
| Reproduction / Results / Contributors | 对应各节 | 说明 AX 自动化验证范围，并将其作为工程证据报告 |

## 3. 媒体展示顺序（HF 正文、GitHub README 和视频保持一致）
1. 精选 Before/After
2. 输入
3. 真实 Spark 运行
4. 对照核对
5. 确认后发声（附 WAV）
6. 错字修复建议（附 WAV）
7. 已知失败，被用户拒绝
8. 离线回退
9. 对照实验图
10. 局限

**披露方式**：
- **视频**：片尾“制作说明”卡写明画面由自动化操作、旁白为 AI 配音、App 朗读为同一回合的原始语音。全片没有常驻横幅。
- **其他位置**：同样的说明写在 HF 正文、GitHub README、`media/MEDIA_INDEX.md` 和 `THIRD_PARTY_NOTICES.md` 中。

## 4. 已知缺口（如实保留）
- **合成快捷键**：最终构建上还缺一次干净的测试记录；`tests/keys_when_idle.sh` 只在电脑空闲时运行。
- **语音控制**：技能审查新发现，没有设置简短的输入标签。产品已冻结，只报告不修改。
- **验证范围**：本轮证据包括本机 Spark 实测、AX 自动化界面核验、AI 编写案例与 AI 盲评；结果描述当前工程与模型测试，不作为真实使用效果结论。
- **语义改变**：约 1/6 的输出改变了原意，两次确认实验都没有通过事先设定的门槛。

## 5. 仅剩的授权与填写事项（全部由用户本人决定）
1. **授权发布**：明确授权，截止时间为北京时间 2026-12-21 07:59。
2. **许可证**：明确批准 MIT，并确定版权持有人名称；在此之前，`LICENSE` 只是草案。
3. **贡献者信息**：提供显示名、主页链接，并确认贡献说明。
4. **GitHub**：确认账号和仓库名（模板不再预设默认仓库名）。
5. **Hugging Face**：在浏览器中登录后由我发帖，或者由本人粘贴发帖；必需的 ❤️ Like 点在基础模型 `XHToken/Spark-X2.6-4B` 上。
6. **执行发布**：以上都满足后，按 runbook 第 3–5 步执行，每一步只执行一次。
