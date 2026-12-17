"""Static checks for OneVoice 2.3.0-beta: frozen V9 files unchanged, identity separate from stable 2.2.0,
installed app matches a fresh build of this source. Usage: python3 -B tests/verify.py [APP_PATH]"""
import hashlib, plistlib, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
FROZEN = {'prompt_repair_p4.txt': '3a5ba503358f4c846bcd44a590fef9d0d10c972451fd85db472e28cb990e7d02',
          'repair_v8.py': '31edce67c9bb215b6e47f576365d0804cced1011e15bf930d46b58ec5ebeac4b',
          'guard2.py': 'c22bcb0052bb30c45cd762fa0882fbdc76eaa23912e2dad7d01fd0a2d1b4cddd'}
for f, h in FROZEN.items():
    assert sha(H / 'resources' / f) == h, f
print('PASS frozen V9 prompt / repair_v8 / guard2 byte-identical to FREEZE_V9.txt')
info = plistlib.loads((H / 'Info.plist').read_bytes())
assert info['CFBundleIdentifier'] == 'local.onevoice.beta' and info['CFBundleExecutable'] == 'OneVoiceBeta'
assert info['CFBundleIdentifier'] != 'local.onevoice.product'
assert 'Library/Logs/OneVoiceBeta' in (H / 'Core.swift').read_text()
print('PASS separate bundle id / executable / log folder from stable 2.2.0 (local.onevoice.product)')
src = (H / 'OneVoice.swift').read_text()
for must in ('confirm(', 'speech.speak(t', 'WaitPolicy()', 'assistStale', 'inputsChanged'):
    assert must in src, must
assert src.count('speech.speak(') == 1 and src.split('speech.speak(')[0].rsplit('private func', 1)[1].startswith(' confirm(')
print('PASS the only speech call sits inside confirm()')
compare = src.split('private func compare(', 1)[1].split('private func legend(', 1)[0]
assert compare.count('confirm-meaning-warning') == 1
assert 'AI 可能改变原意。朗读前请核对上方将要说出的完整文字。' in compare
assert compare.index('confirm-meaning-warning') < compare.index('Button(edited ?')
assert info['CFBundleVersion'] == '2300.2'
print('PASS compare-and-speak reminder is adjacent to confirmation in source; build 2300.2')
if len(sys.argv) > 1:
    app = Path(sys.argv[1]); built = Path(subprocess.check_output([str(H / 'build.sh')], text=True).strip().splitlines()[-1])
    for rel in ('Contents/MacOS/OneVoiceBeta', 'Contents/Info.plist', *[f'Contents/Resources/{f}' for f in
                ('bridge.py', 'spark_api.py', 'repair_v8.py', 'guard2.py', 'prompt_repair_p4.txt')]):
        assert sha(app / rel) == sha(built / rel), rel
    print('PASS installed app payload identical to a fresh build of this source:', sha(app / 'Contents/MacOS/OneVoiceBeta'))
