#!/bin/zsh
# Run the synthetic shortcut check only when nobody has touched the Mac for >= 300 s, so the test never takes
# over a window the user is working in. Writes a NEW timestamped file; never overwrites an existing log.
set -eu
cd "${0:A:h}"
idle=$(( $(ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print $NF; exit}') / 1000000000 ))
(( idle >= 300 )) || { print "user active (idle ${idle}s < 300s); not running"; exit 2; }
out="../evidence/final_20261214/keys_final_$(date +%Y%m%d-%H%M%S).jsonl"
[[ -e "$out" ]] && { print "exists: $out"; exit 1; }
python3 keys.py --output "$out" | tee "${out%.jsonl}.stdout"
