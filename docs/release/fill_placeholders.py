"""Fill {{PLACEHOLDERS}} into COPIES of the release texts. Never edits the originals.
Usage: python3 fill_placeholders.py values.json OUT_DIR [--repo STAGED_REPO_DIR] [--registration]
Derived: CODE_URL = https://github.com/<owner>/<repo>
         MEDIA_BASE = https://raw.githubusercontent.com/<owner>/<repo>/<tag>/media   (pinned to the release tag)
         VIDEO_URL = https://github.com/<owner>/<repo>/releases/download/<tag>/OneVoice_2.3beta_demo_v3.mp4"""
import json, re, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
v = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); assert not out.exists(), f'{out} exists'
# HF_DISCUSSION_URL exists only after the HF post is published. Anything that is not a real discussion URL
# (e.g. the template's "(fill after posting …)" note) is dropped, so {{HF_DISCUSSION_URL}} stays visibly unfilled.
if not re.fullmatch(r'https://huggingface\.co/XHToken/Spark-X2\.6-4B-GGUF/discussions/\d+', v.get('HF_DISCUSSION_URL', '').strip()):
    v.pop('HF_DISCUSSION_URL', None)
for k in ('YOUR_NAME', 'YOUR_PROFILE_URL', 'GITHUB_OWNER', 'GITHUB_REPO', 'RELEASE_TAG'):
    assert v.get(k) and '...' not in v[k], f'missing value: {k}'
assert v['YOUR_PROFILE_URL'].startswith('https://'), 'profile URL must be https'
o, r, t = v['GITHUB_OWNER'], v['GITHUB_REPO'], v['RELEASE_TAG']
v.update(CODE_URL=f'https://github.com/{o}/{r}', MEDIA_BASE=f'https://raw.githubusercontent.com/{o}/{r}/{t}/media',
         VIDEO_URL=f'https://github.com/{o}/{r}/releases/download/{t}/OneVoice_2.3beta_demo_v3.mp4')
def fill(text, allow_missing=()):
    text = re.sub(r'\{\{(\w+)\}\}', lambda m: v.get(m.group(1), m.group(0)), text)
    left = set(re.findall(r'\{\{(\w+)\}\}', text)) - set(allow_missing)
    assert not left, f'unfilled: {left}'
    return text
out.mkdir(parents=True)
post = (HERE.parent / 'HF_POST_23.md').read_text()
post = re.sub(r'\A<!--.*?-->\s*', '', post, flags=re.S)   # drop the internal publishing note
(out / 'HF_POST_filled.md').write_text(fill(post))
(out / 'HF_TITLE.txt').write_text('[HER Hack-Astron #9] [Spark × SkillHub] OneVoice 2.3 beta — Type less, express more: on-device Spark suggests full sentences from fragments and typos, the user decides\n')
if '--registration' in sys.argv:
    assert 'HF_DISCUSSION_URL' in v, 'post on HF first, then set HF_DISCUSSION_URL to https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF/discussions/<n>'
    reg = (HERE.parent / 'GITHUB_REGISTRATION_23.md').read_text()
    body = reg.split('---', 1)[1].strip()
    (out / 'GITHUB_35_REPLY_filled.md').write_text(fill(body))
if '--repo' in sys.argv:
    src = Path(sys.argv[sys.argv.index('--repo') + 1]); dst = out / src.name
    shutil.copytree(src, dst)
    for p in [*dst.rglob('*.md'), dst / 'LICENSE']:
        txt = p.read_text()
        if '{{' in txt:
            p.write_text(fill(re.sub(r'\A<!--.*?-->\s*', '', txt, flags=re.S) if p.name == 'HF_POST_23.md' else txt,
                              allow_missing=('HF_DISCUSSION_URL',)))
print('filled ->', out)
