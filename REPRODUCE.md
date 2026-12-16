# Reproducing OneVoice 2.3.0-beta

## 1. Offline (no model needed)
```zsh
PY=/path/to/python3.10+ ./repro/run_offline_checks_23.sh
```
The script works on a temporary copy and does not modify the package. It checks:
- **Package integrity**: `MANIFEST.sha256`.
- **Build**: builds `OneVoice Beta.app`, then rebuilds and confirms the payload is byte-identical.
- **Frozen files**: the frozen V9 prompt, `repair_v8` and `guard2` match their hashes.
- **Unit tests**: the rule matches `repair_v8.rule` on 136 inputs; diff reconstruction; 3 s and 10 s boundaries; stale requests.
- **Frozen V8/V9 hashes**.
- **Re-analysis**: reruns the V8/V9 analysis on the bundled raw rows and compares it with the bundled results.
- **Sensitivity**: reruns the post-hoc sensitivity analysis and compares the result.
- **Evidence logs**: in every round that played audio, `confirmed` comes before `audio`.

## 2. With the local model
1. Download the GGUF at the fixed revision (link and sha256 in `repro/start_spark.sh`).
2. Start the server: `./repro/start_spark.sh <llama-server b12556> <gguf>` (serves `127.0.0.1:8090`).
3. In `OneVoiceMac/Beta23`, install the build:
   ```zsh
   app=$(./build.sh)
   ditto "$app" ~/Applications/"OneVoice Beta.app"
   ```
4. Run the tests:
   - `python3 tests/ax_fixture.py --output NEW.jsonl`: no model, no sound.
   - `python3 tests/live.py --output NEW.jsonl --shots DIR`: plays through the speaker, and briefly creates and removes the `BUSY` file.
   - `python3 tests/keys.py --output NEW.jsonl`: the app must be in front.
5. Curated showcase: `python3 OneVoice/v10_beta/showcase_live/demo_batch.py NEW.jsonl`.

The tests need `agent-desktop` and macOS accessibility permission. These are **automated actions through the accessibility interface, not physical key presses**.

## 3. Manual checks (no purchase needed)
1. **Switch Control.** When an AI suggestion is ready, existing rows must not move. Nothing is spoken before confirmation.
2. **VoiceOver.** Open the comparison and press Esc. Focus should return to "AI 帮我整理", and the change list should be read aloud.
3. **Busy model.** Create `~/.local/share/spark-runtime/BUSY`. The original and rule paths must still work.

## Not reproducible offline
- Exact timings (they depend on machine load).
- Model output: llama.cpp + Metal at temperature 0 is very stable on the same machine, but that is not guaranteed across hardware.
