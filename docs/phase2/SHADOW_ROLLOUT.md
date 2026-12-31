# Shadow Rollout Plan
1. Start read-only with one department and approved documents.
2. Run new system beside existing process; users still see old process.
3. Compare answers, citations, refusals, conflicts, latency, and permission leaks daily.
4. Human reviewers label failures; add them to held-out eval before tuning.
5. Enable draft actions only after read-only quality passes; keep human approval for writes.
6. Roll back by switching traffic to previous index/model/config; keep audit logs.
7. Stop rollout on any permission leak, secret exposure, or repeated unsupported answer.
Success gates: 0 permission leaks, evidence quality not below baseline, p95 within budget, reviewer approval.
