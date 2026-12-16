#!/bin/zsh
# Offline checks for the OneVoice 2.3.0-beta public package. Needs: macOS 14+, Xcode CLT, Python >= 3.10 (PY=...).
# No model needed. Works on a temporary copy; nothing in the package is modified.
set -eu
PKG="${0:A:h:h}"; PY="${PY:-python3}"
"$PY" -c 'import sys; assert sys.version_info >= (3,10), "need Python >= 3.10"'
(cd "$PKG" && shasum -a 256 -c MANIFEST.sha256 --quiet) && print "PASS manifest"
T="$(mktemp -d)/pkg"; rsync -a "$PKG/" "$T/"; print "work copy: $T"
cd "$T/OneVoiceMac/Beta23"
app="$(./build.sh | tail -1)"; print "PASS build: $app"
"$PY" -B tests/verify.py "$app"
xcrun swiftc Core.swift tests/main.swift -o "$T/ov23unit" && "$T/ov23unit" tests/rule_parity.json
for d in v8_confirm v9_confirm; do
  (cd "$T/OneVoice/$d" && grep -E '^[0-9a-f]{64}  ' FREEZE_V*.txt | grep -v '\.\./' | shasum -a 256 -c --quiet) && print "PASS frozen hashes $d"
done
cmpjson() { "$PY" -c 'import json,sys; a,b=(json.load(open(p)) for p in sys.argv[1:]); assert a==b, sys.argv[1]' "$1" "$2"; }
(cd "$T/OneVoice/v8_confirm" && "$PY" -B analyze_v8.py runs/20261214-133401 > /dev/null)
cmpjson "$T/OneVoice/v8_confirm/runs/20261214-133401/analysis_v8.json" "$PKG/OneVoice/v8_confirm/runs/20261214-133401/analysis_v8.json" && print "PASS V8 analysis reproduced"
(cd "$T/OneVoice/v9_confirm" && "$PY" -B analyze_v9.py runs/20261214-133637 > /dev/null)
cmpjson "$T/OneVoice/v9_confirm/runs/20261214-133637/analysis_v9.json" "$PKG/OneVoice/v9_confirm/runs/20261214-133637/analysis_v9.json" && print "PASS V9 analysis reproduced"
"$PY" -B "$T/OneVoice/v10_beta/sensitivity/sensitivity.py" > /dev/null
cmpjson "$T/OneVoice/v10_beta/sensitivity/sensitivity.json" "$PKG/OneVoice/v10_beta/sensitivity/sensitivity.json" && print "PASS post-hoc sensitivity reproduced"
"$PY" - "$T" <<'PYEOF'
import json, sys, glob
T = sys.argv[1]
ok = 0
for f in glob.glob(T + '/OneVoiceMac/Beta23/evidence/final_20261214/logs/*.jsonl'):
    ev = [json.loads(l) for l in open(f)]; acts = [e['action'] for e in ev]
    if 'audio' in acts:
        assert 'confirmed' in acts and acts.index('confirmed') < acts.index('audio'), f
        ok += 1
print(f'PASS evidence logs: confirmed precedes audio in {ok} played rounds')
PYEOF
print "ALL OFFLINE CHECKS PASSED"
