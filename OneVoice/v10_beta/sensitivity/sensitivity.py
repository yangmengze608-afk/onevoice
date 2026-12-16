"""POST-HOC sensitivity analysis (2026-12-14, Claude). NOT pre-registered, NOT a product measurement.
Re-reads frozen V8/V9 rows + J1/J2 labels (read-only) and replays different cut-off rules on recorded times.
Rule under cut-off T: if time > T the product would fall back to the deterministic rule (R); else Sfinal (S if guard passed else R).
'wall' = harness wall time around the Spark call (rows['wall']); 'latency' = spark_api streaming latency (rows['spark']['latency'])."""
import json, math, statistics, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
RUNS = {'V8': ROOT / 'v8_confirm/runs/20261214-133401', 'V9': ROOT / 'v9_confirm/runs/20261214-133637'}
sys.path.insert(0, str(ROOT / 'v9_confirm'))
import repair_v8 as m
def binom(k, n):
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n)
def pct(xs, q): xs = sorted(xs); return xs[math.ceil(q * len(xs)) - 1]
out = {}
for V, run in RUNS.items():
    rows = [json.loads(l) for l in open(run / 'rows.jsonl')]; key = json.load(open(run / 'judge_key.json'))
    out[V] = {'n': len(rows)}
    for field in ('wall', 'latency'):
        t = {r['id']: (r.get('wall') if field == 'wall' else r['spark']['latency']) for r in rows}
        out[V][f'count_over_3s_{field}'] = sorted(i for i, x in t.items() if x is not None and x > 3)
        out[V][f'count_ge_3s_{field}'] = len([x for x in t.values() if x is not None and x >= 3])
    for J in ('J1', 'J2'):
        L = json.load(open(run / f'judge_labels_{J}.json'))['items']
        def lab(r, arm):
            inv = {a: l for l, arms in key[r['id']].items() for a in arms}
            f, n, u = L[r['id']][inv[arm]][:3]
            return dict(f=f, ok=int(f and n and u and m.auto(r['case'], r[arm])))
        res = {}
        for name, T in (('cut3', 3), ('cut5', 5), ('cut10', 10), ('none', None)):
            for field in ('wall',):
                main = [r for r in rows if r['kind'] != '完整对照']
                use = disc = unf = fb_t = fb_g = 0; waits = []; b = c = 0; ctrl = 0
                for r in rows:
                    tt = r['wall']; late = T is not None and tt > T
                    arm = 'R' if (late or r['guard']) else 'S'
                    fb_t += late; fb_g += (not late and bool(r['guard']))
                    if late and not r['guard'] and lab(r, 'S')['ok']: disc += 1
                    L_ = lab(r, arm); unf += 1 - L_['f']
                    waits.append(min(tt, T) if T else tt)
                    if r['kind'] == '完整对照': ctrl += L_['ok']; continue
                    use += L_['ok']; rk = lab(r, 'R')['ok']; b += L_['ok'] and not rk; c += rk and not L_['ok']
                res[name] = dict(usable_main=f'{use}/30', R_usable_main=f"{sum(lab(r,'R')['ok'] for r in main)}/30",
                                 controls=f'{ctrl}/6', valid_results_discarded_by_timeout=disc,
                                 unfaithful_final=f'{unf}/36', fallback_timeout=fb_t, fallback_guard=fb_g,
                                 fallback_total=f'{fb_t+fb_g}/36', wait_p50=round(statistics.median(waits), 2),
                                 wait_p95=round(pct(waits, .95), 2), wait_max=round(max(waits), 2),
                                 mcnemar=dict(Sfinal_only=b, R_only=c, p=round(binom(min(b, c), b + c), 6)))
        out[V][J] = res
json.dump(out, open(Path(__file__).parent / 'sensitivity.json', 'w'), ensure_ascii=False, indent=1)
for V in out:
    print(V, 'over3 wall', out[V]['count_over_3s_wall'], 'over3 latency', out[V]['count_over_3s_latency'])
    for J in ('J1', 'J2'):
        for k, v in out[V][J].items(): print(' ', V, J, k, v)
