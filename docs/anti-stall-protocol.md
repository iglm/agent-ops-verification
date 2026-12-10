# Anti-stall protocol

Patterns that keep a multi-agent queue honest.

1. **Wake by signed beacon, not by polling.** A signed, expiring,
   anti-replay announcement wakes the assigned agent; a mirror source
   covers the primary being down.
2. **Heartbeat with progress.** Every 10 minutes and at each checkpoint,
   report X/Y progress. A live process is not progress.
3. **TTL by size.** Probe 15 min, S 45 min, M 2 h, L 6 h, XL must split.
   Batches of at most 10 items per checkpoint.
4. **Watchdog re-announcement.** Expired lease → re-announce, maximum 3,
   then declared blocked with a visible blocker code.
5. **Fencing against zombies.** A delivery with an expired lease is
   rejected; heartbeat or reclaim first.
6. **Distinct verifier with its own lease.** Verification also expires,
   re-announces and escalates instead of waiting silently forever.
7. **Report re-read before closing.** The report lives in shared storage
   and is re-read and hashed before any verdict.
8. **Clean probe after every repair.** Wake → claim → deliver → verify
   with no human prompt in between, or it is not automatic yet.
9. **Never turn off the backup channel** until the replacement passes a
   complete probe in every affected agent.
10. **Declare manual intervention.** Assisted delivery is fine; selling
    it as automatic is not.
