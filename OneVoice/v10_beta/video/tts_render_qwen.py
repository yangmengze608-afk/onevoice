"""Render narration_v2.json with Alibaba Cloud Model Studio Qwen3-TTS (qwen3-tts-flash), using the user's existing
DASHSCOPE_API_KEY (read from the environment, never written to disk). Only the narration text (public demo script, no
personal data) is sent. One request per video segment so intonation flows across its sentences; loudness-normalized.
Usage: python3 tts_render_qwen.py VOICE OUT_DIR [--segments 1,5]"""
import json, os, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
voice, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
segs = [int(x) for x in sys.argv[sys.argv.index('--segments') + 1].split(',')] if '--segments' in sys.argv else None
N = json.load(open(Path(__file__).with_name('narration_v2.json')))
URL = 'https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation'
log = []
for i, phrases in enumerate(N):
    if segs is not None and i not in segs: continue
    text = ''.join(phrases)
    body = json.dumps({'model': 'qwen3-tts-flash', 'input': {'text': text, 'voice': voice, 'language_type': 'Chinese'}}).encode()
    req = urllib.request.Request(URL, data=body, headers={'Authorization': 'Bearer ' + os.environ['DASHSCOPE_API_KEY'], 'Content-Type': 'application/json'})
    for attempt in range(3):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=90)); break
        except Exception as e:
            if attempt == 2: raise
            time.sleep(3)
    assert 'output' in d, d
    raw = Path(tempfile.mkdtemp()) / 'raw.wav'
    urllib.request.urlretrieve(d['output']['audio']['url'], raw)
    # trim leading/trailing silence, normalize loudness
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af',
                    'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '24000', '-ac', '1', str(out / f'{i}.wav')], check=True)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(out / f'{i}.wav')]))
    log.append(dict(segment=i, voice=voice, model='qwen3-tts-flash', chars=d.get('usage', {}).get('characters'), seconds=round(dur, 2), request_id=d.get('request_id')))
    print(i, voice, round(dur, 1), 's', d.get('usage'))
(out / 'render_log.json').write_text(json.dumps(log, ensure_ascii=False, indent=1))
