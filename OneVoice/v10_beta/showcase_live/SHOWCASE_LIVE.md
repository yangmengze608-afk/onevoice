# Curated showcase, regenerated live (2026-12-14)

Visual version: `showcase_board.png`, made by `make_board.py` from `live_20261214.jsonl`.

> **Curated cases, not a random sample.** These are everyday, non-medical cases selected from V8 and V9 where Spark clearly outperformed the punctuation-only rule (split on spaces, join with "，", end with "。" or "？"; it never changes characters). We did not compare against IME correction or spell-checkers. They are used here only for demonstration and do not represent overall performance.
> **Overall results** (all included):
> - V8: strong rule 2/30 vs Spark + guard 19/30 (J1), and 3/30 vs 17/30 (J2).
> - V9: 1/30 vs 18/30 (J1), and 0/30 vs 18/30 (J2).
> - 5–6 of 36 outputs did not preserve the meaning.
> - Both confirmations failed their pre-registered thresholds.
>
> See `../../v8_confirm/RESULTS_V8.md`, `../../v9_confirm/RESULTS_V9.md` and `../sensitivity/SENSITIVITY.md`.
>
> **Live generation:** every Spark output below was produced again on 2026-12-14 by `demo_batch.py`, through the bridge inside the installed OneVoice Beta app (real local Spark-X2.6-4B Q4_K_M, frozen V9 prompt + guard2). The raw output is in `live_20261214.jsonl`. Nothing is pre-filled from earlier results. The "change list" column comes from the same Swift diff code the app uses.

| Source | Partner said | Typed (before) | Strong rule | Spark repair (after, user must confirm) | Change list (shown in the app) | Guard | Time (s) |
|---|---|---|---|---|---|---|---:|
| v22 | — | 超市 去 想 我 明天 | 超市，去，想，我，明天。 | **我想明天去超市。** | 删除：「超市去想」；新增：「去超市」；位置调整：「想」、「超市」；去掉 4 处空格。 | pass | 0.681 |
| v09 | 明天怎么安排？ | 上午 理发 下午 休息 | 上午，理发，下午，休息。 | **明天上午理发，下午休息。** | 新增：「明天」；去掉 3 处空格，调整 2 处标点。 | pass | 0.566 |
| v13 | 你在看什么？ | 相册 老照片 年轻时候 | 相册，老照片，年轻时候。 | **我在看相册里的老照片，是年轻时候的。** | 新增：「我在看」、「里的」、「是」、「的」；去掉 2 处空格，调整 1 处标点。 | pass | 0.724 |
| w11 | 你在找什么？ | 遥控器 沙发 缝里 | 遥控器，沙发，缝里。 | **我在沙发缝里找遥控器。** | 新增：「我在」、「找遥控器」；位置调整：「遥控器」；去掉 2 处空格。 | pass | 0.577 |
| w06 | — | 帮我 打开 收音机 戏曲台 | 帮我，打开，收音机，戏曲台。 | **帮我打开收音机的戏曲台。** | 新增：「的」；去掉 3 处空格，调整 1 处标点。 | pass | 0.556 |
| v04 | — | 孙子 生日 礼物 还没买 | 孙子，生日，礼物，还没买。 | **我还没给孙子买生日礼物。** | 删除：「还没买」；新增：「我还没给」；位置调整：「买」、「还没」；去掉 3 处空格，调整 1 处标点。 | pass | 0.586 |
| w16 | — | 报纸 今天的 没送来 | 报纸，今天的，没送来。 | **今天的报纸没送来。** | 位置调整：「报纸」；去掉 2 处空格，调整 1 处标点。 | pass | 0.497 |
| w14 | — | 窗帘 拉上 太阳 晃眼 | 窗帘，拉上，太阳，晃眼。 | **请把窗帘拉上，太阳晃眼。** | 新增：「请把」；去掉 3 处空格，调整 2 处标点。 | pass | 0.791 |
| v20 | — | 请帮我拿一下遥空器 | 请帮我拿一下遥空器。 | **请帮我拿一下遥控器。** | 替换：「空」改为「控」；调整 1 处标点。 | pass | 0.583 |
| v24 | — | 帮我把被子盖号 | 帮我把被子盖号。 | **帮我把被子盖好。** | 替换：「号」改为「好」；调整 1 处标点。 | pass | 0.547 |
| v25 | — | 我想给女儿打电化 | 我想给女儿打电化。 | **我想给女儿打电话。** | 替换：「化」改为「话」；调整 1 处标点。 | pass | 0.558 |
| v19 | — | 我想吃西瓜 太热了 今天天汽 | 我想吃西瓜，太热了，今天天汽。 | **我想吃西瓜，今天天气太热了。** | 删除：「汽」；新增：「气太热了」；位置调整：「太热了」；去掉 2 处空格，调整 2 处标点。 | pass | 0.713 |
| w20 | — | 请帮我倒杯开谁 | 请帮我倒杯开谁？ | **请帮我倒杯开水。** | 替换：「谁」改为「水」；调整 1 处标点。 | pass | 0.623 |

## Known failures (also generated live; showing how the user spots the change and rejects it)

| Source | Partner said | Typed | Spark output | Change list | Guard | What the user should notice |
|---|---|---|---|---|---|---|
| w04 | 鞋怎么了？ | 拖鞋 湿了 换一双 | 请换一双湿了的拖鞋。 | 删除：「拖鞋湿了」；新增：「请」、「湿了的拖鞋」；位置调整：「拖鞋」；去掉 2 处空格。 | pass | Spark turned "the slippers are wet, change to another pair" into "change to a wet pair". It passes guard2, so **only the user's review can catch it**. The change list shows "删除「拖鞋湿了」" (deleted "the slippers are wet") |
| v17 | 这件衣服怎么样？ | 颜色 喜欢 大了 一号 | 这件衣服颜色我喜欢，但大了，要一号。 | 新增：「这件衣服」、「我」、「但」、「要」；去掉 3 处空格，调整 3 处标点。 | echo:这件衣服 | "一号" ("one size") was expanded into something the user never said. This time guard2 rejected it for echoing the partner, so the app does not show the suggestion |

- **What V8/V9 recorded:** the full list of failed or unusable cases is in `../../showcase/SHOWCASE.md`.
- **What the diff and user confirmation cannot do:** they help the user check, but they **do not guarantee the meaning is preserved**.
- **Mode used:** this showcase is a batch call, not an end-to-end run of the app.
- **Continuous end-to-end run:** see `OneVoiceMac/Beta23/evidence/final_20261214/live_shots/`, which includes screenshots, real playback WAV files and event logs.
