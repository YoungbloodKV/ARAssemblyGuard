# Optional evaluation

Revision 02 update: see [multi-model comparison and current execution instructions](COMPARATIVE_EVALUATION_02.md). Historical pilot results below remain unchanged; no comparative paid run has been executed.

Preview, without network/model calls:

```bat
.venv-app\Scripts\python.exe -m Backend.evaluation_plan preview --model gpt-5.4-mini
```

`Evaluation/balanced_40.json` contains 40 unique validated task IDs and evidence hashes, five per capability stratum. It is an internal experiment plan; family labels and strata are not sent to models. It includes positive controls, failures, 3D AR, optical uncertainty, multi-view and temporal tasks. Difficulty values remain null where not recorded.

Paid execution is deliberately separate. After confirming current provider prices, setting `OPENAI_API_KEY`, and replacing the rate placeholders with dollars per million tokens:

```text
.venv-app\Scripts\python.exe -m Backend.evaluation_plan execute --model YOUR_MODEL --authorize-paid --max-requests 5 --max-cost-usd 1.00 --input-rate CURRENT_INPUT_RATE --output-rate CURRENT_OUTPUT_RATE --max-output-tokens 2000
```

This example is not executable until the pricing placeholders are replaced. Request count is a hard local cap; output tokens are capped per call. The dollar threshold is checked between responses using reported usage and the supplied rates, conservatively charging all input tokens at the uncached rate. It can exceed the threshold by one request. If usage is missing or an API error occurs, the batch stops rather than assuming zero cost. Use provider-side account budgets for an external spending limit. No default current price is invented.

The batch supports OpenAI only; per-task UI comparisons support configured OpenAI and Gemini. Provider availability requires both key and model variables. API errors expose only exception type. No keys are written to logs or packages. UI authorization is one-use per selected provider and bound to evidence/model identity, expiring after five minutes.

Scoring version `studio-additive-1` reports strict and normalized results separately. The only fault phrase aliases are `missing from required site` → `missing_locking_pin` and `missing top-bracket fastener head` → `missing_fastener`. It never uses unrestricted semantic similarity or an AI judge. Automatic mismatches do not prove a perception failure or validate image answerability.
