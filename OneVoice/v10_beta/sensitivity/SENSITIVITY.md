# Post-hoc timeout sensitivity analysis (V8 / V9). Not pre-registered, not a product measurement

> Labels: **post-hoc**. The script was written after V8 and V9 were complete and their analysis was frozen. It only reads `rows.jsonl`, `judge_key.json` and the J1/J2 labels from both rounds; it modifies no frozen file. V8 and V9 keep their pre-registered verdicts (p95 ≤ 3 s; V9 not passed), which are **not revised retroactively**. All cases were written by Claude and all labels come from AI judges. No real people were involved.
> Reproduce: `python3 OneVoice/v10_beta/sensitivity/sensitivity.py` → `sensitivity.json`

## Method
- Time: the `wall` field (harness-measured wall time around the Spark call; at most 0.05 s above `spark.latency`).
- Hard cutoff T: if a request takes longer than T, it is treated as falling back to the strong rule (R). Otherwise Sfinal is used (Spark when guard2 passes, R when it fails).
- "Valid result discarded" = a timed-out request whose Spark output passed the guard and was rated usable by that judge (counted per judge).
- "Wait time" = min(actual time, T). In the uncapped condition, it is the actual time.
- Main metric: usable count over the 30 non-control cases. Unfaithfulness is counted over all 36 final outputs.

## V9 (Spotlight indexing + heavy swap at the time; p50 1.83 s)

| Mechanism | Usable J1 | Usable J2 | Strong rule J1/J2 | Valid results discarded J1/J2 | Unfaithful J1/J2 | Fallbacks (timeout + guard) | Wait p50 / p95 / max |
|---|---|---|---|---|---|---|---|
| 3 s hard cutoff | 14/30 | 13/30 | 1/30 · 0/30 | 5 · 5 | 5/36 · 6/36 | 5 + 4 = 9/36 | 1.83 / 3.00 / 3.00 s |
| 5 s hard cutoff | 18/30 | 18/30 | 1/30 · 0/30 | 0 · 0 | 5/36 · 6/36 | 0 + 4 = 4/36 | 1.83 / 3.57 / 3.79 s |
| 10 s hard cutoff | 18/30 | 18/30 | same as above | 0 · 0 | 5/36 · 6/36 | 4/36 | 1.83 / 3.57 / 3.79 s |
| Uncapped (research condition) | 18/30 | 18/30 | same as above | — | 5/36 · 6/36 | 4/36 | 1.83 / 3.57 / 3.79 s |

Paired test (Sfinal vs strong rule, exact McNemar): under the 3 s cutoff J1 13:0, p = 2.4e-4 and J2 13:0, p = 2.4e-4. With 5 s, 10 s or no cap, J1 17:0, p = 1.5e-5 and J2 18:0, p = 8e-6.

## V8 (light load; max 1.10 s)
All four mechanisms give identical results: J1 19/30 vs 2/30 and J2 17/30 vs 3/30. No result was discarded for timing out; unfaithful 5/36; guard fallbacks 2/36; wait p95 1.05 s.

## Check of GPT's figures
- **Independently reproduced.** V9 with a 3 s cutoff: J1 14/30 vs strong rule 1/30, J2 13/30 vs 0/30. The timeouts are w05, w14, w15, w19 and w22, all of which passed guard2 and were rated usable by both judges.
- **"6 over 3 s" vs 5.** By both the `wall` and `spark.latency` fields, **exactly 5** calls exceed 3 s (w22 3.786, w15 3.566, w14 3.251, w05 3.183, w19 3.077). The next slowest is w13 at 2.994 s (latency 2.992 s). It is under 3 s and was already rejected by guard2. The "6 over 3 s" in RESULTS_V9.md cannot be reproduced from any field in rows.jsonl. It was most likely a manual count that also included w13 at 2.99 s. **That number is wrong; the correct count is 5.** The error does not change V9's pre-registered verdict: that criterion is p95 = 3.56 s > 3 s, which is computed correctly. RESULTS_V9.md is a frozen result record and is not edited; this file serves as the erratum.

## Interpretation (for product design, not a validated conclusion)
1. Under V9's loaded conditions, the 3 s hard cutoff discarded 5 results that would have been usable, leaving 4–5 fewer usable sentences. Any cutoff of 5 s or more keeps all of them, at the cost of a p95 wait rising from 3.0 to 3.57 s.
2. Timeout length **does not change** the unfaithful count, because timeout only falls back to the rule. Semantic risk comes from the content Spark generates and must be caught by guard2 plus the user's own review.
3. What the product should optimize is **the total cost of completing one expression**: waiting, reading the comparison, editing and confirming. Model latency is only one part of that. No real-user timing data exist here, so this analysis cannot give an optimal wait time. The 10 s cap in 2.3.0-beta is an engineering parameter.
4. The real app adds Python process startup and UI overhead, so in-app times will be somewhat longer than the harness times recorded in this experiment. See the 2.3.0-beta acceptance logs for in-app measurements.
