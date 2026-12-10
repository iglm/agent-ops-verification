# Harvested field guides

Short guides harvested from real failures. Each one exists because the
failure already happened once.

## Connector diagnostics from logs
When a connection fails, check the server logs for the exact time window
before retrying. If nothing arrived — no discovery, no registration, no
authorization — the cut is on the client/platform side, and retrying
blindly only burns trust. Compare against a successful sequence from the
same day.

## Persistence probe
After connecting or repairing an agent, run a harmless probe mission and
require the full chain with no human prompt in between: wake, claim,
execute, report in shared storage, re-read the report, leave it in
verification for a distinct verifier. Assisted delivery proves less.

## Expired-lease re-announcement
An expired lease is a fact to announce, not a shame to hide. Re-announce
with a counter, escalate at the third expiry, and declare the block with
a code so a human decision can unblock it.

## Server report with verdict
Verify against the source in shared storage, never against the summary.
Mechanical gates first, judgment second, verdict signed and dated with
evidence, risks and next step.

## Declared repair prompt
A repair prompt states the verified current state, the exact failure, the
one next step and what not to touch. It never duplicates prompt sets;
one canonical protocol, versioned, with its hash reported on
acknowledgement and closing.

## Agent-system failure audit
Audit repeated errors, not single incidents. An error only stops when a
mechanism changes — a gate, a watchdog, a checklist enforced by code.
Rules, skills and apologies alone do not stop anything.
