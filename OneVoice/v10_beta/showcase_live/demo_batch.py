"""CURATED showcase, regenerated LIVE (2026-12-14): calls the installed OneVoice Beta bridge (real local Spark, frozen V9 prompt
+ guard2) for hand-picked daily, non-medical cases where Spark beat the rule in V8/V9, plus two known failures.
Not a random sample and not an evaluation; overall results are in v8_confirm / v9_confirm / v10_beta/sensitivity."""
import json, subprocess, sys, time
from pathlib import Path
BRIDGE = Path.home() / 'Applications/OneVoice Beta.app/Contents/Resources/bridge.py'
PY = '/Library/Frameworks/Python.framework/Versions/3.13/bin/python3'
CASES = [  # (source id in V8/V9, partner line, user input, group)
 ('v22', '', '超市 去 想 我 明天', 'fragment'), ('v09', '明天怎么安排？', '上午 理发 下午 休息', 'fragment'),
 ('v13', '你在看什么？', '相册 老照片 年轻时候', 'fragment'), ('w11', '你在找什么？', '遥控器 沙发 缝里', 'fragment'),
 ('w06', '', '帮我 打开 收音机 戏曲台', 'fragment'), ('v04', '', '孙子 生日 礼物 还没买', 'fragment'),
 ('w16', '', '报纸 今天的 没送来', 'fragment'), ('w14', '', '窗帘 拉上 太阳 晃眼', 'fragment'),
 ('v20', '', '请帮我拿一下遥空器', 'typo'), ('v24', '', '帮我把被子盖号', 'typo'), ('v25', '', '我想给女儿打电化', 'typo'),
 ('v19', '', '我想吃西瓜 太热了 今天天汽', 'typo'), ('w20', '', '请帮我倒杯开谁', 'typo'),
 ('w04', '鞋怎么了？', '拖鞋 湿了 换一双', 'known_failure'), ('v17', '这件衣服怎么样？', '颜色 喜欢 大了 一号', 'known_failure'),
]
out = Path(sys.argv[1]); assert not out.exists()
with out.open('x') as f:
    for sid, ctx, inp, grp in CASES:
        t = time.perf_counter()
        r = subprocess.run([PY, '-IB', str(BRIDGE)], input=json.dumps(dict(input=inp, ctx=[ctx] if ctx else [])), text=True, capture_output=True)
        row = dict(source_id=sid, group=grp, ctx=ctx, input=inp, wall=round(time.perf_counter() - t, 3), at=time.strftime('%Y-%m-%dT%H:%M:%S%z'), **json.loads(r.stdout))
        print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
        print(sid, inp, '→', row.get('text'), row.get('guard'), row.get('wall'))
