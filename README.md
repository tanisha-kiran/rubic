# Matter Desk | VAIDH legal assistant

[Two-page project report](Matter-Desk-Report.pdf) · [Measured results](RESULTS.md) · [Benchmark tables](results/combined.csv)

## Start the application

Install Ollama and start its local service. Extract the supplied VAIDH data separately. Adjust DATA to the actual folder.

```sh
export DATA="$HOME/Downloads/VAIDH_Agentic_AI_Assignment/VAIDH_Agentic_AI_Data_230"
python3 -m pip install -r requirements.txt
ollama pull qwen3:8b
python3 serve.py --data "$DATA"
```

Open http://127.0.0.1:8765 and select Qwen3 8B. Deliver the first event to display the initial review request.

## Project scope

See [CORE.md](CORE.md) for the assignment and experiment plan. Requires Python 3.9+, SQLite with FTS5, a local Ollama server and the extracted assignment data. Model weights and private run traces stay outside Git.

## Reproduce the two-case model pilot

Start Ollama, then run:

```sh
for model in qwen3:8b granite3.3:8b nemotron-mini:4b gemma3:4b llama3.2:3b; do
  ollama pull "$model"
done
python3 compare_models.py
```

Open results/pilot.html after a trial finishes. The synthetic pilot uses fixed evidence. Its scores describe only those examples.

## Research routing prototype

Set DATA to the path of the supplied VAIDH_Agentic_AI_Data_230 folder. Select a downloaded model and a fresh output filename per trial.

```sh
python3 research_agent.py --data "$DATA" --model granite3.3:8b --question R01 --strategy adaptive --output results/granite-r01-adaptive.json
```

Run R01 and R02 using once, neighbors and adaptive. Each uses model-selected search terms, SQLite FTS5 on supplied public chunks and a verifier. Adaptive permits one verifier-triggered search and redraft. The trace records source IDs, decisions and generated findings. The offline experiment uses the actor and delivered document versions declared in the question fixture. It does not implement live event delivery, vector retrieval, persistent workflow memory or the common benchmark adapter yet. Independently check passage support before reporting research quality. Export reviewed results for submission.

## Interactive local matter desk

Run `python3 serve.py --data "$DATA"` and open http://127.0.0.1:8765. The actor selector is a local assessment control. Step through supplied events in order, inspect each actor's permitted documents, and ask a question with an installed model. The document view and timeline use persistent SQLite state. Select a different --state filename for an isolated fresh run. The event stepper exercises supplied event order manually rather than evaluating every milestone trigger. The same backend is available with `python3 workspace.py --data "$DATA" view` and `step`. The pilot viewer remains separate.

## Common cases

Run `python3 run_common.py --data "$DATA" --model qwen2.5vl:3b` with an installed model. Each run creates a fresh suite directory with raw checker output and results.csv. The adapter stores actual SQLite state per trial. The baseline reads permitted sources and uses a model to answer; the proposed variant additionally repairs summary artifacts that declare a dependency on a changed hearing value. Both use the same action checks. Treat checker passes as partial evidence. The restart probe opens state in a separate process; it does not terminate the parent worker. Full agent-led event replay, a broader evaluation of prompt changes, and a final independently checked research report still need verification.

The research planner can select a saved vector query and one of eight supplied public NLP units. Install NumPy for vector search; existing saved query vectors correspond only to the supplied example queries. Free-text follow-ups use full-text retrieval. For standalone inspection run `python3 research_tools.py --data "$DATA" vectors metadata E01` or use its `unit` command. Retrieval output and generated annotations require passage verification.

## Experiment commands

Run from the project root. Set DATA to the extracted dataset directory. Use Python 3.10 or later with SQLite FTS5, NumPy and local Ollama. The scripts use local synthetic assessment records. Keep the private results ZIP separate from the public source repository.

```sh
python3 -m pip install -r requirements.txt
ollama pull qwen3:8b
python3 verify_workspace.py --data "$DATA"
python3 story_runner.py --data "$DATA" --model qwen3:8b
python3 orchestration.py --data "$DATA" --model qwen3:8b
python3 workflow_study.py --data "$DATA"
python3 memory_study.py --data "$DATA" --model qwen3:8b
python3 prompt_study.py --model qwen3:8b
python3 run_common.py --data "$DATA" --model qwen3:8b
python3 evaluator_study.py results/common-suite-20261228-160639
python3 score_research.py --data "$DATA" results/research-comparison
python3 claim_study.py --data "$DATA" --trials results/research-comparison --model qwen3:8b
python3 package_results.py
```

Replace the example suite directory with the desired run. Each common suite retains per-case checker output and usage, with raw per-trial traces under results/common. The claim study consumes frozen retrieval results. The judge receives the tested claim and evidence. Only the evaluator reads the checked labels. An exact source ID can still point to a passage that does not support a claim. Confirm conclusions manually before citing them.

The ordinary UI reopens workspace.sqlite. Use a different state path for a clean demonstration. The story runner launches each event in a separate process against a shared trial database. Run it with a new output folder for each trial. The comparison scripts use independent state. The ZIP includes generated JSON and CSV evidence, excludes local databases, and requires the separately supplied data. Run package_results.py again after any later trials.

Development assistance included OpenAI Codex for implementation, analysis, and tests. Review the submitted code and document your own work and design decisions in the handwritten report and video.

### Reproduce the follow-up checks

Run these from the repository root with the same data path and local Ollama server.

```sh
python3 recovery_study.py --data "$DATA"
python3 lesson_study.py --model qwen3:8b --source results/routing-20261228-161358/petition-single-4.json
python3 claim_study.py --data "$DATA" --trials results/research-comparison --model qwen3:8b --followup
python3 compare_models.py --wait
```

The pilot waits for models installed through Ollama, runs available models one at a time and refreshes the report and ZIP after each trial. Omit --wait to use only installed candidates. The lesson example uses the original saved failed citation trace in the results package.
