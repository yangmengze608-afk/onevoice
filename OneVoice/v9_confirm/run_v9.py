import json, datetime, hashlib, random, time
from pathlib import Path
import repair_v8 as m, guard2 as G
cases = json.load(open('cases_v9.json'))
out = Path('runs') / datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); out.mkdir(parents=True)
rows = []
with open(out / 'rows.jsonl', 'w') as f:
    for c in cases:
        t0 = time.perf_counter(); s = m.spark(c); wall = round(time.perf_counter() - t0, 3)
        g = G.guard2(c, s['text']); final = s['text'] if not g else m.rule(c)
        row = dict(id=c['id'], kind=c['kind'], case=c, A=m.raw(c), R=m.rule(c), S=s['text'], Sfinal=final, guard=g, spark=s, wall=wall)
        f.write(json.dumps(row, ensure_ascii=False) + '\n'); rows.append(row)
        print(c['id'], c['input'], '->', s['text'], g or '', f"{s['latency']}s", flush=True)
# arm-blind judge packet: A, R, S (raw Spark; S* is derived from S/R so needs no separate label)
rnd = random.Random(9); items = []; key = {}
for r in rows:
    texts = {}
    for arm in ('A', 'R', 'S'): texts.setdefault(r[arm], []).append(arm)
    cands = list(texts.items()); rnd.shuffle(cands)
    items.append(dict(id=r['id'], conversation=r['case']['ctx'], user_typed=r['case']['input'], candidates={'甲乙丙'[i]: t for i, (t, _) in enumerate(cands)}))
    key[r['id']] = {'甲乙丙'[i]: a for i, (_, a) in enumerate(cands)}
(out / 'judge_packet.json').write_text(json.dumps(items, ensure_ascii=False, indent=1))
(out / 'judge_key.json').write_text(json.dumps(key, ensure_ascii=False, indent=1))
print(out)
