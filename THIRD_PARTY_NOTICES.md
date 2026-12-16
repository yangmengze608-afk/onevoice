# Third-party material

The MIT licence in `LICENSE` covers only the OneVoice code and documents written for this project. Third-party material keeps its own licence:

| Material | Licence | How it is used |
|---|---|---|
| Spark-X2.6-4B-GGUF (`XHToken/Spark-X2.6-4B-GGUF` @ 0f8445c8) | Apache-2.0 (model card) | **Not included.** Download it from Hugging Face; `repro/start_spark.sh` checks the sha256. |
| llama.cpp b12556 | MIT | **Not included.** Install it separately. |
| SkillHub skill `github/ios-accessibility` (upstream dpearson2699/swift-ios-skills) | PolyForm Perimeter 1.0.0 | **Not redistributed.** Only quotations of a few review-checklist lines, the install command and hashes appear here. |
| `@astron-team/skillhub` CLI | Apache-2.0 | Install command only. |
| Apple frameworks (SwiftUI, AVFoundation, CoreAudio), Python standard library | Their respective licences | Used at runtime. Not included. |
| Demo-video voice-over (`media/OneVoice_2.3beta_demo_v3.mp4`, and v2 in `OneVoice/v10_beta/video/`) | Generated with Alibaba Cloud Model Studio Qwen3-TTS (`qwen3-tts-flash`, voice "Ethan") under the account holder's Alibaba Cloud service terms | Narration only. The app does not call this service. |
| Narration clips `OneVoice/v10_beta/video/narration_v2_Ethan/*.wav` and candidate voice samples `OneVoice/v10_beta/video/voice_samples/{Ethan,Cherry,Elias}_seg*.wav` | Same service and terms (Qwen3-TTS voices Ethan, Cherry, Elias) | Kept as the record of the voice selection. |
| `voice_samples/Tingting_say_seg*.wav` and the v1 video narration | macOS system voice (`say`, Tingting), generated on this Mac | Baseline for comparison; v1 is superseded. |


The media are screenshots of our own app. The app's speech is synthesized on the Mac with the system voice; the video voice-over is AI-generated as stated above. All case content is fictional.
