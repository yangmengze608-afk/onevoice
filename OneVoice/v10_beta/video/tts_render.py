"""Render narration_v2.json with an on-device neural TTS (Kokoro-82M v1.1, Apache-2.0, via sherpa-onnx).
Each phrase is synthesized separately and joined with pauses (longer after 。！？, shorter after ，；) so the delivery
breathes like a spoken product demo. Output: OUT_DIR/<segment>.wav (mono 24 kHz, loudness-normalized).
Usage: venv/bin/python tts_render.py MODEL_DIR SID SPEED OUT_DIR [--segments 0,5]"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf, sherpa_onnx
M = Path(sys.argv[1]); sid = int(sys.argv[2]); speed = float(sys.argv[3]); out = Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
segs = [int(x) for x in sys.argv[sys.argv.index('--segments') + 1].split(',')] if '--segments' in sys.argv else None
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
    model=str(M / 'model.onnx'), voices=str(M / 'voices.bin'), tokens=str(M / 'tokens.txt'), data_dir=str(M / 'espeak-ng-data'),
    dict_dir=str(M / 'dict'), lexicon=f"{M / 'lexicon-us-en.txt'},{M / 'lexicon-zh.txt'}"), num_threads=4), max_num_sentences=1)
tts = sherpa_onnx.OfflineTts(cfg)
N = json.load(open(Path(__file__).with_name('narration_v2.json')))
for i, phrases in enumerate(N):
    if segs is not None and i not in segs: continue
    parts = []
    for p in phrases:
        a = tts.generate(p, sid=sid, speed=speed); sr = a.sample_rate
        x = np.asarray(a.samples, dtype=np.float32)
        nz = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, nz[0] - 800):nz[-1] + 1600] if len(nz) else x   # trim edge silence
        gap = 0.42 if p.rstrip()[-1] in '。！？' else 0.24
        parts += [x, np.zeros(int(sr * gap), dtype=np.float32)]
    y = np.concatenate(parts[:-1]); tmp = Path(tempfile.mkdtemp()) / 'raw.wav'; sf.write(tmp, y, sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '24000', '-ac', '1', str(out / f'{i}.wav')], check=True)
    print(i, round(len(y) / sr, 1), 's')
