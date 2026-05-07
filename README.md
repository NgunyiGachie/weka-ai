# GetWeka AI

**AI FinOps for LLM-powered products.**

GetWeka detects wasteful AI API spending in production usage logs — specifically the patterns where expensive flagship models are doing work that cheaper models handle just as well. It runs entirely offline, requires no additional APIs, and produces actionable engineering reports.

---

## The Problem

AI API costs compound faster than engineering teams expect. A product that starts at $2,000/month in LLM spend can reach $40,000/month within a year — not because the product grew 20×, but because routing decisions made during prototyping were never revisited.

The most common source of waste is **model overkill**: using `claude-opus` or `gpt-4o` for tasks that are structurally simple. Classification, sentiment labeling, entity tagging, intent routing — these tasks produce short, deterministic outputs. A flagship model adds latency and cost without improving the result. The cheaper model gets it right too.

This happens for a predictable reason: engineers pick a powerful model during development because it's reliable, the product ships, the routing never gets optimized, and the bill grows.

---

## Why This Is Hard to Catch Manually

Usage logs from OpenAI, Anthropic, and Google tell you what you spent. They don't tell you what you *could have* spent, or where the gap is. To find model overkill manually, an engineer would need to:

1. Group API calls by feature and task type
2. Identify which groups use flagship models on low-complexity work
3. Estimate what a cheaper model would have cost
4. Validate that the cheaper model's output quality is acceptable

GetWeka automates all four steps.

---

## Detection Philosophy

GetWeka uses a staged approach to avoid false positives and fabricated numbers.

```
Stage 1   →  Statistical heuristics (offline, fast)
Stage 1.5 →  Cost savings estimation (offline, deterministic)
Stage 2   →  Output quality validation (confirms the switch is safe)
```

**Stage 1 — Heuristic detection (`src/detection/heuristic.py`)**

Groups API calls by `(feature_tag, task_type, model)`. Flags groups where:
- A flagship model (`claude-opus`, `gpt-4o`, `gemini-ultra`) is in use
- The task type is structurally low-complexity (classification, sentiment analysis, entity extraction, tagging, routing, etc.)
- Token signals confirm the work is mechanical: short average outputs (≤150 tokens) or short average inputs (≤500 tokens)

Produces `OverkillCandidate` objects. Confidence is capped at **0.85** — Stage 1 is statistical only. A score of 1.0 at this stage would be misleading.

**Stage 1.5 — Savings estimation (`src/detection/model_overkill.py`)**

For each candidate, computes projected monthly cost at the current model and at the recommended cheaper model. Uses a pricing ratio approach against the already-projected cost so the day span does not need to be threaded through. Skips candidates when pricing is unknown for either model — fabricated numbers are worse than no number.

Produces `ModelOverkillFinding` objects with estimated monthly and annual savings.

**Stage 2 — Quality validation (`src/evaluation/quality_evaluator.py`)**

Takes a pair of actual outputs — one from the current model, one from the recommended cheaper model — and scores whether they are functionally equivalent. This is the gate that confirms a downgrade is *safe*, not just cheap.

The MVP evaluator is deterministic and offline: normalized text comparison for label tasks, Jaccard token overlap (with stopword filtering) for longer outputs. Designed to be replaced or supplemented by an LLM-as-judge scorer without changing the public interface.

---

## Architecture

![GetWeka pipeline architecture](assets/pipeline.png)

The pipeline is linear and stateless. Each stage receives a well-typed input and returns a well-typed output. No stage knows how its inputs were produced — the ingestion layer hands off plain dicts, the detection layer hands off dataclasses, the reporting layer receives only `FindingRecord` objects. Stage 2 (quality evaluation) is invoked separately, after findings are surfaced.

---

## Sample Report

Running the pipeline on a synthetic enterprise workload (5,000 events, 7-day window):

```
GetWeka analysis complete.
  Events loaded:          5,000
  Candidates detected:    8
  Findings generated:     8
  Estimated monthly savings: $39.92
  Findings JSON:          outputs/findings.json
  Report:                 outputs/report.md
```

**Executive Summary (from `outputs/report.md`):**

```
## Executive Summary

- Findings detected: 8
- Total projected monthly spend analyzed: $49.06
- Total estimated monthly savings: $39.92
- Total estimated annual savings: $479.08
- Highest-value finding: `email-classifier` — $11.69/month

Provider spend distribution (analyzed findings):
- Anthropic: 90.3%
- OpenAI: 8.1%
- Google: 1.6%
```

**Findings table:**

```
| Waste Category | Feature            | Task                | Current Model     | Recommended       | Savings  | Savings % | Confidence   |
|----------------|--------------------|---------------------|-------------------|-------------------|----------|-----------|--------------|
| model_overkill | email-classifier   | classification      | claude-opus-4-7   | claude-sonnet     | $11.69   | 80.0%     | High (0.85)  |
| model_overkill | entity-tagger      | entity_extraction   | claude-opus-4-7   | claude-sonnet     | $10.11   | 80.0%     | High (0.85)  |
| model_overkill | review-sentiment   | sentiment_analysis  | claude-opus-4-7   | claude-sonnet     | $8.53    | 80.0%     | High (0.85)  |
| model_overkill | fraud-review       | classification      | gpt-4o-2024-05-13 | gpt-4o-mini       | $3.01    | 96.8%     | High (0.80)  |
| model_overkill | content-tagger     | tagging             | claude-opus-4-7   | claude-sonnet     | $2.74    | 80.0%     | High (0.85)  |
| model_overkill | keyword-flagging   | keyword_extraction  | claude-opus-4-7   | claude-sonnet     | $2.37    | 80.0%     | High (0.85)  |
| model_overkill | customer-routing   | routing             | gpt-4o-2024-05-13 | gpt-4o-mini       | $0.84    | 96.8%     | High (0.85)  |
| model_overkill | intent-labeler     | intent_detection    | gemini-ultra-1.0  | gemini-pro        | $0.64    | 81.0%     | High (0.85)  |
```

**Detailed finding (excerpt):**

```
### Finding 1: Model Overkill

- Feature:                   email-classifier
- Task:                      classification
- Current model:             claude-opus-4-7
- Recommended model:         claude-sonnet
- Events analyzed:           430
- Input tokens analyzed:     158,306
- Projected monthly cost:    $14.61
- Projected cost downgraded: $2.92
- Estimated monthly savings: $11.69
- Estimated annual savings:  $140.24
- Savings percentage:        80.0%
- Stage 1 confidence:        High (0.85)

Confidence drivers (Stage 1 signals):
- task_type 'classification' is low-complexity
- avg output is 32 tokens (≤150 threshold)
- avg input is 368 tokens (≤500 threshold)

Next step:
Run Stage 2 quality evaluation to verify the recommended model produces
equivalent output on a representative sample before changing routing.
```

---

## Project Structure

```
src/
├── detection/
│   ├── heuristic.py          # Stage 1: rule-based candidate detection
│   └── model_overkill.py     # Stage 1.5: savings estimation
├── evaluation/
│   └── quality_evaluator.py  # Stage 2: output equivalence scoring
├── ingestion/
│   └── loader.py             # CSV/JSON log ingestion and normalization
├── reporting/
│   ├── findings.py           # FindingRecord schema and normalization
│   └── report_writer.py      # Markdown report generation
├── testing/
│   └── generate_synthetic_logs.py  # Synthetic workload generator
└── main.py                   # CLI pipeline orchestrator

data/
├── sample_usage_logs.csv           # 8,000-event sample dataset
└── generated/
    └── synthetic_usage_logs.csv    # Output from the generator

outputs/
├── findings.json   # Structured findings (machine-readable)
└── report.md       # Formatted report (human-readable)
```

---

## Quickstart

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

No external AI APIs are required to run the pipeline.

**2. Generate a synthetic dataset**

```bash
python src/testing/generate_synthetic_logs.py --events 5000
```

This produces `data/generated/synthetic_usage_logs.csv` with a realistic mix of wasteful routing, efficient routing, and legitimate high-cost workloads.

**3. Run the pipeline**

```bash
python src/main.py \
  --input data/generated/synthetic_usage_logs.csv \
  --day-span 7
```

`--day-span` tells the pipeline how many days the log window covers, used to project observed spend to a 30-day month.

**4. Read the report**

```bash
cat outputs/report.md
```

Or open `outputs/findings.json` for structured output.

**Input schema**

The pipeline accepts CSV or JSON files. Required fields:

| Field | Type | Description |
|---|---|---|
| `model` | string | Model identifier (e.g. `claude-opus-4-7`) |
| `task_type` | string | Task being performed (e.g. `classification`) |
| `feature_tag` | string | Application feature or route |
| `input_tokens` | int | Input token count |
| `output_tokens` | int | Output token count |
| `cost_usd` | float | Recorded cost for the call |

Additional fields (`request_id`, `timestamp`, `provider`) are accepted and passed through.

---

## Supported Providers and Models

GetWeka uses partial name matching, so versioned model identifiers (`claude-opus-4-7`, `gpt-4o-2024-05-13`) resolve correctly.

| Provider | Flagship | Mid | Economy |
|---|---|---|---|
| Anthropic | `claude-opus` | `claude-sonnet` | `claude-haiku` |
| OpenAI | `gpt-4o`, `gpt-4-turbo` | — | `gpt-4o-mini` |
| Google | `gemini-ultra` | `gemini-pro` | `gemini-flash` |

Pricing is a snapshot as of 2026-05 in `src/detection/model_overkill.py`. Update `MODEL_PRICING` to reflect current rates.

---

## Low-Complexity Task Types

Stage 1 flags groups where the task type is structurally deterministic. A correct classification label is a correct label regardless of which model produced it.

```
classification        sentiment_analysis    entity_extraction
keyword_extraction    intent_detection      routing
boolean_check         tagging
```

Tasks outside this set (`summarization`, `reasoning`, `analysis`, `longform_generation`) are not flagged even when a flagship model is used — the complexity of the task justifies the cost.

---

## Roadmap

The current release covers Stage 1 and Stage 1.5. Each stage is a self-contained module with a stable public interface.

**Near-term**

- **Stage 2 LLM-as-judge**: Replace the deterministic text similarity evaluator in `quality_evaluator.py` with a Claude-based rubric scorer. The public interface (`evaluate_output_pair` → `QualityEvaluationResult`) does not change.
- **Prompt cache miss detection**: Flag call groups where repetitive shared prefixes are not using provider prompt caching. High ROI for RAG pipelines and system-prompt-heavy applications.
- **Context window inflation**: Detect calls where the context window is significantly larger than the tokens actually consumed, indicating over-generous truncation limits.

**Medium-term**

- **Batch vs. real-time mismatch**: Identify workloads that use synchronous APIs for work that could run cheaper as async batch jobs (OpenAI Batch API, Anthropic Message Batches).
- **Embedding redundancy**: Detect repeated embedding calls on identical or near-identical inputs where caching would eliminate the spend.
- **Agent spend ceiling absence**: Flag agentic loops without token budgets or iteration limits that are accumulating unbounded cost.

**Infrastructure**

- Multi-run diffing: surface new findings and resolved findings across pipeline runs
- Provider API integration: pull usage logs directly from OpenAI, Anthropic, and Google dashboards
- Slack/email digest output in addition to Markdown

---

## Design Constraints

These are intentional, not oversights:

- **No fabricated numbers**: If pricing is unknown for a model, the finding is dropped. A missing finding is better than a wrong one.
- **Confidence capped at 0.85**: Stage 1 heuristics cannot reach 1.0. True confidence requires Stage 2 quality validation. A score of 1.0 before that gate would be misleading.
- **No external dependencies at detection time**: The full detection pipeline runs on standard Python with no API calls. Adding a dependency on an external service would make the tool unavailable when that service is down.
- **Stage separation is enforced**: `report_writer.py` only receives `FindingRecord` objects. It never imports from detection modules. This boundary is the reason the reporting layer can be modified without touching detection logic.
