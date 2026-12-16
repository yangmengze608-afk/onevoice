"""OneVoice 2.3.0-beta bridge: experimental 'AI 帮我整理' (repair incomplete input).
Reuses the V9-frozen prompt (prompt_repair_p4.txt), repair_v8.py and guard2.py byte-for-byte (sha256 checked below).
Partner context is understanding-only; the user's input is never overwritten here. Output is a suggestion the user must review."""
import hashlib, json, os, signal, sys
from pathlib import Path
import urllib.request as http
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
FROZEN = {  # from OneVoice/v9_confirm/FREEZE_V9.txt
    'prompt_repair_p4.txt': '3a5ba503358f4c846bcd44a590fef9d0d10c972451fd85db472e28cb990e7d02',
    'repair_v8.py': '31edce67c9bb215b6e47f576365d0804cced1011e15bf930d46b58ec5ebeac4b',
    'guard2.py': 'c22bcb0052bb30c45cd762fa0882fbdc76eaa23912e2dad7d01fd0a2d1b4cddd',
}
HARD_LIMIT_S = 11  # app stops waiting at 10 s; this is only a backstop so no orphan process survives


class Local(http.HTTPRedirectHandler):
    def redirect_request(self, *args): return None


def frozen_ok():
    return all(hashlib.sha256((HERE / f).read_bytes()).hexdigest() == h for f, h in FROZEN.items())


def process(x):
    if x.get('fault') == 'exception': raise RuntimeError('injected test fault')
    port = int(x.get('port') or 8090)
    if not 1024 <= port <= 65535: return dict(error='offline')
    os.environ['SPARK_BASE_URL'] = f'http://127.0.0.1:{port}/v1'  # read by spark_api at import time
    import spark_api as api
    if (Path.home() / '.local/share/spark-runtime/BUSY').exists(): return dict(error='busy')
    with http.urlopen(api.BASE + '/models', timeout=2) as resp:
        if not any(m['id'] == api.MODEL_ALIAS for m in json.load(resp)['data']): return dict(error='model')
    if x.get('probe'): return {}
    if not frozen_ok(): return dict(error='integrity')
    text = (x.get('input') or '').strip()
    if not text or len(text) > 200 or any(c in text for c in '\r\x00'): return dict(error='input')
    import repair_v8 as m, guard2 as g
    case = dict(input=text, ctx=[c for c in x.get('ctx', []) if c][:3])
    s = m.spark(case)  # identical call path to the V8/V9 runs: temperature 0, top_k 1, seed 724, max 100 tokens
    reasons = g.guard2(case, s['text'])
    if s['reasoning'] or s['finish'] not in ('stop',): reasons.append('finish:' + str(s['finish']))
    out = dict(raw=s['raw'], text=s['text'], latency=s['latency'], ttft=s['ttft'], prompt='repair-p4', guard=reasons,
               rule=m.rule(case))
    if reasons: return dict(out, error='guard')
    return dict(out, phrases=[s['text']])


if __name__ == '__main__':
    http.install_opener(http.build_opener(http.ProxyHandler({}), Local()))
    signal.alarm(HARD_LIMIT_S)
    try: print(json.dumps(process(json.load(sys.stdin)), ensure_ascii=False))
    except Exception: print(json.dumps(dict(error='offline')))
