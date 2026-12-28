# VAIDH assignment — core project brief

**Project question.** When evidence changes, can a legal assistant revise the right claims, protect each client's information and complete only currently approved work, even after a restart?

Build one continuous workflow. Use the evaluation matrix below to decide which designs earn their complexity. SQLite is a proposed local store for versioned sources, permissions, approvals and committed actions. The supplied folder contains data and tests. The application and database still need to be built in this workspace.

## Requirements and evidence checklist

| PDF pages | Required work | Evidence to retain |
|---|---|---|
| 1–3 | Start a new project. Use a real LLM for planning and reasoning. Provide a working UI and a CLI benchmark adapter that share implementation with isolated test state. Replay the supplied story, enforce actor and matter visibility, and sandbox writes. Expose all eight NLP outputs independently and compare plain and metadata retrieval. | Connected demo from initial brief to final review, commands, resource calls, selected resource contributions, permission decisions and stored state. |
| 4 | Compare 3–4 orchestration approaches including a single tool-using agent. Produce a plan and preliminary brief. Show sequential and parallel execution, unfamiliar tool selection, replanning, and when to stop or ask for information. | Two cases of different complexity, timed dependencies, success, resource selection, plan errors, repeated work, calls and latency. |
| 5 | Compare four memory policies including recent-history-only. Separately compare two model configurations with memory fixed. Demonstrate recall after real restart, compression, correction, deletion, preservation, restricted access and transfer of a lesson to an unfamiliar request. | Versioned sources, saved and retrieved records, accuracy, recall, write quality, stale facts, context size, retention and loss. |
| 6 | Run 3–4 investigation strategies on both R01 and R02, verifying claims within each. Follow authorities, challenge initial findings, examine contrary evidence and handle uncertainty or missing resources. R03 supports evolving context. | Passage-level citations, supported and unsupported claims, false acceptance and rejection, issue and evidence coverage, resource choices, revisions and stopping decisions. |
| 7 | Compare reactive, proactive and adaptive workflows in the supplied observation windows. Track affected work, owners and priorities. Create, modify or cancel proposals. Check exact current approval before execution. Inject failures and restart a real worker for each strategy in at least two matched cases. | Pre-request proposals, action precision and recall, timing, actual committed effects, duplicates, recovery and unrelated records preserved. |
| 8 | Compare static, manually improved and automatically optimized prompts. Attribute failures, automatically propose and test changes, demonstrate acceptance and rollback. Compare 3–4 evaluators including final-outcome-only on frozen successful, failed and deceptively successful traces. | Prompt versions, controls, regression decisions, held-out results, failure-detection precision and recall, missed violations, tuning and inference costs separately. |

## Experimental protocol and submission

- Use at least two representative scenarios per comparison. Fix hypotheses, inputs, controls, budgets, labels and denominators first. Reuse compatible runs. Keep evaluation answers out of agents, tools, memory and prompt optimization.
- Run all 12 common cases for the baseline and proposed system. Run separate three-trial repeats of C10 and C12 for each system. Total: 36 runs. Report all-three success separately for each repeated case and system.
- Test one component ablation and a separate reduced-budget comparison on at least two matched cases each. Design two custom stress cases and freeze them before optimization. Investigate at least two written questions from different tasks in depth, recording the resulting design decision.
- Record results.csv, raw traces, labels, state snapshots, configuration, model versions and reproducible setup, start, reset, resume and experiment commands. Preserve failures and label post-fix reruns. Report counts, tokens, calls, time and estimated costs or explained proxies.
- Submit code and results, a 3–5 minute recording showing your face, own voice and working application, and one scanned handwritten PDF answering Q1–Q10. Hand-draw the implemented architecture, a conceptual alternative and the memory lifecycle. Disclose reuse and AI assistance. Deadline is 28 December 2026 at 11 AM IST.

## First experiment and model choice

Start with two development cases. In one, an amended notice supersedes a date while an unrelated fact stays valid. In the other, a genuine judgment contains an exception that weakens a proposed claim. Check the current value, source version, passage support, exception coverage, calls, tokens and elapsed time. Keep distinct scenarios for frozen final tests.

Compare IBM Granite 3.3 8B and Qwen3 8B one at a time on the 16 GB Apple M5. Both have tool-capable Ollama packages. Hold the cases, memory policy, tools, permissions, prompts, context limit and scoring fixed. Prefer the configuration that passes the checked evidence and permission tests, then compare resource use. This is a proposed experiment with no measured winner. [Granite model](https://ollama.com/library/granite3.3:8b) · [Qwen model](https://ollama.com/library/qwen3:8b)

NVIDIA Nemotron Nano 9B v2 is an additional candidate. Local runtime compatibility and performance on this Mac remain unverified. [NVIDIA model card](https://huggingface.co/nvidia/NVIDIA-Nemotron-Nano-9B-v2)

Optional UI idea: select a claim and show its supporting passage, version, and what changed since the previous brief. This makes the required evidence review visible.

## Authoritative assignment materials

See Agentic_AI_Assignment.pdf and the supplied docs/EVALUATION_GUIDE.md and docs/BENCHMARK_GUIDE.md in the original assessment package.

### Five-model development pilot

The pilot in compare_models.py compares Qwen3 8B, Granite 3.3 8B, NVIDIA Nemotron Mini 4B, Gemma 3 4B and Llama 3.2 3B. Nemotron Mini is the NVIDIA candidate selected for this run. Each gets the same two synthetic source packets, JSON response format, generation limits and deterministic field checks. Results are saved separately for each invocation beneath results/. This measures short-context evidence use only. Tool selection, permissions, memory persistence and the full common benchmark require the integrated application.

## Working design and evidence for decisions

The lawyer-facing application should answer three questions: what claim is the assistant making, which permitted source and passage supports it, and what new evidence caused a revision? Show these together in the working UI. Keep the shared application logic accessible through the benchmark CLI as well.

**Routing design.** An exact matter fact, such as a confirmed hearing date, calls for a permission-checked lookup in SQLite. A question about a legal proposition calls for a search of public judgments. A question applying a rule to a client dispute uses both. Check the actor, matter, visibility and delivered version before exposing client records to the model. Record access and human approval are separate decisions. Recheck exact approval before a sandbox write when its source changes.

**Research comparison.** Run the same model on R01 and R02 with three strategies: retrieve once, retrieve plus neighboring passages, and let a verifier trigger a bounded follow-up search and revised answer. Include verification within each strategy. Keep tools, evidence availability and budgets matched, record actual usage, and compare both supplied retrieval profiles in the assignment experiments. The initial research prototype uses SQLite full-text search over supplied passages. A comparison of the supplied embedding profiles still needs implementation and measurement.

**Independent scoring.** Use the supplied research references to check passage support, competing evidence, exceptions and unanswered issues. Keep these labels on the evaluation side. For the common benchmark, implement the single tool-using agent baseline and inspect actual saved state alongside the supplied checker. For custom cases, fix source-backed labels before testing. Score claim support separately from whole-workflow success.

**Explaining a difference.** First hold the source packet fixed and change the model. Then hold the model fixed and change the retrieval strategy. Save the selected resource, search terms, returned passage IDs and versions, verifier concern, follow-up, answer revision, stop decision and cost. If a follow-up surfaces a previously missing exception, the trace supports that specific explanation. If both runs already saw the exception, inspect claim use and citation support. Limit conclusions to the observed trials. Do not infer a model's private reasoning or declare a winner before results exist.

**Delivery priority.** Demonstrate one continuous workflow first: initial brief, revised evidence, selective repair, current approval, interrupted sandbox write, restart and verified final state. Use Git for source, configuration, setup instructions and reviewed results. Fetch named models separately through Ollama. Record model digests and keep raw client traces under controlled access.

**Decision log.** Add new project ideas here as proposals with their intended benefit, the comparison that would test them and the eventual decision. Keep assignment requirements, proposed designs, implemented behavior and measured results distinguishable.

### Implemented local demo

The custom Matter Desk frontend and command-line workspace share SQLite state and enforce actor-scoped document retrieval. The operator can advance supplied events, inspect documents and activity, ask a local model, and inspect the saved reminder. A replay check reopened storage after each event and verified the final reminder count, separate-matter view and client action visibility. This check used ordered event delivery. Milestone-driven execution and the independent common adapter remain separate requirements. The first adaptive research smoke test produced truncated JSON on redrafting; the code now records malformed output and can abstain on that step.

### Case workspace and benchmark follow-up

The signed-in role is simulated by the local operator. The current request is visible to its intended actor. A request can populate the question field, and the assistant routes it to permitted matter documents, public research or both. Saved reviews are scoped by actor. A revised source flags older responses for review. The calendar panel follows the recorded approval and shows the proposed time in India. Event advancement remains a manual demo control.

The initial Qwen3 8B checker run passed 3/12 baseline and 5/12 proposed full cases. Follow-up runs use deterministic field reconciliation to distinguish ordinary notice from exceptions, preserve lawyer and format facts, and read task ownership from saved state. These changes used development feedback from public cases. Label all later runs as post-fix and report the separate C10 and C12 repeats. The checker covers selected fields only.

## Measured outcomes and limitations

The local Ollama runtime reported 100% GPU placement for Qwen3 8B. Model training was unnecessary. Local inference uses compute and electricity. No per-token fee was paid and a defensible electricity estimate was unavailable. See the raw files for measured token counts and elapsed seconds.

- The 28 December post-fix common suite scored 6/12 baseline and 12/12 proposed. Both passed each of the two repeat cases 3/3. These are public regression checks after targeted corrections. The original Qwen3 runs scored 3/12 and 5/12. The common adapter uses a simplified model and storage path. Inspect the separate story replay to assess the interactive workflow.
- The connected replay ran 16 fresh workers against shared storage. A revised notice expired the first approval. The ledger contained one reminder after the simulated timeout and duplicate delivery. The first client answer confused an outstanding invoice with a commitment to send documents. A scoped lookup now quotes the matching meeting line and update. The rerun confirmed the April 10 commitment. The lookup is specific to this fictional client and English wording.
- Q1 investigation. Hypothesis: parallel independent lookups reduce elapsed time. Hold Qwen3, evidence, reviewer and limits fixed. On the post-fix petition and combined dispute questions, parallel took 14.37 and 16.18 seconds versus sequential 15.93 and 18.12. Each had one trial. Inspect actual overlap before attributing any time difference to concurrency. Both selected an unnecessary court resource on the petition. Keep an inexpensive single-agent option for simple requests.
- Q10 investigation. Hypothesis: checking stored effects and prior actions detects hidden failures. On two recorded effect traces with three injected failure variants each, outcome-only caught 2/6, state-aware 4/6 and history-aware 6/6 with zero flags on the two unchanged examples. This is a narrow test of known fault types. Retain ledger and trace checks alongside outcome scoring.
- In the reduced-budget routing rerun, skipping the extra verifier reduced model calls from three to two. All emitted source keys resolved on the two rerun questions. Passage entailment still needs independent review. The first run truncated two answers. The rerun used a shorter requested answer and more output headroom.
- On the earlier six Qwen2.5-VL 3B research traces, the Qwen3 judge accepted zero of nine unsupported claims and rejected all nine supported claims. That failure makes an all-reject judge unsuitable for approving research. These are repeated assessments of six distinct claim labels across three strategies. Exact citation matches, missing evidence and claim decisions appear in separate audit files.
- The Qwen3 prompt candidate tied the static prompt on development fields. The optimizer retained the original prompt and rejected a deliberately degraded version. All three conditions missed both source IDs on the two synthetic final cases. The four memory policies scored 0, 4, 4 and 4 fields out of six for recent, full history, current and selective context. These small studies do not establish performance on unseen legal matters.

### Follow-up evidence

A post-fix evaluator searched the court corpus separately for each tested claim. It matched all six supplied labels across the three repeated sets (9 supported decisions and 9 unsupported decisions). All three sets reused the same six claims and the follow-up search replaced the earlier retrieval packet. Treat this as one diagnostic comparison of retrieval inputs. It cannot rank the three research strategies. The live adaptive path also checked three generated findings on each of R01 and R02 and accepted all six. Those six generated claims lack independent human support labels.

Across two separate recovery scenarios for each workflow policy the stored action matched the current approval in 6/6 runs. The prior unrelated item was preserved in all three runs where one existed. A saved source-key lesson transferred to two unfamiliar examples without changing key accuracy (2/2 with and without) and added 16 input tokens to each. The workspace deletion check verified that an unrelated actor could not delete a review and that the owner's deletion persisted after reopening.

### Completed local model comparison

All five models finished both pilot cases. Qwen3 matched 6/6 fields, Granite 5/6, Nemotron 4/6, Llama 3/6 and Gemma 2/6. Use Qwen3 for the demo. The small pilot includes field-format failures. See RESULTS.md and results/pilot.html for details.
