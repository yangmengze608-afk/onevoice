"""~2 min product demo for OneVoice 2.3.0-beta, assembled from REAL material only:
- screenshots of the installed app from the final acceptance run (evidence/final_20261214/live_shots), operated by
  accessibility-API automation (agent-desktop), NOT a human;
- the app's own synthesized speech WAVs recorded in the same run (logs/*.wav);
- figures made from frozen experiment data; the curated showcase board (live-regenerated, curated).
Narration v2/v3: AI voice-over from Alibaba Cloud Model Studio Qwen3-TTS (qwen3-tts-flash, voice "Ethan"), rendered by
tts_render_qwen.py from narration_v2.json (tts_render.py = unused on-device Kokoro attempt, kept for the record). No human footage, no acoustic recording.
v3 (2026-12-15): same narration, subtitles, content and order as v2; the full-length bottom disclosure banner is removed
and the freed space is used by the images; the disclosure moves to a 6 s silent end card (production notes).
Usage: python3 make_video_v3.py NARR_DIR OUT.mp4   (NARR_DIR/<i>.wav from tts_render_qwen.py)"""
import json, subprocess, sys, tempfile, wave, contextlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[3]
EV = ROOT / 'OneVoiceMac/Beta23/evidence/final_20261214'
SH, LOG = EV / 'live_shots', EV / 'logs'
BOARD = ROOT / 'OneVoice/v10_beta/showcase_live/showcase_board.png'
FIG = ROOT / 'OneVoice/v10_beta/figures/fig_repair_v8_v9.png'
F = '/System/Library/Fonts/Hiragino Sans GB.ttc'
f = lambda s: ImageFont.truetype(F, s)
W, H = 1920, 1080
WAV_FRAG = LOG / '27E16B3A-27BF-487E-B9B8-C14E140B0CC0.wav'
WAV_TYPO = LOG / '97B37EEA-A535-4DDB-83C8-905A09B37133.wav'
S = [  # (image, step title, body lines, narration, app wav)
 (None, 'OneVoice 2.3 beta', ['少打字，说完整；AI 辅助，你来决定。', 'Type less. Express more. AI assists, you decide.', '', '本机 Spark-X2.6-4B · MacBook Air M3 · 内置扬声器'],
  '这是 OneVoice 二点三测试版。它帮助靠打字交流的人，少打字，也能把话说完整。', None),
 (None, '谁会用、解决什么问题', ['靠打字“说话”的人（AAC），为了省力常只打关键词，或打出错别字。', '“孙子 生日 礼物 还没买”  “请帮我倒杯开谁”', '规则只能加标点；本机 Spark 能补成完整的句子。', '用户核对确认后，Mac 才会说出来。'],
  '靠打字交流的人，常常只打几个关键词，或者打错字。规则只能加标点，本机的星火模型可以把它补成完整的句子，但一定由用户核对、确认之后，才会说出来。', None),
 (BOARD, '精选 Before/After（精选案例，非随机样本）', ['13 个日常案例，本机实时生成，每例 0.5–0.8 秒', '整体结果与失败案例见后文和投稿正文'],
  '这是十三个精选案例，都是在本机实时生成的。左边是用户输入，中间是只加标点的规则，右边是星火的修复建议。注意，这是精选，不代表整体效果。', None),
 (SH / '02_fragment_compose.png', '① 输入关键词', ['输入：孙子 生日 礼物 还没买', '“原文”和“加标点”立即出现，不需要模型', '它们随时可以直接说'],
  '下面是安装版的真实运行。输入几个关键词，原文和加标点两行立刻出现，不需要模型，随时可以直接说。', None),
 (SH / '03_fragment_staged.png', '② 本机 Spark 整理', ['点“AI 帮我整理（实验）”', '真实 Spark 0.82 秒（App 内 1.04 秒）', '结果放在固定位置，不插队、不重排'],
  '点击 AI 帮我整理。本机星火模型用了不到一秒，结果放进固定的位置，不会打乱用户正在看的选项。', None),
 (SH / '04_fragment_compare.png', '③ 对照核对', ['原文与建议并排，改动高亮', '文字改动说明可被读屏朗读', '提醒：AI 可能改变你的意思'],
  '打开核对界面。原文和建议并排显示，改动会高亮，还有一段文字说明，读屏软件也能读出来。界面提醒：AI 可能改变你的意思。', None),
 (SH / '05_fragment_speaking.png', '④ 确认后才发声', ['确认 → 内置扬声器播放', '下面是 App 在同一回合实际生成的合成语音'],
  '用户确认之后，才会通过内置扬声器播放。下面是 App 在这一回合实际生成的语音。', WAV_FRAG),
 (SH / '09_typo_compare.png', '⑤ 错别字修复', ['请帮我倒杯开谁 → 请帮我倒杯开水。', '规则反而把“谁”当成问句', '改动说明：替换「谁」为「水」'],
  '再看错别字。请帮我倒杯开谁，规则反而把它当成问句；星火改成开水，并清楚标出这一处替换。', WAV_TYPO),
 (SH / '14_knownfail_compare.png', '⑥ 已知失败：由用户拦下', ['拖鞋 湿了 换一双 → 请换一双湿了的拖鞋。', '意思变了，自动守卫没有拦住', '改动说明显示删除了“拖鞋湿了”'],
  '模型也会出错。这里意思被改变了，自动守卫没有拦住，但改动说明显示删掉了拖鞋湿了。', None),
 (SH / '15_knownfail_rejected.png', '⑥ 用户拒绝，原文保留', ['拒绝后回到输入，原文不变，没有发声', '这是用户核对拦下的错误，不是模型做对了'],
  '用户拒绝建议，原文保留，没有发声。这个错误是用户核对拦下的，而不是模型做对了。', None),
 (None, 'SkillHub 技能如何指导开发', ['github/ios-accessibility 0.0.0-git.90c957327253（versionId 14222）', '开发时由 Agent（Claude Code）逐条对照审查清单，运行时不调用', '→ 语义控件 · 焦点回位 · .isModal 与 Esc', '→ 扫描时不重排 · 不只靠颜色 · 读屏播报 · 44 点行高'],
  '无障碍设计参考了 SkillHub 的 ios accessibility 技能。开发 Agent 按它的审查清单，做了焦点回位、Esc 退出、扫描时不重排、不只靠颜色等设计。', None),
 (FIG, '对照实验（AI 编写案例，AI 评审，无真人）', ['两批各 30 例：规则 0–3 句可用 → Spark+守卫 17–19 句', '约每 6 句有 1 句改变原意；两批均未通过预设门槛'],
  '两批冻结测试，每批三十例。规则只有零到三句可用，星火加守卫有十七到十九句。但大约每六句有一句改变原意，两批都没有通过我们事先设定的门槛。', None),
 (SH / '20_busy.png', '离线与回退', ['模型被占用、离线或出错：原文和加标点照常可用', '超过 3 秒提示可先用原文；超过 10 秒停止等待', '推理全部在本机 127.0.0.1，不依赖云端'],
  '模型被占用、离线或出错时，原文和加标点照常可用。推理全部在本机运行，不依赖云端。', None),
 (None, '局限', ['案例和评审都由 AI 完成，没有真人或 AAC 用户参与', '画面操作是自动化，不是真人；没有外部声学录音', '差异显示帮助核对，不保证意思不变', '不用于紧急求助、用药等高风险表达'],
  '最后说明局限。案例和评审都由 AI 完成，没有真人参与。差异显示只能帮助核对，不能保证意思不变。请不要用于紧急求助或用药等高风险表达。', None),
]
def wav_len(p):
    with contextlib.closing(wave.open(str(p))) as w: return w.getnframes() / w.getframerate()
def frame(img, title, lines, path):
    c = Image.new('RGB', (W, H), '#ffffff'); d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 64], fill='#0f6b6b'); d.text((32, 14), 'OneVoice 2.3 beta · 演示 Demo', font=f(28), fill='white')
    if img:
        src = Image.open(img).convert('RGBA'); bg = Image.new('RGBA', src.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, src).convert('RGB'); box = (1180, 1000) if img.parent == SH else (1860, 880)
        im.thumbnail(box, Image.LANCZOS)
        if img.parent == SH:
            c.paste(im, (30, 64 + (H - 64 - im.height) // 2)); tx, ty, tw = 1250, 150, 640
        else:
            c.paste(im, ((W - im.width) // 2, 72)); tx, ty, tw = 60, 72 + im.height + 6, 1800
    else:
        tx, ty, tw = 160, 260, 1600
    big = img is None or img.parent == SH
    d.text((tx, ty), title, font=f(44 if img and big else (30 if img else 64)), fill='#191919')
    y = ty + (80 if img and big else (44 if img else 120))
    if img and not big: lines = ['  ·  '.join(lines)]
    for ln in lines:
        # wrap by width
        cur = ''
        for ch in ln:
            if d.textlength(cur + ch, font=f(30)) > tw: d.text((tx, y), cur, font=f(30), fill='#333333'); y += 46; cur = ''
            cur += ch
        d.text((tx, y), cur, font=f(30), fill='#333333'); y += 52
    c.save(path)
EN = ['This is OneVoice 2.3 beta. It helps people who talk by typing say complete sentences with less typing.',
 'People who type to talk often type a few keywords or make typos. Rules can only add punctuation; on-device Spark completes the sentence, and nothing is spoken until the user checks and confirms.',
 'Thirteen curated cases, generated live on this Mac: input, punctuation-only rule, Spark suggestion. Curated, not representative of overall results.',
 'A real run on the installed app. Type a few keywords: the original and punctuated rows appear instantly, without the model, and can be spoken at any time.',
 'Tap "AI 帮我整理". On-device Spark answers in under a second; the result waits in a fixed slot and never reorders the choices.',
 'Open the comparison: original and suggestion side by side, changes highlighted and listed in text that screen readers can read, with a warning that AI may change the meaning.',
 'Only after confirmation does the built-in speaker play. Next is the speech the app actually synthesized in this round.',
 'A typo: the user typed 开谁 instead of 开水. The rule even turns it into a question; Spark changes it back to 开水 and marks the single replacement.',
 'The model also fails. Here the meaning changed and the guard did not catch it, but the change list shows "拖鞋湿了" was deleted.',
 'The user rejects it; the original is kept and nothing is spoken. The user caught this error, not the model.',
 'Accessibility followed the iOS accessibility skill from SkillHub: focus return, Escape to go back, no reordering while scanning, not colour alone.',
 'Two frozen sets of 30 cases: the rule had 0 to 3 usable sentences, Spark plus guard 17 to 19. About one in six changed the meaning; both sets missed our pre-registered bars.',
 'When the model is busy, offline or failing, the original and punctuated rows still work. Inference runs on this Mac, not in the cloud.',
 'Limits: cases and judging were done by AI, with no real users. The diff helps checking but cannot guarantee the meaning. Not for emergencies or medication.']
assert len(EN) == len(S)
NARR = Path(sys.argv[1]); N2 = json.load(open(Path(__file__).with_name('narration_v2.json')))
assert len(N2) == len(S)
out = Path(sys.argv[2]); assert not out.exists(); srt_en = []
tmp = Path(tempfile.mkdtemp()); parts = []; srt = []; t0 = 0.0
for i, (img, title, lines, narr, wav) in enumerate(S):
    png, aiff, seg = tmp / f'{i}.png', tmp / f'{i}.aiff', tmp / f'{i}.mp4'
    frame(img, title, lines, png)
    aiff = NARR / f'{i}.wav'; narr = ''.join(N2[i])
    n = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(aiff)]))
    audio = [str(aiff)] + ([str(wav)] if wav else [])
    dur = n + 0.6 + (wav_len(wav) + 0.6 if wav else 0)
    filt = (f'[1:a]aresample=44100,apad=pad_dur=0.6[a0];[2:a]aresample=44100,apad=pad_dur=0.6[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
            if wav else '[1:a]aresample=44100,apad[a]')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', str(png)] + sum([['-i', a] for a in audio], []) + \
          ['-filter_complex', filt, '-map', '0:v', '-map', '[a]', '-t', f'{dur:.2f}', '-r', '30', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-ar', '44100', '-ac', '1', str(seg)]
    subprocess.run(cmd, check=True); parts.append(seg)
    fmt = lambda s: f'{int(s//3600):02d}:{int(s%3600//60):02d}:{int(s%60):02d},{int(s*1000%1000):03d}'
    srt.append(f'{i+1}\n{fmt(t0)} --> {fmt(t0+dur)}\n{narr}' + ('\n[App 同一回合实际合成语音 / the app\'s own synthesized speech from the same run]' if wav else '') + '\n')
    srt_en.append(f'{i+1}\n{fmt(t0)} --> {fmt(t0+dur)}\n{EN[i]}' + ('\n[the app\'s own synthesized speech from the same run]' if wav else '') + '\n')
    t0 += dur

# ---- end card: production notes (silent, no subtitle) ----
CARD = ['画面：OneVoice 2.3 beta 安装版的真实截图；操作由辅助功能接口自动化完成，不是真人操作。',
        'App 朗读：同一回合实际生成并播放的语音（原始 WAV）。',
        '旁白：AI 合成配音（阿里云 Qwen3-TTS，音色 Ethan）。案例为 AI 编写的虚构内容，评审由 AI 完成。',
        'Screens: real installed app, operated by accessibility automation (not a person).',
        'App speech: the original same-run audio. Voice-over: AI-generated (Alibaba Cloud Qwen3-TTS, "Ethan").',
        'Cases are fictional and AI-written; judging was done by AI. Details and limits: see the submission post.']
card_png, card_mp4 = tmp / 'card.png', tmp / 'card.mp4'
frame(None, '制作说明 · About this video', CARD, card_png)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', str(card_png), '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono',
                '-t', '6', '-r', '30', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '44100', '-ac', '1', str(card_mp4)], check=True)
parts.append(card_mp4)
lst = tmp / 'list.txt'; lst.write_text(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(out)], check=True)
out.with_suffix('.zh.srt').write_text('\n'.join(srt)); out.with_suffix('.en.srt').write_text('\n'.join(srt_en))
print(out, round(t0, 1), 's')
