# OneVoice 2.3.0-beta publication record

**Public repository:** https://github.com/yangmengze608-afk/onevoice
**GitHub Release:** [v2.3.0-beta.1](https://github.com/yangmengze608-afk/onevoice/releases/tag/v2.3.0-beta.1)
**Publication:** 2026-12-16
**Documentation/package refresh:** 2026-12-17

## Current release contents
- Public source and evidence package: `OneVoice-2.3.0-beta.1-public.zip`.
- macOS app archive: `OneVoice-Beta-2.3.0-macOS-adhoc-signed.zip`.
- Approved demo: `OneVoice_2.3beta_demo_v3.mp4` (2:49, Qwen3-TTS Ethan narration; app playback audio from the original run).
- Checksums: `SHA256SUMS.txt`.
- The pre-revision source package is retained as a separate historical Release asset.

## Evidence summary
- The model-quality evidence uses two frozen sets of AI-authored fictional cases, independently blind-rated by two AI judges.
- V8 and V9 both missed their pre-registered pass criteria. Across the two sets and two judges, the net gain over the punctuation-only rule is 14–18 usable sentences per 30 cases.
- About one in six Spark outputs changed the meaning. The comparison view and confirmation step help the user inspect a suggestion but do not guarantee faithfulness.
- Engineering evidence includes fixture checks, local Spark runs, accessibility-API automation and system-player evidence.
- The public materials make no medical, rehabilitation or user-efficiency benefit claim.

## 2026-12-17 package refresh
- Updated public documentation to describe evaluation methods and evidence scope consistently.
- Updated the static showcase and results-figure labels from the same frozen case rows and analysis JSON.
- Regenerated the package manifest and downloadable source ZIP from the current public repository tree.
- No app binary, Swift app source, Spark prompt, guard logic, model weights, experiment rows, labels, statistical analyses, approved v3 video or audio were changed.
- Hugging Face Discussion #22 and GitHub Discussion #35 were not changed in this package refresh.

## Version boundaries
- OneVoice 2.3.0-beta remains the competition build.
- Stable OneVoice 2.2.0 remains separate and unchanged.
- This is a documentation and packaging refresh, not a new app build or a new experiment.
