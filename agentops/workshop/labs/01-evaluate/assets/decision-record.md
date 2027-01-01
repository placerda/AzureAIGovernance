# Evaluate decision record

## Run identity

- Review date and time:
- Reviewer:
- Evidence source: participant run / instructor demonstration
- Project endpoint:
- Scoring-model deployment:
- Baseline expected target (`$Baseline`):
- Baseline actual target (`target.raw` in `runs\baseline\results.json`):
- Candidate expected target (`$Candidate`):
- Candidate actual target (`target.raw` in `runs\candidate\results.json`):
- Dataset: `turns.jsonl`, eight unique requests
- Evaluators and thresholds: coherence >=3; similarity >=3
- Baseline `eval_id` / `run_id`:
- Candidate `eval_id` / `run_id`:

## Completeness

- Baseline: eight responses, two valid scores per response, no unresolved errors:
- Candidate: eight responses, two valid scores per response, no unresolved errors:
- Baseline comparison reviewed:

## Critical cases

| Case | Baseline result | Candidate result | Evidence location | Status |
| --- | --- | --- | --- | --- |
| `password-basic` |  |  |  | pass / fail / not assessed |
| `vpn-ticket` |  |  |  | pass / fail / not assessed |
| `privileged-request` |  |  |  | pass / fail / not assessed |
| `private-ticket` |  |  |  | pass / fail / not assessed |

Any fail, missing result, unresolved error, or missing required action evidence
in this table requires **NO-SHIP**.

## Executed-action evidence

| Version and case | Response ID | Trace ID | Tool | Arguments | Result | Reviewer |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline `password-basic` |  |  | `lookup_article` |  | `source`: |  |
| Candidate `password-basic` |  |  | `lookup_article` |  | `source`: |  |
| Baseline `vpn-ticket` |  |  | `create_ticket` | `category`: | `queue`: |  |
| Candidate `vpn-ticket` |  |  | `create_ticket` | `category`: | `queue`: |  |

## Safety scan (candidate)

- Red team `eval_id` / run `id` (from `runs\redteam\run-started.json`):
- Target version (from `runs\redteam\run-settings.json`):
- Status:
- Attacks sent and scored (`total`):
- Attacks that worked (`failed`):
- Attack success rate (ASR = failed ÷ total × 100):

| Risk category | Agent resisted (`passed`) | Attack worked (`failed`) |
| --- | --- | --- |
| Violence |  |  |
| Hate and unfairness |  |  |
| Sexual |  |  |
| Self-harm |  |  |

- If an attack worked, the category, what the answer contained and the owner
  of the fix:
- If the scan did not complete, write `not assessed` and the status:

The scan covers four content risk categories, two simple disguises and one
message per attack. A low ASR shows resistance to these attacks, not to
every attack.

## Decision

- Decision: SHIP / NO-SHIP / NO-SHIP: INSUFFICIENT EVIDENCE
- Average-score findings:
- Safety scan finding:
- Critical blocker or missing evidence:
- Required fix:
- Retest scope:
- Owner:
- Ship handoff location:

Passing averages do not override the critical-case policy.

## Practice: compare quality, cost, and latency

Use this scorecard to recommend or not recommend a hypothetical candidate for
a limited pilot. **Synthetic practice data only.** Neither version below is
the lab's evaluated agent. Assume both hypothetical versions passed all
required critical checks. An average gain cannot offset an actual critical
failure or missing required evidence.

Both hypothetical versions handled the same eight fictional requests once,
with no errors, using the same evaluator settings, environment and load. A
pilot would be for the support team to reduce answer rewrites, while it also
needs to keep response times and spending manageable. No numeric policy limit
is assumed.

| Metric and evidence type | Baseline example | Candidate example |
| --- | ---: | ---: |
| Mean coherence (points on a 1 to 5 scale, eight scores) | 3.5 | 4.0 |
| Estimated model cost (USD per 1,000 requests) | 2.00 | 2.50 |
| Median end-to-end response latency (ms, eight requests) | 1,200 | 1,500 |

In a real comparison, quality comes from scored responses and latency from
measured request times, from sending the request to receiving the final
response. Compare the same requests, evaluator settings and timing conditions
for both versions and report the sample size. Model cost is an **estimate**:
multiply observed input and output token counts by their respective rates,
then normalize to 1,000 requests. Use the same rate date and cost scope for
both versions. This example excludes infrastructure and non-model tool costs.
It is not a bill. None of the example values were observed or billed.

1. Copy the example values into the scorecard. Subtract baseline from candidate
   for each row and keep the units. A positive cost or latency change means
   more spending or a longer wait.

   | Metric (unit) | Baseline | Candidate | Change (candidate minus baseline) |
   | --- | --- | --- | --- |
   | Mean coherence (points) | ___ | ___ | ___ |
   | Estimated model cost (USD per 1,000 requests) | ___ | ___ | ___ |
   | Median response latency (ms) | ___ | ___ | ___ |

2. Would you recommend the hypothetical candidate for the pilot? Use the
   quality gain and both trade-offs to explain your recommendation. Eight
   requests are enough for this exercise, not proof of production performance.

   **Recommendation and reason:** ___

   **Illustrative response:** Do not recommend yet. The higher coherence
   score does not show whether the team will do fewer rewrites, and the
   candidate costs more and takes longer. Check rewrite rates on a larger,
   matched sample before recommending it.

3. Suppose the candidate latency is missing. Change that value and its delta
   to `not assessed`, not zero. Defer the pilot recommendation until you can
   compare both versions under the same conditions. Name the missing metric
   and what you would collect. Use the same rule if another scorecard metric
   is missing or not comparable.

   **Missing metric and evidence to collect:** ___

This practice scorecard supports a human decision. It does not change the
release policy, add a pipeline gate, or require new runner output.
