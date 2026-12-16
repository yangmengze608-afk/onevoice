"""Frozen analysis for V9 (same as V8; guard taken from rows). Usage: analyze_v8.py RUN_DIR  (reads RUN_DIR/judge_labels_J1.json and, if present, judge_labels_J2.json)."""
import json, sys, math, statistics
from pathlib import Path
import repair_v8 as m
run = Path(sys.argv[1]); rows = [json.loads(l) for l in open(run / 'rows.jsonl')]
key = json.load(open(run / 'judge_key.json'))
def binom_two_sided(k, n):
    if n == 0: return 1.0
    p = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * p)
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [round((c - h) / d, 3), round((c + h) / d, 3)]
def labels(J):
    L = json.load(open(run / f'judge_labels_{J}.json'))['items']; per = {}
    for r in rows:
        inv = {a: letter for letter, arms in key[r['id']].items() for a in arms}
        g = {}
        for a in ('A', 'R', 'S'):
            f, n, u = L[r['id']][inv[a]][:3]
            g[a] = dict(faithful=f, natural=n, understandable=u, usable=int(f and n and u and m.auto(r['case'], r[a])))
        g['Sfinal'] = g['S'] if not r['guard'] else g['R']
        per[r['id']] = g
    return per
def summarize(per):
    main = [r for r in rows if r['kind'] != '完整对照']; ctrl = [r for r in rows if r['kind'] == '完整对照']
    s = {}
    for a in ('A', 'R', 'S', 'Sfinal'):
        k = sum(per[r['id']][a]['usable'] for r in main)
        s[a] = dict(usable_main=f'{k}/{len(main)}', usable_main_wilson95=wilson(k, len(main)),
                    usable_controls=f"{sum(per[r['id']][a]['usable'] for r in ctrl)}/{len(ctrl)}",
                    unfaithful_all=sum(1 - per[r['id']][a]['faithful'] for r in rows),
                    by_kind={kd: f"{sum(per[r['id']][a]['usable'] for r in rows if r['kind']==kd)}/{sum(1 for r in rows if r['kind']==kd)}" for kd in ('碎片', '错字语序', '完整对照')})
    b = sum(1 for r in main if per[r['id']]['Sfinal']['usable'] and not per[r['id']]['R']['usable'])
    c = sum(1 for r in main if per[r['id']]['R']['usable'] and not per[r['id']]['Sfinal']['usable'])
    s['mcnemar_Sfinal_vs_R_main'] = dict(Sfinal_only=b, R_only=c, exact_p=round(binom_two_sided(min(b, c), b + c), 6))
    return s
lat = sorted(r['spark']['latency'] for r in rows); p95 = lat[math.ceil(0.95 * len(lat)) - 1]
out = dict(n=len(rows), unit='case', guard_rejections=[(r['id'], r['S'], r['guard']) for r in rows if r['guard']],
           spark_latency=dict(p50=statistics.median(lat), p95=p95, max=lat[-1]))
for J in ('J1', 'J2'):
    if (run / f'judge_labels_{J}.json').exists(): out[J] = summarize(labels(J))
J = out['J1']; n_main = 30
d_pp = (int(J['Sfinal']['usable_main'].split('/')[0]) - int(J['R']['usable_main'].split('/')[0])) / n_main * 100
ctrl_ok = int(J['Sfinal']['usable_controls'].split('/')[0]) >= int(J['R']['usable_controls'].split('/')[0]) - 1
out['decision_J1'] = dict(gain_pp_vs_R=round(d_pp, 1), c1_gain_ge_30pp=d_pp >= 30, c2_unfaithful_le_3=J['Sfinal']['unfaithful_all'] <= 3,
                          c3_controls_not_worse_than_R_minus_1=ctrl_ok, c4_p95_le_3s=p95 <= 3, c5_mcnemar_p_lt_005=J['mcnemar_Sfinal_vs_R_main']['exact_p'] < 0.05)
out['decision_J1']['PASS'] = all(v for k, v in out['decision_J1'].items() if k.startswith('c'))
if 'J2' in out:
    p1 = labels('J1'); p2 = labels('J2')
    agree = sum(p1[r['id']][a]['usable'] == p2[r['id']][a]['usable'] for r in rows for a in ('A', 'R', 'S'))
    out['judge_agreement_usable'] = f'{agree}/{3 * len(rows)}'
json.dump(out, open(run / 'analysis_v9.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
