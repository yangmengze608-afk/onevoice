import json, sys, collections, statistics
rows = [json.loads(l) for l in open(sys.argv[1] + '/rows.jsonl')]
by = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    d = r['dir'][:2]
    for a in 'ARS': by[d][a] += r['auto'][a]['auto_pass']
    by[d]['n'] += 1
for d in sorted(by): print(d, 'n', by[d]['n'], ' auto_pass A/R/S:', by[d]['A'], by[d]['R'], by[d]['S'])
lat = sorted(r['spark']['latency'] for r in rows); print('spark p50 %.2f p95 %.2f' % (statistics.median(lat), lat[int(0.95 * (len(lat) - 1))]))
