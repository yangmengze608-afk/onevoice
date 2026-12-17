# Build 2300.2 reviewer-requested disclosure check

2026-12-17. Targeted engineering verification on the Mac, not a new model evaluation or human study.

- Offline reproduction: build, ad hoc signing, reproducible payload, frozen resources and V8/V9 hashes, analyses, post-hoc sensitivity, 136-input Swift parity and state tests, historical confirmation/audio log ordering all passed.
- New build executable SHA-256: 9cf7321d7e944f33b09384c29c1c3577b983038cf3579568d137be9dfbd4d7d6.
- Targeted accessibility-API fixture replay of V9 w04: reminder was exposed as static text before the confirmation control; the erroneous suggestion was still visible; no speech occurred; reject preserved the original. Screenshot: [actual build](../../../../media/11_compare_warning_2300.2.png). Fixture mode uses recorded outputs, not live inference or playback.
- This update changes only the disclosure UI, version identifier, documentation and checks. It does not change the frozen prompt, guard2, model, or speech confirmation implementation. Prior evaluation and demo artifacts remain historical. No new live-model or full end-to-end human validation was performed.

Targeted AX check output:
~~~text
warning AX: {"name": "AI 可能改变原意。朗读前请核对上方将要说出的完整文字。", "native_id": {"kind": "ax_identifier", "value": "confirm-meaning-warning"}, "role": "statictext", "value": "AI 可能改变原意。朗读前请核对上方将要说出的完整文字。"}
PASS warning reachable before confirm, known guard2 miss shown, no speech
PASS reject preserves original and no speech
~~~
