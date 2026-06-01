# GetWeka AI Observability Report

_Generated: 2026-06-01 09:30 UTC_

## Executive Summary

- **Observability findings detected:** 3
- **Language pairs analyzed:** 3
- **Highest-severity finding:** English-Swahili dominates at 73.2%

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
| Workload Concentration | `English-Swahili` | High | English-Swahili dominates at 73.2% |
| Confidence Anomaly | `English-Somali` | Medium | English-Somali mean confidence 0.72 |
| Routing Asymmetry | `English->Swahili` | Medium | 52x asymmetry |

## Detailed Findings

### Finding 1: Workload Concentration

- **Provider:** daraja
- **Language pair / direction:** `English-Swahili`
- **Severity:** High

**Signals:**

- test reason

**Metrics:**

- **Dominant pair:** `English-Swahili`
- **Dominant share:** 73.2%
- **Total events:** 71

**Volume distribution:**

  - `English-Swahili`: 73.2%

**Next step:**

Audit whether the dominant language pair is genuinely representative of the intended workload, or an artefact of a single high-volume integration. Consider rate limits, request batching, or model fallbacks scoped to this pair.

### Finding 2: Confidence Anomaly

- **Provider:** daraja
- **Language pair / direction:** `English-Somali`
- **Severity:** Medium

**Signals:**

- below threshold

**Metrics:**

- **Flagged pair:** `English-Somali`

**Per-pair confidence stats:**

  - `English-Somali`: mean 0.720 | median 0.715 | p5 0.680 | n=8

**Next step:**

Sample low-confidence translations for human review. Investigate whether the model lacks training coverage for this language pair or whether the source content is out-of-domain. Consider a model swap or post-processing filter for this pair.

### Finding 3: Routing Asymmetry

- **Provider:** daraja
- **Language pair / direction:** `English->Swahili`
- **Severity:** Medium

**Signals:**

- 52:1 ratio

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
