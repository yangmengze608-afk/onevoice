"""Objective comparison of narration voice samples (the author cannot listen; these proxies support, not replace, a human ear).
- CER: character error rate of local Whisper-small transcription vs the script (clarity)
- chars/s: speaking rate;  pitch_st_sd: std of F0 in semitones over voiced frames (intonation range; very low = monotone)
- pauses: count and mean length of silences >= 0.15 s (phrasing)
Usage: python3 voice_compare.py SAMPLE_DIR... > out.json"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
import whisper
N = json.load(open(Path(__file__).with_name('narration_v2.json')))
model = whisper.load_model('small')
def norm(s): return re.sub(r'[^一-鿿A-Za-z0-9]', '', s).lower()
def cer(ref, hyp):
    r, h = norm(ref), norm(hyp); d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[len(h)] / max(1, len(r))
def f0_sd(path):
    with wave.open(str(path)) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop, win, f0 = int(sr * 0.01), int(sr * 0.04), []
    for s in range(0, len(x) - win, hop):
        fr = x[s:s + win] - x[s:s + win].mean()
        if np.sqrt((fr ** 2).mean()) < 0.02: continue
        ac = np.correlate(fr, fr, 'full')[win - 1:]; lo, hi = int(sr / 400), int(sr / 70)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45 * ac[0]: f0.append(sr / k)
    st = 12 * np.log2(np.array(f0) / np.median(f0)); return round(float(np.std(st)), 2), round(float(np.median(f0)), 1)
def pauses(path):
    out = subprocess.run(['ffmpeg', '-i', str(path), '-af', 'silencedetect=n=-35dB:d=0.15', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ds = [float(m) for m in re.findall(r'silence_duration: ([0-9.]+)', out)]; return len(ds), round(float(np.mean(ds)), 2) if ds else 0
res = {}
for d in map(Path, sys.argv[1:]):
    rows = []
    for i in (1, 5):
        p = d / f'{i}.wav'; ref = ''.join(N[i])
        hyp = model.transcribe(str(p), language='zh', initial_prompt='以下是普通话的句子。', fp16=False)['text']
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]))
        sd, med = f0_sd(p); n, m = pauses(p)
        rows.append(dict(seg=i, cer=round(cer(ref, hyp), 3), chars_per_s=round(len(norm(ref)) / dur, 2), pitch_st_sd=sd, median_f0=med, pauses=n, mean_pause_s=m, hyp=hyp))
    res[d.name] = dict(per_segment=rows, mean_cer=round(np.mean([r['cer'] for r in rows]), 3), mean_chars_per_s=round(np.mean([r['chars_per_s'] for r in rows]), 2),
                       mean_pitch_st_sd=round(np.mean([r['pitch_st_sd'] for r in rows]), 2), total_pauses=sum(r['pauses'] for r in rows))
print(json.dumps(res, ensure_ascii=False, indent=1))
