# Demo video: versions and voice-over provenance

| Version | File | Narration | Status |
|---|---|---|---|
| v1 (2026-12-14) | `OneVoice_2.3beta_demo.mp4` + `.zh.srt` / `.en.srt` | macOS `say`, voice Tingting | Kept unchanged; superseded |
| v2 (2026-12-15) | `OneVoice_2.3beta_demo_v2.mp4` + `_v2.zh.srt` / `_v2.en.srt` | AI voice-over: Alibaba Cloud Model Studio Qwen3-TTS (`qwen3-tts-flash`), voice "Ethan" | Kept; superseded (had a full-length bottom disclosure banner) |
| **v3 (2026-12-15)** | `OneVoice_2.3beta_demo_v3.mp4` + `_v3.zh.srt` / `_v3.en.srt` | Same as v2 (voice approved by the user) | **Used for release** |

**What changed in v2, and what did not.**
- **Unchanged:** the visuals, story, data and English subtitles. Only lines 6, 7 and 10 were reworded slightly for clearer speech.
- **Replaced:** only the narration. The script (`narration_v2.json`) was rewritten for spoken rhythm: shorter clauses and natural breaks. Its meaning and claims are the same as v1's.
- **Regenerated:** the Chinese subtitles, from the new script.
- **Unmodified app speech.** The speech OneVoice produced during the run (the `logs/27E16B3A…wav` and `logs/97B37EEA…wav` files) is inserted unmodified.
  - In the encoded v2 video it correlates 0.994 and 0.993 with the source WAVs, at 75.3 s and 89.1 s.
  - The source WAV hashes are unchanged.
- **AI disclosure.** The on-screen label says the voice-over is AI-generated, and the HF post and `THIRD_PARTY_NOTICES` name the service.

## How the voice was chosen
- **Candidates:** three Qwen3-TTS voices: Ethan (young warm male), Cherry (young female) and Elias (steady lecturer). For a baseline, the old system voice read the same text.
- **Sample text:** segments 1 and 5 of the script. All samples are in `voice_samples/`.
- **Scoring:** the author cannot listen, so objective proxies were used.
  - Clarity: character error rate (CER) of a local Whisper-small transcription against the script.
  - Pace: characters per second.
  - Intonation: pitch spread, a rough estimate (st = semitones).
  - Phrasing: the number of pauses.

| Voice | CER | chars/s | pitch SD (st) | pauses |
|---|---:|---:|---:|---:|
| Ethan | 0.017 | 4.96 | 4.44 | 14 |
| Cherry | 0.026 | 4.66 | 3.78 | 14 |
| Elias | 0.017 | 3.66 | 5.04 | 12 |
| Tingting_say | 0.040 | 4.55 | 4.29 | 14 |

**Choice: Ethan. The project owner listened to the samples and the v2/v3 videos and approved the Ethan voice (2026-12-15).**
- **Why:** it has the lowest CER (tied with Elias), a product-demo pace close to 5 characters/s, and a wider pitch range than Cherry. Elias was clear but slow and lecture-like, at 3.7 characters/s.
- **Caveat:** the pitch measure is only a rough proxy; the final choice was confirmed by the project owner listening.
- **Full-script check:** a Whisper check of the whole narration flagged three spots ("开谁" unclear, "iOS accessibility" and "Esc" garbled, "App" heard as "Apps"). Those lines were reworded and re-rendered. The ASR transcripts are in `narration_v2_Ethan/asr_check.json`; the three fixed lines were checked again afterwards.

## Service use
- **Account:** the user's existing Alibaba Cloud Model Studio key, read from the environment. The key is never written to disk.
- **Data sent:** only the narration script, which is public demo text with no user data.
- **Characters billed:**

  | Item | Characters |
  |---|---:|
  | Final render | 1579 |
  | Total, including the connection test, the three samples and the three re-rendered lines | about 2,800 |

  No quota was purchased. Request IDs are in `narration_v2_Ethan/render_log.json`.
- **Reproduction:** `DASHSCOPE_API_KEY=… python3 tts_render_qwen.py Ethan OUT_DIR`, then `python3 make_video_v2.py OUT_DIR NEW.mp4`. The TTS output may vary slightly between runs.
- **Considered, not used:** on-device Kokoro-82M through sherpa-onnx. Its download over this network had not finished after more than 10 minutes, so it was stopped. A partly created environment remains at `~/.local/share/onevoice-tts`; it is safe to delete.

## v3: visual clean-up only
- **What changed.**
  - The full-length bottom banner ("真实安装版截图 · 操作由辅助功能接口自动化完成（非真人）· 旁白为 AI 合成配音") is removed from every frame.
  - The images now use the space it occupied. App screenshots keep their size (1180×904, limited by width) and are re-centred in the full height. The showcase board and the results chart grow from 800 px to 880 px tall.
  - The same disclosure now appears on a 6-second silent closing card, "制作说明 · About this video", in Chinese and English.
- **Unchanged.** Narration, subtitles, content, data and segment order are all the same as v2.
  - Subtitles: byte-identical to v2. They end at 163.3 s, and the closing card carries no subtitle.
  - Audio: sample-identical to v2 for the first 163 s (correlation 1.0, max difference 0). The closing card is silent.
  - Total length: 169.5 s.
- **Check.** Every second of v3 (169 frames) was scanned. None shows the banner background colour or its label text.
- **Build.** `make_video_v3.py`.

## Note on how the footage was made
- **Operation:** the app shown in every version of the video was operated by accessibility-API automation (agent-desktop), not by a person.
- **Speech:** the app's speech is its own synthesized output from the same run.
- **Narration:** the narration is an AI voice-over.
- **Review:** the only human step was the project owner watching and approving the videos.
