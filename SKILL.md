---
name: shelf-doctor
description: Daily-check every sellable listing, name its bottleneck, emit exactly one countermeasure, and log the run.
user-invocable: true
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# ShelfDoctor

Use this skill when the operator asks for the daily listing check, or on a
scheduled morning run. It turns raw shelf numbers into a decision, not an
activity report.

## Workflow

1. Collect today's numbers for every sellable listing into a CSV with columns
   `name,views,opens,purchases,revenue,waiting_hours`.
   - If a number cannot be obtained, leave the cell empty or write `unknown`.
   - Never write `0` for "could not check". Unknown and zero are different
     diagnoses and lead to different actions.
2. Run the deterministic diagnosis (no model guessing at arithmetic):

   ```bash
   python3 {baseDir}/scripts/shelf_doctor.py <listings.csv> <YYYY-MM-DD>
   ```

3. Read the bottleneck per listing:
   - `DATA_GAP` — measurement is broken; fix that before anything else.
   - `NOT_SEEN` — views are zero; the problem is inflow, not the product.
   - `NOT_OPENED` — open rate under 5%; the problem is title/cover.
   - `NOT_BOUGHT` — opened but never bought; the problem is price/offer.
   - `SELLING` — pin it and record the baseline.
4. Execute exactly **one** countermeasure per stuck listing. Changing two
   variables at once destroys the measurement; the next day's numbers must
   be attributable to one change.
5. Escalate waiting decisions by age: 24h remind once, 48h ask again with
   options, 72h raise as a decision item. Nothing waits forever in silence.
6. Always append a dated log line with the sources checked and the result,
   even when nothing changed. "Nothing to report" and "did not run" must
   never look the same.

## Boundaries

- Read-only against storefronts. Never publish, reprice, or message buyers
  from this skill; those need the operator's explicit approval.
- Report numbers exactly as measured. Presentation may be dressed up;
  facts may not.
- If a source disagrees with another source, stop and report the mismatch
  instead of averaging it away.
