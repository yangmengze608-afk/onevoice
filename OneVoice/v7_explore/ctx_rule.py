"""Strong deterministic baseline for context completion (written BEFORE the confirmatory set, Claude 2026-12-14).
1. Ordinal / position references ("第一个/第二个/前一个/后一个/前面那个/后面那个/最后一个") are mapped to the options
   listed in the partner's last line ("X和Y", "X还是Y", "X、Y、Z", "X或Y").
2. A short question made only of a question word ("几点/多少钱/在哪/哪个/多久/多晚/谁/什么时候") is attached to the
   topic of the partner's last statement (its first clause), e.g. "明天下午去看牙医，几点？".
3. Otherwise the input is spoken as typed (punctuation normalised)."""
import re
ORD = {'第一个': 0, '前一个': 0, '前面那个': 0, '前面的': 0, '第一': 0, '第二个': 1, '后一个': -1, '后面那个': -1, '后面的': -1, '最后一个': -1, '最后那个': -1, '第三个': 2}
QONLY = re.compile(r'^(几点|几号|多少钱|多少|在哪|在哪儿|哪个|哪一个|多久|多晚|谁|什么时候|怎么去|为什么)[？?]?$')
def options(line):
    line = re.sub(r'(你)?(想|要)?(吃|喝|选|买|用|穿|去)?(哪个|哪一个|哪样)[？?。]*$', '', line)
    m = re.search(r'([^，。？?：:]+?)(?:和|还是|或者|或|、)([^，。？?：:]+?)(?:(?:和|还是|或者|或|、)([^，。？?：:]+?))?(?:[，。？?]|两|都|$)', line)
    if not m: return []
    opts = [o for o in m.groups() if o]
    opts[0] = re.sub(r'^.*(有|是|买了|准备了|做了|剩)', '', opts[0])
    return [o.strip('的了 ') for o in opts]
def ctx_rule(ctx, text):
    t = text.strip()
    if ctx:
        last = ctx[-1]
        for k, i in ORD.items():
            if t.startswith(k):
                for line in reversed(ctx):
                    ops = options(line)
                    if len(ops) >= 2:
                        return ops[i] + '。'
        if QONLY.match(t):
            topic = re.split(r'[，,。？?！!]', ctx[0] if len(ctx) == 1 else ctx[-2] if QONLY.match(t) and '吗' in ctx[-1] and len(ctx) > 1 else ctx[-1])[0]
            return topic + '，' + t.rstrip('？?') + '？'
    q = bool(re.search(r'吗|呢|几|哪|什么|怎么|谁|多少|多晚', t))
    return re.sub(r'\s+', '，', t).rstrip('，。？?') + ('？' if q else '。')
if __name__ == '__main__':
    import json
    for c in json.load(open('dev_cases.json')):
        if c['dir'].startswith('D4'): print(c['id'], c['input'], '->', ctx_rule(c['ctx'], c['input']))
