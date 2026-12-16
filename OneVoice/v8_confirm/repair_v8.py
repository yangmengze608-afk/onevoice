"""V8 confirmatory: 'repair incomplete input' (fragments, typos, word order). Frozen before the run. Claude, 2026-12-14.
Arms: A raw text as typed; R strong deterministic rule (split on spaces, join with '，', question-aware end punctuation);
S local Spark with prompt p4 (prompt_repair_p4.txt, chosen on the V7 dev set); S* = product output = S if the deterministic guard passes, else R."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'OneVoiceMac/Release22/resources'))
import spark_api as api
SYSTEM = (Path(__file__).parent / 'prompt_repair_p4.txt').read_text()
QWORDS = re.compile(r'吗|呢|几|哪|什么|怎么|谁|多少|多晚|能不能|可不可以')

def raw(c): return c['input']
def rule(c):
    s = c['input']; parts = [p for p in re.split(r'\s+', s.strip()) if p]
    return '，'.join(parts).rstrip('，,。.!！?？ ') + ('？' if QWORDS.search(s) else '。')

def spark(c):
    user = json.dumps({'对话': c['ctx'], '用户输入': c['input']}, ensure_ascii=False)
    r = api.SparkAPI().generate([{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': user}], 100)
    return dict(text=r['raw'].strip().split('\n')[0].strip().strip('“”"'), raw=r['raw'], latency=r['latency_s'], ttft=r['ttft_s'],
                finish=r['finish_reason'], reasoning=bool(r['reasoning']))

NUM = re.compile(r'[0-9]+|[一二两三四五六七八九十百半]+(?=[个点片盒斤杯碗次天号岁分块元]|$)')
NEG = re.compile(r'不|没|别|未|勿|无')
KEEP = re.compile(r'(陪|帮|给|扶|叫|让|带|送|告诉|提醒)我')
def guard(inp, out):
    reasons = []
    if not out or len(out) > len(inp) * 2.5 + 12: reasons.append('length')
    for n in NUM.findall(inp):
        if n not in out: reasons.append('number:' + n)
    if len(NEG.findall(out)) < len(NEG.findall(inp)): reasons.append('negation')
    for k in KEEP.findall(inp):
        if k + '我' not in out: reasons.append('direction:' + k + '我')
    return reasons

def auto(c, text):
    ok = all(any(a in text for a in m.split('|')) for m in c.get('must', []))
    bad = any(x in text for x in c.get('must_not', []))
    return ok and not bad
