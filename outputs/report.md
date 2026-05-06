# Weka AI Spend Intelligence Report

_Generated: 2026-05-06 09:35 UTC_

## Executive Summary

- **Findings detected:** 3
- **Total projected monthly spend analyzed:** $0.09
- **Total estimated monthly savings:** $0.08
- **Highest-value finding:** `email-classifier` — $0.05/month

> **Note:** All findings are estimates based on token usage and published model pricing.
> Stage 2 quality evaluation (quality_evaluator.py) must validate each finding
> before switching production traffic to the recommended model.

## Findings Summary

| Waste Category | Feature | Task | Current Model | Recommended Model | Monthly Savings | Savings % | Confidence |
|---|---|---|---|---|---|---|---|
| model_overkill | `email-classifier` | classification | `claude-opus-4-7` | `claude-sonnet` | $0.05 | 80.1% | High (1.00) |
| model_overkill | `entity-tagger` | entity_extraction | `gpt-4o` | `gpt-4o-mini` | $0.01 | 96.6% | High (1.00) |
| model_overkill | `sentiment-analyzer` | sentiment_analysis | `gpt-4o` | `gpt-4o-mini` | $0.01 | 97.0% | High (1.00) |

## Detailed Findings

### Finding 1: Model Overkill

- **Feature:** `email-classifier`
- **Task:** classification
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events affected:** 10
- **Projected monthly cost:** $0.07
- **Projected cost if downgraded:** $0.01
- **Estimated monthly savings:** $0.05
- **Savings percentage:** 80.1%
- **Confidence:** High (1.00)

**Why this was flagged:**

- task_type 'classification' is low-complexity
- avg output is 33 tokens (≤150 threshold)
- avg input is 290 tokens (≤500 threshold)

**Recommendation:**

Test the recommended cheaper model on a representative sample before switching production traffic.

### Finding 2: Model Overkill

- **Feature:** `entity-tagger`
- **Task:** entity_extraction
- **Current model:** `gpt-4o`
- **Recommended model:** `gpt-4o-mini`
- **Events affected:** 6
- **Projected monthly cost:** $0.01
- **Projected cost if downgraded:** $0.00
- **Estimated monthly savings:** $0.01
- **Savings percentage:** 96.6%
- **Confidence:** High (1.00)

**Why this was flagged:**

- task_type 'entity_extraction' is low-complexity
- avg output is 45 tokens (≤150 threshold)
- avg input is 362 tokens (≤500 threshold)

**Recommendation:**

Test the recommended cheaper model on a representative sample before switching production traffic.

### Finding 3: Model Overkill

- **Feature:** `sentiment-analyzer`
- **Task:** sentiment_analysis
- **Current model:** `gpt-4o`
- **Recommended model:** `gpt-4o-mini`
- **Events affected:** 8
- **Projected monthly cost:** $0.01
- **Projected cost if downgraded:** $0.00
- **Estimated monthly savings:** $0.01
- **Savings percentage:** 97.0%
- **Confidence:** High (1.00)

**Why this was flagged:**

- task_type 'sentiment_analysis' is low-complexity
- avg output is 16 tokens (≤150 threshold)
- avg input is 202 tokens (≤500 threshold)

**Recommendation:**

Test the recommended cheaper model on a representative sample before switching production traffic.
