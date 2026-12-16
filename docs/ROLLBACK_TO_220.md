# 回退到 2.2.0 稳定版说明

2.3.0-beta 与 2.2.0 相互独立，回退不需要改动任何文件。

| | 2.2.0 稳定版 | 2.3.0-beta |
|---|---|---|
| 安装位置 | `~/Applications/OneVoice.app` | `~/Applications/OneVoice Beta.app` |
| Bundle ID | `local.onevoice.product` | `local.onevoice.beta` |
| 源码 | `OneVoiceMac/Release22`（冻结） | `OneVoiceMac/Beta23` |
| 日志 | `~/Library/Logs/OneVoice` | `~/Library/Logs/OneVoiceBeta` |
| 公开包 | `Public_Final_20261214/OneVoice-2.2.0-public.zip`（sha256 `3bf50c37…8c3c`） | `Public_Beta23_20261214/`（候选） |
| Spark 用法 | 从两句白名单中受限选择，3 秒截止 | 修复残缺输入（实验），0–3–10 秒柔性等待 |

## 回退步骤
1. **退出 OneVoice Beta。**
2. **打开 `~/Applications/OneVoice.app`。** 可先核对哈希：`(cd ~/Applications/OneVoice.app && shasum -a 256 -c -) < OneVoiceMac/Release22/evidence/installed.sha256`。2026-12-14 的核对结果见 `OneVoiceMac/Beta23/evidence/final_20261214/stable_220_untouched.txt`，全部 OK。
3. **投稿材料改用 2.2.0 版本。** 使用 `Public_Final_20261214/` 和 `public_overlay/docs/HF_POST_FINAL.md`，这两份都没有被本轮修改。
4. **（可选）删除 beta。** 如果不再需要 beta，用户可以自行把 `~/Applications/OneVoice Beta.app` 移到废纸篓。本轮不会替用户删除任何文件。

## 两个版本可以同时安装
- 两个版本的 bundle ID 不同，可以同时安装，也可以同时运行。
- 但它们共用同一个本地 Spark 服务，也都遵守 `~/.local/share/spark-runtime/BUSY`。
