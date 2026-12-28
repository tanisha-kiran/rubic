# Matter Desk | Results for review

## What changed when the assistant used the revised evidence?

The 16-event replay invalidated the first approval, applied the timing rule to the amended court notice, and retained one calendar entry through a simulated timeout and restart. Six recovery trials produced one matching new entry each. Three trials started with an unrelated reminder, which survived in each case.

## Matched local models

Both models received the same two hearing questions. Each trial scored the date, room and exact source ID. Each cell counts correct fields out of six across the two questions. These small samples measure field extraction on the supplied inputs.

| Model | Recent only | Full history | Current versions | Selected lines |
|---|---:|---:|---:|---:|
| Qwen2.5 VL 3B | 0/6 | 1/6 | 2/6 | 2/6 |
| Qwen3 8B | 0/6 | 4/6 | 4/6 | 4/6 |

For Qwen3, selected lines reduced total input tokens from 859 to 413 compared with full history. Both achieved 4/6. Under the current-version policy Qwen3 recovered two more fields than Qwen2.5 VL. The models differ in family, size and configuration. The experiment cannot attribute the difference to any one factor.

## Regression and research limits

The final public post-fix run passed 6/12 baseline cases and 12/12 proposed cases. Both systems passed C10 and C12 three times each. Public cases informed development. See the earlier runs for failures.

The first research evaluator rejected all nine supported and all nine unsupported instances. After a targeted search per claim the evaluator matched six unique public labels in three repeated sets. Treat these as development results. Correct labels alone cannot establish support for each generated answer.

## Five-model offline pilot

The pilot used one amended notice and one fictional exception. Each trial required all three requested fields with the specified names, values and types. Each model received the same two prompts once. Times include model loading.

| Model | Notice | Exception | Fully passed | Total seconds |
|---|---:|---:|---:|---:|
| Qwen3 8B | 3/3 | 3/3 | 2/2 | 6.002 |
| Granite 3.3 8B | 3/3 | 2/3 | 1/2 | 4.394 |
| Nemotron Mini 4B | 2/3 | 2/3 | 0/2 | 2.679 |
| Llama 3.2 3B | 1/3 | 2/3 | 0/2 | 2.776 |
| Gemma 3 4B | 0/3 | 2/3 | 0/2 | 5.672 |

Qwen3 is the preferred demo model on this evidence. Granite and Nemotron correctly found paragraph 5 but both returned the number 1 for the requested string P1. Nemotron also supplied an unsupported year. Llama chose the superseded date and wrong paragraph. Gemma nested the notice results and renamed the support field. The score measures structured output compliance as well as evidence handling. Two prompts cannot establish general model quality. Open results/pilot.html to inspect raw responses.

## Where to inspect the evidence

- Common cases and repeats in results/common-suite-20261228-160639
- Corrected replay in results/story-20261228-163928
- Matched model evidence under results/memory-study-20261223-213414 and results/memory-study-20261223-213813
- Research decisions in results/research-comparison and results/verified-research
- Combined experiment tables in results/combined.csv
- Additional methods, limitations and submission requirements in CORE.md
