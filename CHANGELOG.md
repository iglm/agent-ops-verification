# Changelog
## 1.1.0 — 2026-12-11 (local, pending owner approval to publish)
- Watchdog CLI: explicit dry-run; `--write` persists atomically with backup.
- Naive datetimes, bad reannouncement counts and missing ids fail loud.
- Verdict must be exactly one anchored `verdict:` line; conflicts never close.
- Self-verification refusal recorded once (idempotent).
- Cleanup refuses symlinks, root and home; protected check on realpath;
  manifest intent/completion with fsync; dry-run reports bytes_would_free.
- Adversarial tests, CI workflow, executable demo.
## 1.0.0 — 2026-12-10
- Initial public MIT release.
