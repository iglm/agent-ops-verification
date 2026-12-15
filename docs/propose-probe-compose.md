# Propose–Probe–Compose verification pattern

Ideas harvested from google-research/harness2 (Apache 2.0); own
texts and method, without installing or running foreign code.

A watchdog or lease change is not adopted because it sounds safer.
It is proposed with a hypothesis and a metric, probed against the
previous behaviour on the same stall scenario, and composed only if
the probe beat the baseline with recorded evidence and a verifier
different from the proposer signed the verdict.

- Probe budget by change size: S=1, M=3, L=5. Every probe costs
  quota and wall-clock time; unbounded probing is its own stall.
- Guardrails and long-term memory are never self-editable: not even
  a winning probe composes them without a distinct verifier and
  explicit approval.
- Lesson registry entries require evidence and a verdict, chained
  by hash so editing an old lesson breaks the chain visibly.
- Failure checklist across 8 harness components: system prompt,
  guardrails, memory, tool guidance, subagents, skills, scripts
  and plugins, checked before blaming the model.
