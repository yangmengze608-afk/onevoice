"""Figures for the 2.3.0-beta submission. Data read from frozen V8/V9 analyses and the post-hoc sensitivity json."""
import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
R = Path(__file__).resolve().parents[2]
plt.rcParams.update({'font.family': ['Hiragino Sans GB', 'Arial Unicode MS'], 'axes.edgecolor': '#999999',
    'axes.labelcolor': '#191919', 'xtick.color': '#666666', 'ytick.color': '#666666', 'font.size': 11})
C = ['#257de0', '#f47230', '#00b894']
sens = json.load(open(R / 'v10_beta/sensitivity/sensitivity.json'))
a8 = json.load(open(R / 'v8_confirm/runs/20261214-133401/analysis_v8.json'))
a9 = json.load(open(R / 'v9_confirm/runs/20261214-133637/analysis_v9.json'))
n = lambda s: int(s.split('/')[0])
groups, data = [], []
for V, A in (('V8', a8), ('V9', a9)):
    for J in ('J1', 'J2'):
        rule, spark = n(A[J]['R']['usable_main']), n(A[J]['Sfinal']['usable_main'])
        s = sens[V][J]; assert n(s['none']['usable_main']) == spark and n(s['none']['R_usable_main']) == rule
        groups.append(f'{V} · AI judge {J}\n{V} · AI评审{J[-1]}'); data.append([rule, n(s['cut3']['usable_main']), spark])
fig, ax = plt.subplots(figsize=(8.6, 4.6))
series = ['Strong rule 强规则', 'Spark+guard, 3 s cut (post hoc) 加3秒截止（事后）', 'Spark+guard, no cut Spark+守卫']
w = 0.8 / 3
for j, (name, col) in enumerate(zip(series, C)):
    xs = [i + (j - 1) * w for i in range(len(groups))]
    ax.bar(xs, [d[j] for d in data], w - 0.04, color=col, label=name)
    for x, v in zip(xs, [d[j] for d in data]):
        ax.text(x, v + 0.4, str(v), ha='center', va='bottom', fontsize=10, color='#191919')
ax.set_xticks(range(len(groups)), groups); ax.set_ylim(0, 32); ax.set_ylabel('Usable sentences (of 30)  可直接使用（共30）')
for s_ in ('top', 'right'): ax.spines[s_].set_visible(False)
ax.yaxis.grid(True, color='#eeeeee', lw=1); ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=1, loc='upper left', fontsize=9.5)
ax.set_title('Repairing fragmented / mistyped input: two frozen sets of 30 AI-authored cases, independently blind-rated by two AI judges\n'
             '残缺输入修复：两批各30个AI编写案例，由两位AI评审独立盲评；两批均未通过预设门槛（不忠实5–6/36）', fontsize=10.5, color='#191919')
fig.tight_layout(); fig.savefig('fig_repair_v8_v9.png', dpi=200); plt.close(fig)
print(groups, data)
