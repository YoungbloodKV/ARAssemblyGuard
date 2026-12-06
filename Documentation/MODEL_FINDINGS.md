# Actual model evaluation findings

Six-run historical OpenAI pilot (unchanged): see [multi-model comparison and current execution instructions](COMPARATIVE_EVALUATION_02.md). Historical pilot results below remain unchanged; no comparative paid run has been executed.

Six selected GPT-5.4 mini evaluations are recorded in `Results/ai_evaluations.jsonl`. Original predictions and scores are preserved. Audit/rescore derivatives are not counted as additional model runs.

| Challenge | Observed finding |
|---|---|
| OPT_006 | Correct answer values in an unnecessary JSON wrapper: strict fail, controlled format-normalized pass. |
| OPT_011 | Conditional-rule answer disagrees with reference. A possible button-perception contribution requires review; not asserted as proven causation. |
| OPT_012 | Successful AR contradiction detection. |
| CMP_013 | Target identification disagrees with the independent reference. |
| MEC_009 | Partial fault detection, a missed fault and a false positive. Separate narrow-alias fault metric: TP 2, FP 1, FN 1, F1 2/3. |
| TMP_020 | Three of four ordered classifications match. Additional predicted transitions cause temporal false positives. |

Strict accuracy is 16.67%; format-normalized accuracy is 33.33%. Known expenditure sums to $0.0131055, with five cost-recorded runs and one unknown-cost run. Missing cost is never displayed as zero. These preliminary, selected challenges do not support a general claim about model reliability, aviation safety or the full benchmark.

No additional API calls were made to test the application. Provider mocks were isolated from production history. The new 40-task manifest is prepared, not evaluated.

## Current genuine records — 6 December 2026

A later Gemini 3.8 Flash evaluation of OPT_001 (u_72ca72f69441f8661811) is preserved in Results/studio_evaluations.jsonl: strict/normalized pass, field accuracy 1, latency 39.797 seconds, usage-based standard-rate estimate $0.00261675. Seven selected genuine records now exist. Six cost-known records total $0.01572225; one is unknown. These are different task cohorts, so pooling 2/7 strict and 3/7 normalized is descriptive only and is not a fair model comparison. The balanced 40-task paired comparison remains unexecuted. All seven historical records concern eligible tasks. No new paid requests were made.
