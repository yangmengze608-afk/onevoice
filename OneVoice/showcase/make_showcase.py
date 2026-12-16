"""Curated before/after examples for the demo. Selection rule (fixed before looking at V9 labels):
both blind judges rate Spark's product output usable (plus the automatic keyword check) AND the strong rule unusable. Every selected case is printed
next to the full-run totals; failures are listed too. Curated cases are NOT a random sample."""
import json, sys
from pathlib import Path
B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / 'v8_confirm')); import repair_v8 as m  # same automatic keyword check as the analysis
def load(run):
    rows = [json.loads(l) for l in open(run / 'rows.jsonl')]; key = json.load(open(run / 'judge_key.json'))
    J = {j: json.load(open(run / f'judge_labels_{j}.json'))['items'] for j in ('J1', 'J2')}
    out = []
    for r in rows:
        inv = {a: l for l, arms in key[r['id']].items() for a in arms}
        arm = 'S' if not r['guard'] else 'R'
        ok = lambda j, a: J[j][r['id']][inv[a]][:3] == [1, 1, 1]
        out.append(dict(r=r, s_ok=all(ok(j, arm) for j in J) and not r['guard'] and m.auto(r['case'], r['S']), r_ok=any(ok(j, 'R') for j in J),
                        s_unfaithful=[j for j in J if J[j][r['id']][inv[arm]][0] == 0]))
    return out
lines = ['# 精选演示案例（明确标注为“精选”，不是随机样本）', '',
         '- **选择规则**（在查看 V9 盲评标签之前定下）：两位 AI 盲评都判定“Spark 产品输出可直接使用”且通过与统计相同的自动关键词检查，并且至少一位判定“强规则输出不可用”。',
         '- **整体结果**：见 `../v8_confirm/RESULTS_V8.md` 与 `../v9_confirm/RESULTS_V9.md`；失败案例同样列在本文末尾。', '']
for name in ('v8_confirm/runs/20261214-133401', 'v9_confirm/runs/20261214-133637'):
    run = B / name
    if not (run / 'judge_labels_J2.json').exists(): continue
    data = load(run)
    sel = [d for d in data if d['s_ok'] and not d['r_ok']]
    lines += [f"## {name.split('/')[0].upper()}（全集 {len(data)} 例；符合精选规则 {len(sel)} 例）", '', '| id | 对方说 | 用户输入（之前） | 规则输出 | Spark 修复（之后，需用户确认） | Spark 秒 |', '|---|---|---|---|---|---:|']
    for d in sel:
        r = d['r']; lines.append(f"| {r['id']} | {'；'.join(r['case']['ctx']) or '—'} | {r['case']['input']} | {r['R']} | **{r['S']}** | {r['spark']['latency']} |")
    bad = [d for d in data if d['s_unfaithful'] or (not d['s_ok'] and d['r']['kind'] != '完整对照')]
    lines += ['', f'**同一批中的失败或不可用（共 {len(bad)} 例，全部列出）**', '', '| id | 输入 | Spark 原始输出 | 守卫 | 判不忠实的评审 |', '|---|---|---|---|---|']
    for d in bad:
        r = d['r']; lines.append(f"| {r['id']} | {r['case']['input']} | {r['S']} | {', '.join(r['guard']) or '通过'} | {', '.join(d['s_unfaithful']) or '—'} |")
    lines.append('')
Path('SHOWCASE.md').write_text('\n'.join(lines)); print('\n'.join(lines[:12]))
