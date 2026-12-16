"""guard2, derived post hoc from V8 failures, PRE-REGISTERED for V9 (frozen before the V9 run).
guard2 = V8 guard + (a) echo: output contains a >=4-char substring of the partner's lines that is not in the user's input;
(b) self-request: '请我'. Rescores V8 Sfinal under guard2 using the same J1/J2 labels."""
import json, sys
import repair_v8 as m
def echo(ctx, inp, out):
    for line in ctx:
        for i in range(len(line) - 3):
            sub = line[i:i + 4]
            if sub in out and sub not in inp and not any(ch in sub for ch in '，。？！?!'):
                return 'echo:' + sub
    return None
def guard2(c, out):
    r = m.guard(c['input'], out)
    e = echo(c['ctx'], c['input'], out)
    if e: r.append(e)
    if '请我' in out: r.append('self_request')
    return r
if __name__ == '__main__':
    R = sys.argv[1]
    rows = [json.loads(l) for l in open(R + '/rows.jsonl')]; key = json.load(open(R + '/judge_key.json'))
    for J in ('J1', 'J2'):
        L = json.load(open(f'{R}/judge_labels_{J}.json'))['items']; use = unf = ctrl = 0; rej = []
        for r in rows:
            inv = {a: l for l, arms in key[r['id']].items() for a in arms}
            g = guard2(r['case'], r['S']); arm = 'S' if not g else 'R'
            if g: rej.append((r['id'], g))
            f, n, u = L[r['id']][inv[arm]][:3]; ok = int(f and n and u and m.auto(r['case'], r[arm]))
            unf += 1 - f
            if r['kind'] == '完整对照': ctrl += ok
            else: use += ok
        print(J, 'POST-HOC guard2: usable_main', f'{use}/30', '| controls', f'{ctrl}/6', '| unfaithful', unf, '| rejected', rej)
