# ShelfDoctor for OpenClaw

An OpenClaw skill that daily-checks every sellable listing, names the
bottleneck it is stuck on, emits exactly one countermeasure, escalates
waiting decisions at 24/48/72 hours, and always writes a dated log line.

## Why

Running many small digital shelves at once (paid articles, prompt packs,
stamp sets, ebooks) fails in five different ways, and each wall needs a
different fix. Treating "could not check" as zero sends you fixing the
wrong wall. ShelfDoctor separates them:

| Bottleneck | Meaning | One fix |
|---|---|---|
| `DATA_GAP` | a number is unknown | restore measurement first |
| `NOT_SEEN` | 0 views | one inflow post + 5 tags |
| `NOT_OPENED` | open rate < 5% | rewrite the title, keep price |
| `NOT_BOUGHT` | opened, 0 purchases | rebuild the price ladder |
| `SELLING` | purchases > 0 | pin it, record the baseline |

One countermeasure per listing per day, so tomorrow's numbers are
attributable to exactly one change.

## Run the deterministic core

```bash
python3 scripts/shelf_doctor.py examples/listings.csv 2026-12-17
python3 tests/test_shelf_doctor.py
```

Python 3 standard library only. No network, no credentials, no writes
outside stdout.

## Use as an OpenClaw skill

Copy this folder to `<workspace>/skills/shelf-doctor/` and ask OpenClaw to
"run the daily shelf check". The skill is read-only against storefronts:
publishing, repricing, and buyer messages stay behind operator approval.

## Disclosures

- Built during the DEV OpenClaw Challenge: Round 2 (started 2026-12-17).
- The diagnosis script, skill text, sample data, and demo were written
  with AI assistance (Muse) and verified by the test suite above.
- Sample listings in `examples/` are illustrative, not live storefront data.
- No paid services. No third-party code in this folder.
