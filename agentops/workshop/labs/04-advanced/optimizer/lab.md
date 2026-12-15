# Decide whether to promote an Optimizer candidate

**Optional Advanced extension (20 minutes)**

The same fictional help desk routes tickets as `URGENT` or `ROUTINE`.
An instruction change seems to catch a missed outage. Decide whether it
works on requests that were not used to write the change.

**What you keep:** the instruction diff, one comparison per case and your
release decision. This is a local simulation of the decision after
[Microsoft Foundry Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
proposes a change. Nothing runs in Azure and nothing is promoted.

## 1. Set the release rule and measure the baseline

`URGENT` means a service is unavailable now. Planned changes and how-to
questions are `ROUTINE`. Promote only if the candidate improves on the
holdout, regresses on no case and correctly routes every held-out outage.
Missing evidence means keep the baseline.

Open [tuning.csv](tuning.csv). For each row, apply the baseline rule below
to its `Tag`. Compare that reply with `Expected`, the policy answer.
Which current outage did the baseline miss? Leave the holdout unopened.

## 2. Review and score the candidate

This is the authored proposal. Only the routing rule changes.

```diff
- Return URGENT only for records tagged outage. Return ROUTINE otherwise.
+ Return URGENT for records tagged outage or access. Return ROUTINE otherwise.
```

In your notes, record each tuning case, expected label, baseline label and
candidate label. Count the exact matches for each version. The candidate
should improve here. Freeze the rule before opening the holdout.

## 3. Check independent cases and decide

1. Open [holdout.csv](holdout.csv). Apply the same two rules and count the
   exact matches again. A case the baseline got right but the candidate
   gets wrong is a regression.
2. Record **Promote candidate** or **Keep baseline**. Include both counts for
   both files and name the case that decides it. If you have missing evidence,
   keep the baseline.
3. If you keep the baseline, propose a narrower rule and a fresh case to test
   it. Do not tune on this holdout and call it independent evidence.

In Foundry, review [optimizer results](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#understand-optimization-results)
before making the same decision. For hosted agents, use an
[independent evaluation](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent#step-7-verify-with-an-independent-evaluation)
before redeploying reviewed source. An optimizer recommendation is not
approval and cannot repair a missing tool capability.
