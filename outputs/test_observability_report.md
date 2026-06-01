# GetWeka AI Observability Report

_Generated: 2026-06-01 09:43 UTC_

## Executive Summary

- **Observability findings detected:** 3
- **Language pairs analyzed:** 3
- **Highest-severity finding:** English-Swahili dominates at 73.2% of volume (52 of 71 events)

**Findings by type:**

- **Workload Concentration:** 1
- **Confidence Anomaly:** 1
- **Routing Asymmetry:** 1

> **Note:** Observability findings surface workload, quality, and routing
> intelligence. They are not cost estimates. No dollar figures appear in
> this report by design.

## Findings Summary

| Finding Type | Language Pair | Severity | Summary |
|---|---|---|---|
| Workload Concentration | `English-Swahili` | High | English-Swahili dominates at 73.2% of volume (52 of 71 events) |
| Confidence Anomaly | `English-Somali` | Medium | English-Somali mean confidence 0.72 across 8 events (threshold: 0.8) |
| Routing Asymmetry | `English->Swahili` | Medium | English->Swahili traffic is 52x the reverse (52 vs 1) — partial_bidirectional |

## Detailed Findings

### Finding 1: Workload Concentration

- **Provider:** daraja
- **Language pair / direction:** `English-Swahili`
- **Severity:** High

**Signals:**

- English-Swahili accounts for 73.2% of translation volume
- single-pair dependency creates model-incident fragility
- share exceeds 70% — consider diversifying workload or adding redundancy

**Metrics:**

- **Dominant pair:** `English-Swahili`
- **Dominant share:** 73.2%
- **Total events:** 71

**Volume distribution:**

  - `English-Swahili`: 73.2%
  - `English-Somali`: 11.3%
  - `English-Yoruba`: 8.5%
  - `English-Creole`: 5.6%
  - `Swahili-English`: 1.4%

**Next step:**

Audit whether the dominant language pair is genuinely representative of the intended workload, or an artefact of a single high-volume integration. Consider rate limits, request batching, or model fallbacks scoped to this pair.

### Finding 2: Confidence Anomaly

- **Provider:** daraja
- **Language pair / direction:** `English-Somali`
- **Severity:** Medium

**Signals:**

- English-Somali mean confidence 0.72 (below 0.8 threshold)
- you pay full rate for uncertain output

**Metrics:**

- **Flagged pair:** `English-Somali`

**Per-pair confidence stats:**

  - `English-Somali`: mean 0.718 | median 0.715 | p5 0.683 | n=8
  - `English-Swahili`: mean 0.932 | median 0.950 | p5 0.880 | n=52
  - `English-Yoruba`: mean 0.895 | median 0.895 | p5 0.873 | n=6

**Next step:**

Sample low-confidence translations for human review. Investigate whether the model lacks training coverage for this language pair or whether the source content is out-of-domain. Consider a model swap or post-processing filter for this pair.

### Finding 3: Routing Asymmetry

- **Provider:** daraja
- **Language pair / direction:** `English->Swahili`
- **Severity:** Medium

**Signals:**

- English->Swahili runs 52:1 against reverse direction (ratio 52.0x)
- broadcast pattern — candidate for batching and caching

**Metrics:**

- **Direction:** `English->Swahili`
- **Forward calls:** 52
- **Reverse calls:** 1
- **Ratio:** 52.0x
- **Classification:** partial_bidirectional

**Next step:**

Confirm the asymmetry is intentional (broadcast use-case) and not a misconfigured bidirectional workflow. If broadcast is intentional, evaluate pre-translation caching for high-frequency source phrases to reduce redundant API calls.

---

> **About observability findings:** These findings surface workload,
> quality, and routing intelligence. They are not cost estimates.
> Cost analysis activates when per-request token telemetry becomes
> available (enterprise tier).
