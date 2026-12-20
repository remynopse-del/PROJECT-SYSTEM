# Multi-Session Learning Benchmark Scorer

**Status:** first deterministic evaluation component; not an autonomous learning agent.

## Purpose

`tools/learning_benchmark.py` scores results produced by an external agent runner. It provides a consistent way to compare memory strategies across multi-session tasks, especially when the task requires applying earlier experience to a later held-out task.

The scorer does not create memories, call an LLM, perform retrieval, train model weights or autonomously improve an agent. It checks and reports supplied predictions and episode IDs.

## Input format

One JSON object per line:

```json
{"task_id":"task-001","memory_strategy":"episodic","expected":"north","predicted":"north","available_episode_ids":["episode-1"],"retrieved_episode_ids":["episode-1"],"split":"held_out","baseline_predicted":"unknown","latency_ms":120,"input_tokens":80,"output_tokens":12}
{"task_id":"task-002","memory_strategy":"episodic","expected":"blue","predicted":"red","available_episode_ids":["episode-2"],"retrieved_episode_ids":["episode-2"],"split":"held_out","baseline_predicted":"blue","latency_ms":95,"input_tokens":70,"output_tokens":10}
```

Required fields:
- `task_id`: unique within a memory strategy.
- `memory_strategy`: the strategy being evaluated (for example, `none`, `episodic`, `procedural`, `hybrid`).
- `expected` and `predicted`: exact-match evaluation strings.
- `available_episode_ids`: experience records legitimately available to this task.

Optional fields:
- `retrieved_episode_ids`: records the agent actually retrieved.
- `split`: `train`, `development`, `held_out` or another named split.
- `baseline_predicted`: output from a no-memory or incumbent baseline on the same task.
- `latency_ms`, `input_tokens`, `output_tokens`: resource measures.

## Reported metrics

- **Accuracy:** exact-match task success.
- **Held-out accuracy:** exact-match success on tasks marked `held_out`.
- **Memory application rate:** fraction of tasks where at least one prior episode was retrieved.
- **Retrieval provenance rate:** fraction of retrieved IDs that were actually available to that task.
- **Negative transfer:** baseline-correct tasks made incorrect by the candidate strategy; the rate is the fraction of baseline-correct paired tasks that regress.
- **Accuracy delta:** candidate accuracy minus baseline accuracy on paired tasks.
- **Latency and token totals:** cost/efficiency measures.

The scorer intentionally reports separate metrics rather than a single blended score. A strategy that improves accuracy while retrieving unavailable or future episodes must not be treated as a valid improvement.

## Run

```bash
python tools/learning_benchmark.py path/to/results.jsonl
```

## Experimental rules

1. Freeze task definitions and episode availability before running candidates.
2. Ensure held-out tasks are not used to tune prompts, memory policies or retrieval parameters.
3. Use the same task IDs and task inputs for candidate and baseline runs.
4. Record model/provider, prompt, tool and dataset versions outside the scorer input manifest.
5. Use multiple seeds for stochastic agents and report each seed, not only the mean.
6. Include no-memory, episodic, procedural and hybrid strategies where relevant.
7. Inspect invalid retrievals and negative transfer before accepting an accuracy gain.
8. Keep raw run outputs and manifests so results can be reproduced.

## Limitations and next steps

- Exact string matching is intentionally simple. A future evaluator may support structured answers or human-reviewed semantic scoring, but must not silently replace exact-match metrics.
- The scorer cannot determine whether an answer is factually true beyond the expected answer supplied by the benchmark author.
- The scorer cannot establish causality from one run; controlled paired experiments and multiple seeds are required.
- It does not yet test delayed forgetting, contradictory memories, changed constraints or transfer across domains. Those are separate benchmark suites in the learning-lab roadmap.
- A candidate strategy is not automatically promoted. Review provenance, safety and regression results before integration.
