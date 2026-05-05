# AI Waste Detection Report

**Total monthly cost at risk: $2.51**  
**Findings: 15**

---

## 1. Agent Spend Ceiling Absence

| Field | Value |
|---|---|
| **Affected** | `/api/agent-research [3 loops]` |
| **Monthly cost impact** | $1.28 |
| **Confidence** | 95% |

**Recommendation:** Add a spend ceiling to all agent loops on '/api/agent-research'. 3 active loops have no ceiling configured. Set max_tokens per step and a loop-level budget guard. At current volume, a single runaway loop would cost ~$0.28 before it would be caught manually.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "loop_id": "loop_001",
    "turns": 6,
    "loop_cost_usd": 0.2824,
    "has_spend_ceiling": false
  },
  {
    "loop_id": "loop_002",
    "turns": 6,
    "loop_cost_usd": 0.2706,
    "has_spend_ceiling": false
  },
  {
    "loop_id": "loop_003",
    "turns": 6,
    "loop_cost_usd": 0.2837,
    "has_spend_ceiling": false
  }
]
```

## 2. Batch vs Real-Time Mismatch

| Field | Value |
|---|---|
| **Affected** | `/api/analyze-report [analysis]` |
| **Monthly cost impact** | $0.34 |
| **Confidence** | 80% |

**Recommendation:** Migrate '/api/analyze-report' (analysis) to the Anthropic Message Batches API. 15 real-time calls over the observation window could be batched for a 50% cost reduction (saving ~$0.34/month). Batch results are typically available within 24 hours.

**Evidence** (5 event(s) sampled):

```json
[
  {
    "request_id": "req_053",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.02835,
    "is_batch": false,
    "task_type": "analysis"
  },
  {
    "request_id": "req_054",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.02943,
    "is_batch": false,
    "task_type": "analysis"
  },
  {
    "request_id": "req_055",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.027,
    "is_batch": false,
    "task_type": "analysis"
  }
]
```

## 3. Context Window Inflation

| Field | Value |
|---|---|
| **Affected** | `/api/analyze-report [analysis]` |
| **Monthly cost impact** | $0.29 |
| **Confidence** | 86% |

**Recommendation:** Audit context assembly for '/api/analyze-report' (analysis). Average input is 9,240 tokens vs expected ceiling of 5,000 tokens (1.8x). Trim system prompts, use retrieval-augmented excerpts, and prune conversation history to reduce context bloat.

**Evidence** (5 event(s) sampled):

```json
[
  {
    "request_id": "req_066",
    "model": "claude-sonnet-4-6",
    "input_tokens": 11500,
    "output_tokens": 155,
    "cost_usd": 0.036825,
    "ceiling": 5000
  },
  {
    "request_id": "req_056",
    "model": "claude-sonnet-4-6",
    "input_tokens": 11200,
    "output_tokens": 160,
    "cost_usd": 0.03576,
    "ceiling": 5000
  },
  {
    "request_id": "req_062",
    "model": "claude-sonnet-4-6",
    "input_tokens": 10800,
    "output_tokens": 165,
    "cost_usd": 0.03495,
    "ceiling": 5000
  }
]
```

## 4. Batch vs Real-Time Mismatch

| Field | Value |
|---|---|
| **Affected** | `/api/generate-report [report_generation]` |
| **Monthly cost impact** | $0.27 |
| **Confidence** | 80% |

**Recommendation:** Migrate '/api/generate-report' (report_generation) to the Anthropic Message Batches API. 15 real-time calls over the observation window could be batched for a 50% cost reduction (saving ~$0.27/month). Batch results are typically available within 24 hours.

**Evidence** (5 event(s) sampled):

```json
[
  {
    "request_id": "req_086",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.02265,
    "is_batch": false,
    "task_type": "report_generation"
  },
  {
    "request_id": "req_087",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.0246,
    "is_batch": false,
    "task_type": "report_generation"
  },
  {
    "request_id": "req_088",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.02355,
    "is_batch": false,
    "task_type": "report_generation"
  }
]
```

## 5. Batch vs Real-Time Mismatch

| Field | Value |
|---|---|
| **Affected** | `/api/summarize [summarization]` |
| **Monthly cost impact** | $0.12 |
| **Confidence** | 80% |

**Recommendation:** Migrate '/api/summarize' (summarization) to the Anthropic Message Batches API. 15 real-time calls over the observation window could be batched for a 50% cost reduction (saving ~$0.12/month). Batch results are typically available within 24 hours.

**Evidence** (5 event(s) sampled):

```json
[
  {
    "request_id": "req_026",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.01104,
    "is_batch": false,
    "task_type": "summarization"
  },
  {
    "request_id": "req_027",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.01104,
    "is_batch": false,
    "task_type": "summarization"
  },
  {
    "request_id": "req_028",
    "model": "claude-sonnet-4-6",
    "cost_usd": 0.01104,
    "is_batch": false,
    "task_type": "summarization"
  }
]
```

## 6. Model Overkill

| Field | Value |
|---|---|
| **Affected** | `/api/classify [claude-opus-4-7]` |
| **Monthly cost impact** | $0.11 |
| **Confidence** | 90% |

**Recommendation:** Migrate '/api/classify' (classification) from claude-opus-4-7 to claude-haiku-4-5-20251001. Quality variance is within the 5%% threshold for this task type. Projected monthly saving: $0.11.

**Evidence** (5 event(s) sampled):

```json
[
  {
    "request_id": "req_001",
    "model": "claude-opus-4-7",
    "task_type": "classification",
    "cost_usd": 0.00402,
    "input_tokens": 148,
    "output_tokens": 24
  },
  {
    "request_id": "req_002",
    "model": "claude-opus-4-7",
    "task_type": "classification",
    "cost_usd": 0.00393,
    "input_tokens": 152,
    "output_tokens": 22
  },
  {
    "request_id": "req_003",
    "model": "claude-opus-4-7",
    "task_type": "classification",
    "cost_usd": 0.004125,
    "input_tokens": 145,
    "output_tokens": 26
  }
]
```

## 7. Prompt Cache Miss

| Field | Value |
|---|---|
| **Affected** | `/api/summarize [hash:ph_sum_001]` |
| **Monthly cost impact** | $0.02 |
| **Confidence** | 75% |

**Recommendation:** Enable prompt caching on '/api/summarize'. Prompt hash 'ph_sum_001' was called 3 times without a cache hit, paying full input price each time. Cache reads cost ~10% of base input price.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_026",
    "timestamp": "2026-04-05 08:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1980,
    "cost_usd": 0.01104,
    "cached": false
  },
  {
    "request_id": "req_027",
    "timestamp": "2026-04-08 09:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1980,
    "cost_usd": 0.01104,
    "cached": false
  },
  {
    "request_id": "req_028",
    "timestamp": "2026-04-12 10:30:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1980,
    "cost_usd": 0.01104,
    "cached": false
  }
]
```

## 8. Prompt Cache Miss

| Field | Value |
|---|---|
| **Affected** | `/api/summarize [hash:ph_sum_002]` |
| **Monthly cost impact** | $0.02 |
| **Confidence** | 75% |

**Recommendation:** Enable prompt caching on '/api/summarize'. Prompt hash 'ph_sum_002' was called 3 times without a cache hit, paying full input price each time. Cache reads cost ~10% of base input price.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_029",
    "timestamp": "2026-04-06 11:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 2150,
    "cost_usd": 0.01185,
    "cached": false
  },
  {
    "request_id": "req_030",
    "timestamp": "2026-04-10 14:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 2150,
    "cost_usd": 0.01185,
    "cached": false
  },
  {
    "request_id": "req_031",
    "timestamp": "2026-04-16 08:30:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 2150,
    "cost_usd": 0.01185,
    "cached": false
  }
]
```

## 9. Prompt Cache Miss

| Field | Value |
|---|---|
| **Affected** | `/api/summarize [hash:ph_sum_003]` |
| **Monthly cost impact** | $0.02 |
| **Confidence** | 75% |

**Recommendation:** Enable prompt caching on '/api/summarize'. Prompt hash 'ph_sum_003' was called 3 times without a cache hit, paying full input price each time. Cache reads cost ~10% of base input price.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_032",
    "timestamp": "2026-04-07 10:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1870,
    "cost_usd": 0.01041,
    "cached": false
  },
  {
    "request_id": "req_033",
    "timestamp": "2026-04-13 13:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1870,
    "cost_usd": 0.01041,
    "cached": false
  },
  {
    "request_id": "req_034",
    "timestamp": "2026-04-19 09:15:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1870,
    "cost_usd": 0.01041,
    "cached": false
  }
]
```

## 10. Prompt Cache Miss

| Field | Value |
|---|---|
| **Affected** | `/api/summarize [hash:ph_sum_004]` |
| **Monthly cost impact** | $0.02 |
| **Confidence** | 75% |

**Recommendation:** Enable prompt caching on '/api/summarize'. Prompt hash 'ph_sum_004' was called 3 times without a cache hit, paying full input price each time. Cache reads cost ~10% of base input price.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_035",
    "timestamp": "2026-04-09 11:30:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 2050,
    "cost_usd": 0.0114,
    "cached": false
  },
  {
    "request_id": "req_036",
    "timestamp": "2026-04-15 15:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 2050,
    "cost_usd": 0.0114,
    "cached": false
  },
  {
    "request_id": "req_037",
    "timestamp": "2026-04-22 10:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 2050,
    "cost_usd": 0.0114,
    "cached": false
  }
]
```

## 11. Prompt Cache Miss

| Field | Value |
|---|---|
| **Affected** | `/api/summarize [hash:ph_sum_005]` |
| **Monthly cost impact** | $0.02 |
| **Confidence** | 75% |

**Recommendation:** Enable prompt caching on '/api/summarize'. Prompt hash 'ph_sum_005' was called 3 times without a cache hit, paying full input price each time. Cache reads cost ~10% of base input price.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_038",
    "timestamp": "2026-04-11 09:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1950,
    "cost_usd": 0.0108,
    "cached": false
  },
  {
    "request_id": "req_039",
    "timestamp": "2026-04-17 11:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1950,
    "cost_usd": 0.0108,
    "cached": false
  },
  {
    "request_id": "req_040",
    "timestamp": "2026-04-24 14:00:00+00:00",
    "model": "claude-sonnet-4-6",
    "input_tokens": 1950,
    "cost_usd": 0.0108,
    "cached": false
  }
]
```

## 12. Embedding Redundancy

| Field | Value |
|---|---|
| **Affected** | `/api/embed [hash:ph_emb_001]` |
| **Monthly cost impact** | $0.00 |
| **Confidence** | 80% |

**Recommendation:** Cache embedding vectors for '/api/embed'. Content hash 'ph_emb_001' was embedded 3 times (2 redundant calls). Store vectors in a vector DB or object cache keyed by content hash.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_041",
    "timestamp": "2026-04-05 09:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 480,
    "cost_usd": 0.000416
  },
  {
    "request_id": "req_042",
    "timestamp": "2026-04-09 10:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 480,
    "cost_usd": 0.000416
  },
  {
    "request_id": "req_043",
    "timestamp": "2026-04-14 11:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 480,
    "cost_usd": 0.000416
  }
]
```

## 13. Embedding Redundancy

| Field | Value |
|---|---|
| **Affected** | `/api/embed [hash:ph_emb_002]` |
| **Monthly cost impact** | $0.00 |
| **Confidence** | 80% |

**Recommendation:** Cache embedding vectors for '/api/embed'. Content hash 'ph_emb_002' was embedded 3 times (2 redundant calls). Store vectors in a vector DB or object cache keyed by content hash.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_044",
    "timestamp": "2026-04-06 10:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 520,
    "cost_usd": 0.000448
  },
  {
    "request_id": "req_045",
    "timestamp": "2026-04-11 09:30:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 520,
    "cost_usd": 0.000448
  },
  {
    "request_id": "req_046",
    "timestamp": "2026-04-18 14:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 520,
    "cost_usd": 0.000448
  }
]
```

## 14. Embedding Redundancy

| Field | Value |
|---|---|
| **Affected** | `/api/embed [hash:ph_emb_003]` |
| **Monthly cost impact** | $0.00 |
| **Confidence** | 80% |

**Recommendation:** Cache embedding vectors for '/api/embed'. Content hash 'ph_emb_003' was embedded 3 times (2 redundant calls). Store vectors in a vector DB or object cache keyed by content hash.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_047",
    "timestamp": "2026-04-07 11:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 460,
    "cost_usd": 0.0004
  },
  {
    "request_id": "req_048",
    "timestamp": "2026-04-13 10:30:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 460,
    "cost_usd": 0.0004
  },
  {
    "request_id": "req_049",
    "timestamp": "2026-04-20 09:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 460,
    "cost_usd": 0.0004
  }
]
```

## 15. Embedding Redundancy

| Field | Value |
|---|---|
| **Affected** | `/api/embed [hash:ph_emb_004]` |
| **Monthly cost impact** | $0.00 |
| **Confidence** | 80% |

**Recommendation:** Cache embedding vectors for '/api/embed'. Content hash 'ph_emb_004' was embedded 3 times (2 redundant calls). Store vectors in a vector DB or object cache keyed by content hash.

**Evidence** (3 event(s) sampled):

```json
[
  {
    "request_id": "req_050",
    "timestamp": "2026-04-08 08:30:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 500,
    "cost_usd": 0.000432
  },
  {
    "request_id": "req_051",
    "timestamp": "2026-04-15 11:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 500,
    "cost_usd": 0.000432
  },
  {
    "request_id": "req_052",
    "timestamp": "2026-04-23 13:00:00+00:00",
    "model": "claude-haiku-4-5-20251001",
    "input_tokens": 500,
    "cost_usd": 0.000432
  }
]
```
