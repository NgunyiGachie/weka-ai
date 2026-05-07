# GetWeka AI Spend Intelligence Report

_Generated: 2026-05-07 09:07 UTC_

## Executive Summary

- **Findings detected:** 8
- **Total projected monthly spend analyzed:** $49.06
- **Total estimated monthly savings:** $39.92
- **Total estimated annual savings:** $479.08
- **Highest-value finding:** `email-classifier` — $11.69/month

**Provider spend distribution (analyzed findings):**

- Anthropic: 90.3%
- OpenAI: 8.1%
- Google: 1.6%

> **Note:** Findings are statistical estimates derived from token usage patterns
> and published model pricing. Stage 2 quality evaluation (quality_evaluator.py)
> must confirm model equivalence before any routing changes are made.

## Findings Summary

| Waste Category | Feature | Task | Current Model | Recommended Model | Monthly Savings | Savings % | Confidence |
|---|---|---|---|---|---|---|---|
| model_overkill | `email-classifier` | classification | `claude-opus-4-7` | `claude-sonnet` | $11.69 | 80.0% | High (0.85) |
| model_overkill | `entity-tagger` | entity_extraction | `claude-opus-4-7` | `claude-sonnet` | $10.11 | 80.0% | High (0.85) |
| model_overkill | `review-sentiment` | sentiment_analysis | `claude-opus-4-7` | `claude-sonnet` | $8.53 | 80.0% | High (0.85) |
| model_overkill | `fraud-review` | classification | `gpt-4o-2024-05-13` | `gpt-4o-mini` | $3.01 | 96.8% | High (0.80) |
| model_overkill | `content-tagger` | tagging | `claude-opus-4-7` | `claude-sonnet` | $2.74 | 80.0% | High (0.85) |
| model_overkill | `keyword-flagging` | keyword_extraction | `claude-opus-4-7` | `claude-sonnet` | $2.37 | 80.0% | High (0.85) |
| model_overkill | `customer-routing` | routing | `gpt-4o-2024-05-13` | `gpt-4o-mini` | $0.84 | 96.8% | High (0.85) |
| model_overkill | `intent-labeler` | intent_detection | `gemini-ultra-1.0` | `gemini-pro` | $0.64 | 81.0% | High (0.85) |

## Detailed Findings

### Finding 1: Model Overkill

- **Feature:** `email-classifier`
- **Task:** classification
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 430
- **Input tokens analyzed:** 158,306
- **Output tokens analyzed:** 13,788
- **Projected monthly cost:** $14.61
- **Projected cost if downgraded:** $2.92
- **Estimated monthly savings:** $11.69
- **Estimated annual savings:** $140.24
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'classification' is low-complexity
- avg output is 32 tokens (≤150 threshold)
- avg input is 368 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 2: Model Overkill

- **Feature:** `entity-tagger`
- **Task:** entity_extraction
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 289
- **Input tokens analyzed:** 130,169
- **Output tokens analyzed:** 13,271
- **Projected monthly cost:** $12.63
- **Projected cost if downgraded:** $2.53
- **Estimated monthly savings:** $10.11
- **Estimated annual savings:** $121.28
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'entity_extraction' is low-complexity
- avg output is 46 tokens (≤150 threshold)
- avg input is 450 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 3: Model Overkill

- **Feature:** `review-sentiment`
- **Task:** sentiment_analysis
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 360
- **Input tokens analyzed:** 131,120
- **Output tokens analyzed:** 6,965
- **Projected monthly cost:** $10.67
- **Projected cost if downgraded:** $2.13
- **Estimated monthly savings:** $8.53
- **Estimated annual savings:** $102.41
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'sentiment_analysis' is low-complexity
- avg output is 19 tokens (≤150 threshold)
- avg input is 364 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 4: Model Overkill

- **Feature:** `fraud-review`
- **Task:** classification
- **Current model:** `gpt-4o-2024-05-13`
- **Recommended model:** `gpt-4o-mini`
- **Events analyzed:** 229
- **Input tokens analyzed:** 121,631
- **Output tokens analyzed:** 7,821
- **Projected monthly cost:** $3.11
- **Projected cost if downgraded:** $0.10
- **Estimated monthly savings:** $3.01
- **Estimated annual savings:** $36.13
- **Savings percentage:** 96.8%
- **Stage 1 confidence:** High (0.80)

**Confidence drivers (Stage 1 signals):**

- task_type 'classification' is low-complexity
- avg output is 34 tokens (≤150 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 5: Model Overkill

- **Feature:** `content-tagger`
- **Task:** tagging
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 172
- **Input tokens analyzed:** 36,094
- **Output tokens analyzed:** 3,419
- **Projected monthly cost:** $3.42
- **Projected cost if downgraded:** $0.68
- **Estimated monthly savings:** $2.74
- **Estimated annual savings:** $32.82
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'tagging' is low-complexity
- avg output is 20 tokens (≤150 threshold)
- avg input is 210 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 6: Model Overkill

- **Feature:** `keyword-flagging`
- **Task:** keyword_extraction
- **Current model:** `claude-opus-4-7`
- **Recommended model:** `claude-sonnet`
- **Events analyzed:** 92
- **Input tokens analyzed:** 28,377
- **Output tokens analyzed:** 3,544
- **Projected monthly cost:** $2.96
- **Projected cost if downgraded:** $0.59
- **Estimated monthly savings:** $2.37
- **Estimated annual savings:** $28.45
- **Savings percentage:** 80.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'keyword_extraction' is low-complexity
- avg output is 39 tokens (≤150 threshold)
- avg input is 308 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 7: Model Overkill

- **Feature:** `customer-routing`
- **Task:** routing
- **Current model:** `gpt-4o-2024-05-13`
- **Recommended model:** `gpt-4o-mini`
- **Events analyzed:** 192
- **Input tokens analyzed:** 33,032
- **Output tokens analyzed:** 2,444
- **Projected monthly cost:** $0.86
- **Projected cost if downgraded:** $0.03
- **Estimated monthly savings:** $0.84
- **Estimated annual savings:** $10.05
- **Savings percentage:** 96.8%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'routing' is low-complexity
- avg output is 13 tokens (≤150 threshold)
- avg input is 172 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.

### Finding 8: Model Overkill

- **Feature:** `intent-labeler`
- **Task:** intent_detection
- **Current model:** `gemini-ultra-1.0`
- **Recommended model:** `gemini-pro`
- **Events analyzed:** 107
- **Input tokens analyzed:** 21,290
- **Output tokens analyzed:** 1,693
- **Projected monthly cost:** $0.79
- **Projected cost if downgraded:** $0.15
- **Estimated monthly savings:** $0.64
- **Estimated annual savings:** $7.69
- **Savings percentage:** 81.0%
- **Stage 1 confidence:** High (0.85)

**Confidence drivers (Stage 1 signals):**

- task_type 'intent_detection' is low-complexity
- avg output is 16 tokens (≤150 threshold)
- avg input is 199 tokens (≤500 threshold)

**Next step:**

Run Stage 2 quality evaluation to verify the recommended model produces equivalent output on a representative sample before changing routing.
