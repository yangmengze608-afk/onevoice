"""Combine arm-blind judge labels with the key and automatic checks. usable = judge faithful & natural & understandable & auto_pass."""
import json, sys, collections, statistics
d = sys.argv[1]
rows = {json.loads(l)['id']: json.loads(l) for l in open(d + '/rows.jsonl')}
key = json.load(open(d + '/judge_key.json')); lab = json.load(open(d + '/' + (sys.argv[2] if len(sys.argv) > 2 else 'judge_labels.json')))['items']
per = {}; agg = collections.defaultdict(lambda: collections.Counter())
for cid, r in rows.items():
    L = lab[cid]; res = {}
    for letter, arms in key[cid].items():
        f, n, u = L[letter][:3]
        for a in arms:
            res[a] = dict(faithful=f, natural=n, understandable=u, auto=r['auto'][a]['auto_pass'],
                          usable=int(f and n and u and r['auto'][a]['auto_pass']), best=int(L.get('best') == letter))
    per[cid] = res
    dd = r['dir'][:2]; agg[dd]['n'] += 1
    for a in 'ARS':
        for k in ('faithful', 'natural', 'understandable', 'usable', 'best'): agg[dd][a + '_' + k] += res[a][k]
    agg[dd]['S_wins'] += int(res['S']['usable'] and not res['R']['usable'] and not res['A']['usable'])
    agg[dd]['S_loses'] += int(not res['S']['usable'] and (res['R']['usable'] or res['A']['usable']))
    agg[dd]['S_unfaithful'] += int(not res['S']['faithful'])
out = {}
for dd in sorted(agg):
    g = agg[dd]; n = g['n']
    out[dd] = {f'{a}_{k}': f"{g[a+'_'+k]}/{n}" for a in 'ARS' for k in ('usable', 'faithful', 'natural', 'understandable', 'best')}
    out[dd].update(S_only_usable=g['S_wins'], S_lost_where_baseline_usable=g['S_loses'], S_unfaithful=g['S_unfaithful'],
                   S_latency_p95=round(sorted(rows[c]['spark']['latency'] for c in rows if rows[c]['dir'][:2] == dd)[-1], 2))
    print(dd, '| usable A/R/S:', g['A_usable'], g['R_usable'], g['S_usable'], '| S faithful', g['S_faithful'], '| S-only wins', g['S_wins'], '| S losses', g['S_loses'], '| best A/R/S', g['A_best'], g['R_best'], g['S_best'])
json.dump(dict(per_case=per, by_direction=out), open(d + '/scores.json', 'w'), ensure_ascii=False, indent=1)
