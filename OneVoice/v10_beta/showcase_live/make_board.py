"""Visual board of the 13 CURATED live-regenerated cases (live_20261214.jsonl). Curated, not a random sample."""
import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path
H = Path(__file__).parent
plt.rcParams['font.family'] = ['Hiragino Sans GB', 'Arial Unicode MS']
rows = [json.loads(l) for l in open(H / 'live_20261214.jsonl')]
ok = [r for r in rows if r['group'] != 'known_failure' and not r['guard']]
assert len(ok) == 13
order = ['v22', 'v13', 'w11', 'v04', 'v09', 'w14', 'w06', 'w16', 'w20', 'v25', 'v24', 'v20', 'v19']
ok.sort(key=lambda r: order.index(r['source_id']))
C_RULE, C_SPARK, INK, MUTED = '#257de0', '#00b894', '#191919', '#666666'
n = len(ok); rh = 0.62
fig = plt.figure(figsize=(13, 2.8 + n * rh)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
W, Ht = 13, 2.8 + n * rh; ax.set_xlim(0, W); ax.set_ylim(0, Ht)
ax.text(0.4, Ht - 0.45, 'OneVoice 2.3 beta · 少打字，说完整  Type less. Express more.', fontsize=17, weight='bold', color=INK, va='center')
ax.text(0.4, Ht - 0.9, '精选案例（不是随机样本）· 本机 Spark-X2.6-4B 实时生成，2026-12-14 · 用户核对确认后才朗读  |  Curated cases, generated live on-device; the user confirms before anything is spoken',
        fontsize=9.5, color=MUTED, va='center')
cols = [(0.4, '用户输入 Typed'), (3.55, '规则：按空格加逗号/句号 Rule'), (7.0, 'Spark 修复建议 Spark suggestion'), (12.15, '秒 s')]
y0 = Ht - 1.45
for x, t in cols: ax.text(x, y0, t, fontsize=10.5, weight='bold', color=INK, va='center')
for i, r in enumerate(ok):
    y = y0 - (i + 1) * rh
    if i % 2 == 0: ax.add_patch(FancyBboxPatch((0.25, y - rh / 2 + 0.04), W - 0.5, rh - 0.08, boxstyle='round,pad=0,rounding_size=0.08', fc='#f5f5f5', ec='none'))
    tag = '错字' if r['group'] == 'typo' else '碎片'
    ax.text(0.4, y, r['input'], fontsize=12, color=INK, va='center')
    ax.text(3.15, y, tag, fontsize=8, color=MUTED, va='center')
    ax.text(3.55, y, r['rule'], fontsize=11, color=C_RULE, va='center')
    ax.text(7.0, y, r['text'], fontsize=12.5, color=INK, weight='bold', va='center')
    ax.add_patch(FancyBboxPatch((6.85, y - 0.17), 0.06, 0.34, boxstyle='square,pad=0', fc=C_SPARK, ec='none'))
    ax.text(12.15, y, f"{r['wall']:.2f}", fontsize=10, color=MUTED, va='center')
foot = ('整体结果（全部保留）：两批各30例 AI 编写案例，由两位 AI 评审独立盲评；强规则 0–3/30 → Spark+守卫 17–19/30 可用；约每6句有1句改变原意，两批均未通过预设门槛。'
        '\nOverall (two frozen sets of AI-authored cases, independently blind-rated by two AI judges): rule 0–3/30 vs Spark+guard 17–19/30 usable; ~1 in 6 changed meaning; both sets missed pre-registered bars.')
ax.text(0.4, 0.42, foot, fontsize=8.6, color=MUTED, va='center')
fig.savefig(H / 'showcase_board.png', dpi=170); print('ok')
