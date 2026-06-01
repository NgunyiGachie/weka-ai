# GetWeka AI Spend Intelligence Report

_Generated: 2026-06-01 09:33 UTC_

## Executive Summary

- **Findings detected:** 8
- **Total projected monthly spend analyzed:** $30.83
- **Total estimated monthly savings:** $25.43
- **Total estimated annual savings:** $305.19
- **Highest-value finding:** `email-classifier` — $9.55/month

**Provider spend distribution (analyzed findings):**

- Anthropic: 81.3%
- OpenAI: 14.3%
- Google: 4.3%

> **Note:** Findings are statistical estimates derived from token usage patterns
> and published model pricing. Stage 2 quality evaluation (quality_evaluator.py)
> must confirm model equivalence before any routing changes are made.

## Findings Summary

| Waste Category | Feature | Task | Current Model | Recommended Model | Monthly Savings | Savings % | Confidence |
|---|---|---|---|---|---|---|---|
| model_overkill | `email-classifier` | classification | `claude-opus-4-7` | `claude-sonnet` | $9.55 | 80.0% | High (0.80) |
| model_overkill | `entity-tagger` | entity_extraction | `claude-opus-4-7` | `claude-sonnet` | $7.88 | 80.0% | High (0.80) |
| model_overkill | `content-tagger` | tagging | `claude-opus-4-7` | `claude-sonnet` | $2.62 | 80.0% | High (0.85) |
| model_overkill | `intent-router` | intent_detection | `gpt-4o-2024-05-13` | `gpt-4o-mini` | $1.67 | 96.9% | High (0.85) |
| model_overkill | `sentiment-analyzer` | sentiment_analysis | `gpt-4o-2024-05-13` | `gpt-4o-mini` | $1.33 | 96.9% | High (0.85) |
| model_overkill | `keyword-extractor` | keyword_extraction | `gemini-ultra-1.0` | `gemini-pro` | $1.08 | 80.9% | High (0.80) |
| model_overkill | `routing-classifier` | routing | `gpt-4o-2024-05-13` | `gpt-4o-mini` | $0.68 | 96.9% | High (0.85) |
| model_overkill | `boolean-checker` | boolean_check | `gpt-4-turbo-2024-04-09` | `gpt-4o-mini` | $0.61 | 98.4% | High (0.85) |

## Detailed Findings

### Finding 1: Model Overkill

- **Feature:** `email-classifier`
- **Task:** classification
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 1,000
- **Input tokens analyzed:** 598,206
- **Output tokens analyzed:** 39,547
- **Projected monthly cost:** $11.94
- **Projected cost if downgraded:** $2.39
- **Estimated monthly savings:** $9.55
- **Estimated annual savings:** $114.62
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.80)

**Confidence drivers (Stage 1 signals):**

- task_type 'classification' is low-complexity
- avg output is 40 tokens (≤150 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 2: Model Overkill

- **Feature:** `entity-tagger`
- **Task:** entity_extraction
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 600
- **Input tokens analyzed:** 477,817
- **Output tokens analyzed:** 35,749
- **Projected monthly cost:** $9.85
- **Projected cost if downgraded:** $1.97
- **Estimated monthly savings:** $7.88
- **Estimated annual savings:** $94.54
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.80)

**Confidence drivers (Stage 1 signals):**

- task_type 'entity_extraction' is low-complexity
- avg output is 60 tokens (≤150 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 3: Model Overkill

- **Feature:** `content-tagger`
- **Task:** tagging
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 400
- **Input tokens analyzed:** 160,229
- **Output tokens analyzed:** 11,685
- **Projected monthly cost:** $3.28
- **Projected cost if downgraded:** $0.66
- **Estimated monthly savings:** $2.62
- **Estimated annual savings:** $31.49
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'tagging' is low-complexity
- avg output is 29 tokens (≤150 threshold)
- avg input is 401 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 4: Model Overkill

- **Feature:** `intent-router`
- **Task:** intent_detection
- **Current model:** `gpt-4o-2024-05-13`
- **Recommended model:** `gpt-4o-mini`
- **Events analyzed:** 1,500
- **Input tokens analyzed:** 302,194
- **Output tokens analyzed:** 14,151
- **Projected monthly cost:** $1.72
- **Projected cost if downgraded:** $0.05
- **Estimated monthly savings:** $1.67
- **Estimated annual savings:** $20.03
- **Savings percentage:** 96.9%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'intent_detection' is low-complexity
- avg output is 9 tokens (≤150 threshold)
- avg input is 201 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 5: Model Overkill

- **Feature:** `sentiment-analyzer`
- **Task:** sentiment_analysis
- **Current model:** `gpt-4o-2024-05-13`
- **Recommended model:** `gpt-4o-mini`
- **Events analyzed:** 800
- **Input tokens analyzed:** 239,879
- **Output tokens analyzed:** 11,629
- **Projected monthly cost:** $1.37
- **Projected cost if downgraded:** $0.04
- **Estimated monthly savings:** $1.33
- **Estimated annual savings:** $15.97
- **Savings percentage:** 96.9%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'sentiment_analysis' is low-complexity
- avg output is 15 tokens (≤150 threshold)
- avg input is 300 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 6: Model Overkill

- **Feature:** `keyword-extractor`
- **Task:** keyword_extraction
- **Current model:** `gemini-ultra-1.0`
- **Recommended model:** `gemini-pro`
- **Events analyzed:** 300
- **Input tokens analyzed:** 150,434
- **Output tokens analyzed:** 13,718
- **Projected monthly cost:** $1.34
- **Projected cost if downgraded:** $0.26
- **Estimated monthly savings:** $1.08
- **Estimated annual savings:** $13.01
- **Savings percentage:** 80.9%
- **Stage 1 confidence:** High (0.80)

**Confidence drivers (Stage 1 signals):**

- task_type 'keyword_extraction' is low-complexity
- avg output is 46 tokens (≤150 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 7: Model Overkill

- **Feature:** `routing-classifier`
- **Task:** routing
- **Current model:** `gpt-4o-2024-05-13`
- **Recommended model:** `gpt-4o-mini`
- **Events analyzed:** 500
- **Input tokens analyzed:** 124,379
- **Output tokens analyzed:** 5,630
- **Projected monthly cost:** $0.71
- **Projected cost if downgraded:** $0.02
- **Estimated monthly savings:** $0.68
- **Estimated annual savings:** $8.21
- **Savings percentage:** 96.9%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'routing' is low-complexity
- avg output is 11 tokens (≤150 threshold)
- avg input is 249 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 8: Model Overkill

- **Feature:** `boolean-checker`
- **Task:** boolean_check
- **Current model:** `gpt-4-turbo-2024-04-09`
- **Recommended model:** `gpt-4o-mini`
- **Events analyzed:** 350
- **Input tokens analyzed:** 51,601
- **Output tokens analyzed:** 3,450
- **Projected monthly cost:** $0.62
- **Projected cost if downgraded:** $0.01
- **Estimated monthly savings:** $0.61
- **Estimated annual savings:** $7.32
- **Savings percentage:** 98.4%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'boolean_check' is low-complexity
- avg output is 10 tokens (≤150 threshold)
- avg input is 147 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.
