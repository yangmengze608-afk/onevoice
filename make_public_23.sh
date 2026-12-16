#!/bin/zsh
# Assemble the 2.3.0-beta public candidate package. Originals are only read, never modified.
set -eu
SRC="${0:A:h:h}"; OUT="${1:?usage: make_public_23.sh OUTDIR}"; O="$SRC/public_overlay_23"
[[ -e "$OUT" ]] && { print "refusing to overwrite $OUT"; exit 1; }
X=(--exclude .DS_Store --exclude __pycache__)
mkdir -p "$OUT"/{OneVoiceMac/Release22/resources,OneVoice,docs}
rsync -a $X --exclude evidence "$SRC/OneVoiceMac/Beta23/" "$OUT/OneVoiceMac/Beta23/"
rsync -a $X "$SRC/OneVoiceMac/Beta23/evidence/final_20261214" "$OUT/OneVoiceMac/Beta23/evidence/"
rsync -a $X --exclude '*_shots' --exclude logs_all "$SRC/OneVoiceMac/Beta23/evidence/pre_final_build_20261214" "$OUT/OneVoiceMac/Beta23/evidence/"
cp "$SRC/OneVoiceMac/Release22/resources/spark_api.py" "$OUT/OneVoiceMac/Release22/resources/"
for e in v7_explore v8_confirm v9_confirm v10_beta showcase; do rsync -a $X "$SRC/OneVoice/$e" "$OUT/OneVoice/"; done
cp "$SRC/SPARK_VALUE_EXPLORATION_20261214.md" "$OUT/OneVoice/"
rsync -a $X --exclude release_values.json --exclude "logs/prerelease_*" --exclude "logs/LATEST_prerelease_check.txt" --exclude "logs/official_35_*" --exclude "logs/publish_*" --exclude "logs/gate_fix_check_*" "$SRC/Submission23/" "$OUT/docs/"
rsync -a $X "$O/repro" "$OUT/"
cp "$O"/{README.md,REPRODUCE.md,PUBLIC_REVIEW_23.md,RELEASE_CHECKLIST_23.md,make_public_23.sh} "$OUT/"
grep -rIl "/Users/$USER" "$OUT" | while read f; do sed -i '' "s#/Users/$USER#~#g" "$f"; print "sanitized: ${f#$OUT/}"; done
if grep -rIl -e "$USER" -e "@g""mail" "$OUT"; then print "PRIVACY CHECK FAILED"; exit 1; fi
(cd "$OUT" && find . -type f ! -name MANIFEST.sha256 | LC_ALL=C sort | xargs shasum -a 256 > MANIFEST.sha256)
print "files: $(wc -l < "$OUT/MANIFEST.sha256")  -> $OUT"
