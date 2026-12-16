# 2.3.0-beta 发布清单（发布前逐项勾选；未经用户明确授权，不得发布）

## A. 已由 Agent 完成并核验
- [x] 2.3.0-beta 是独立应用：名称、bundle ID、源码目录和日志目录都与 2.2.0 分开；2.2.0 安装版的哈希核对全部 OK。
- [x] 复用 V9 冻结的提示词、`repair_v8` 和 `guard2`，逐字节一致（`tests/verify.py`）。
- [x] 工程验收：夹具 21 项、真实 Spark 加扬声器 23 项、单元测试和构建核验全部通过；合成快捷键的情况如实记录（`ACCEPTANCE.md`）。
- [x] 事后超时敏感性分析：已复核 GPT 的 14/30、13/30；V9 超过 3 秒的是 5 次，原报告的 6 次是误计，在本分析中更正。
- [x] 精选展示由真实 Spark 实时重新生成，标为“精选”，失败例同页列出。
- [x] 证据总表、SkillHub 逐条对应、中英文 HF 正文、GitHub 登记草稿、回退说明。
- [x] 已在 OneVoice 项目内通过 Claude Code 的 Skill 工具正式调用 SkillHub 技能，并完成只读审查（`docs/release/logs/skill/`）。
- [x] 媒体已收入仓库的 `media/` 目录，发布时随仓库和 Release 一起上传，不需要另外上传。
- [x] 公开包隐私检查：用户名和邮箱各 0 处；已在隔离环境下运行无模型检查（见 D 节）。

## B. 必须由用户本人决定（GPT 已决定以 2.3.0-beta 为主版本、2.2.0 为回退版本；完整清单见 `docs/FINAL_SUBMISSION_CHECKLIST.md`）
- [ ] 明确授权发布，并确定发布时间（截止：北京时间 2026-12-21 07:59）。
- [ ] 明确批准许可证，并给出版权持有人名称（`LICENSE` 目前只是 MIT 草案）。
- [ ] 提供显示名、主页链接，并确认贡献说明的措辞。
- [ ] 确认 GitHub 账号和仓库名。
- [ ] 确认 Hugging Face 的发帖方式：在浏览器中登录，或由本人粘贴。
- [ ] 可选：补录真人实物操作视频；没有的话，正文已写明风险，不得用自动化冒充。
- [ ] 可选：电脑空闲时运行 `OneVoiceMac/Beta23/tests/keys_when_idle.sh`。

## B2. 发布操作
按 `docs/release/RELEASE_RUNBOOK.md` 逐步执行（填值 → 本地核对 → 建仓库与 Release → HF 发帖 → #35 登记）。

## C. 发布前最后核对
```bash
grep -noE "\{\{[A-Z_]+\}\}" Release_Filled/HF_POST_filled.md   # 应为空（由 fill_placeholders.py 生成）
find . -type f ! -name MANIFEST.sha256 | LC_ALL=C sort | xargs shasum -a 256 > MANIFEST.sha256
PY=<python3.10+> ./repro/run_offline_checks_23.sh
```

## D. 包核验记录
见与 zip 并列的 `PACKAGE_CHECK_RELEASE.txt`。zip 由 `zip_public.sh` 生成，不含 AppleDouble（`._*`）元数据。
