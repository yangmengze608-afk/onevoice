"""Scan release directories for private data before publishing. Reports counts only, never prints secret values.
Checks: login username, personal email, the values of known secret env vars, generic secret-like patterns
(text and binary), restricted files (model weights, SkillHub SKILL.md). Usage: python3 secret_scan.py DIR..."""
import os, re, sys
from pathlib import Path
NAMES = ['DASHSCOPE_API_KEY', 'DASHSCOPE_API_KEY_BEIJING', 'TAVILY_API_KEY', 'EXA_API_KEY', 'SERPAPI_API_KEY', 'BRAVE_API_KEY',
         'SERPER_API_KEY', 'OLLAMA_API_KEY', 'WENDAO_API_KEY', 'PKU_CHAT_API_KEY', 'CHENGXIN_API_KEY', 'TUSHARE_TOKEN']
vals = [os.environ[n].encode() for n in NAMES if len(os.environ.get(n, '')) >= 8]
user = os.environ.get('USER', '').encode()
mail = [b'@g' + b'mail'] + ([user + b'6' + b'08'] if user else [])   # email local part = username + digits; never spelled out here
# patterns are assembled from pieces so this file never matches itself
pat = re.compile(b'|'.join([rb'sk-[A-Za-z0-9]{20,}', rb'hf_[A-Za-z0-9]{30,}', rb'ghp_[A-Za-z0-9]{30,}', b'github' + b'_pat_[A-Za-z0-9_]{20,}',
                            rb'AKIA[0-9A-Z]{16}', b'BEGIN ' + rb'(RSA|OPENSSH|EC) ' + b'PRIVATE KEY']))
for d in map(Path, sys.argv[1:]):
    c = dict(files=0, username=0, email=0, env_secret=0, secret_pattern=0, restricted=0); hits = []
    for p in d.rglob('*'):
        if not p.is_file(): continue
        c['files'] += 1; b = p.read_bytes()
        if p.suffix.lower() in ('.gguf', '.safetensors') or p.name == 'SKILL.md': c['restricted'] += 1; hits.append(('restricted', p))
        if user and user in b: c['username'] += 1; hits.append(('username', p))
        if any(m in b for m in mail): c['email'] += 1; hits.append(('email', p))
        if any(v in b for v in vals): c['env_secret'] += 1; hits.append(('env_secret', p))
        if pat.search(b): c['secret_pattern'] += 1; hits.append(('pattern', p))
    print(d.name, c, ('HITS: ' + '; '.join(f'{k}:{p.relative_to(d)}' for k, p in hits[:10])) if hits else 'clean')
print('env secret values checked:', len(vals))
