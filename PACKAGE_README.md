# OneVoice 2.3.0-beta public package

**Type less. Express more. AI assists, you decide.**

- **Base version.** The stable fallback remains **OneVoice 2.2.0**. This package contains the public 2.3.0-beta project materials; it does not contain V1–V6 or the 2.2.0 source.
- **Where V1–V6 and 2.2.0 live.** They are in the 2.2.0 public package `OneVoice-2.2.0-public.zip` (sha256 `3bf50c3717abc53ed8d5b31ebc1125613134172aeebdc6ae7f9000fefa2b8c3c`). For which version gets submitted, see `docs/ROLLBACK_TO_220.md`.

| Folder | Contents |
|---|---|
| `OneVoiceMac/Beta23/` | Beta source (SwiftUI + Python standard-library bridge), build script, unit/AX/live tests, final acceptance evidence (`evidence/final_20261214/ACCEPTANCE.md`: screenshots, event logs, synthesized WAVs) |
| `OneVoiceMac/Release22/resources/spark_api.py` | The shared Spark client, used by the V7–V9 scripts (unchanged from 2.2.0) |
| `OneVoice/v7_explore/` | Exploration across 5 directions (dev set) |
| `OneVoice/v8_confirm/`, `OneVoice/v9_confirm/` | Two frozen confirmations: cases, prompt, guard, raw rows, AI judge labels, analyses (**neither passed**) |
| `OneVoice/v10_beta/` | Post-hoc timeout sensitivity analysis, live-regenerated curated showcase, figure scripts |
| `OneVoice/showcase/` | Curated V8/V9 cases plus the full list of failures |
| `docs/` | HF post draft (CN/EN), GitHub registration draft, evidence summary, SkillHub item-by-item mapping, design decisions, rollback instructions, figures |
| `repro/` | `run_offline_checks_23.sh` (offline reproduction) and `start_spark.sh` (local model service) |

**Rules this package follows.**
- All cases are AI-authored and all labels are AI judgments; the reported figures describe model-output evaluation and engineering checks.
- Curated cases are labelled as curated.
- Every failure is kept.
- No user-efficiency, clinical or rehabilitation benefit is claimed.
