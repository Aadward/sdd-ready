# readiness-split-unindexed fixture

A split readiness repository whose index does not list every per-context report.
`docs/sdd/readiness/payments.md` exists but `sdd.contexts` names only `billing`.
`check` must reject the extra context file instead of silently ignoring it.
