#!/usr/bin/env python3
"""ShelfDoctor: diagnose why a digital listing is not selling.

Input CSV columns:
  name,views,opens,purchases,revenue,waiting_hours
Use an empty cell or "unknown" when a number could not be obtained.
Unknown is never treated as zero.

Bottleneck rules (first match wins):
  unknown data          -> DATA_GAP      (fix measurement first)
  views == 0            -> NOT_SEEN      (nobody saw it)
  open rate < 5%        -> NOT_OPENED    (seen, not opened: title/cover)
  purchases == 0        -> NOT_BOUGHT    (opened, not bought: price/offer)
  otherwise             -> SELLING       (scale what works)

Exactly one countermeasure is emitted per listing, plus an escalation
level from waiting_hours: <24 watch, 24-47 remind, 48-71 options,
>=72 decision item.
"""
import csv
import json
import sys
from pathlib import Path

ACTIONS = {
    "DATA_GAP": "Restore the missing measurement before changing anything else.",
    "NOT_SEEN": "Add one inflow post and 5 search tags; change nothing else.",
    "NOT_OPENED": "Rewrite the title so a reader feels they must open it; keep price.",
    "NOT_BOUGHT": "Rebuild the price ladder so the middle option is the obvious pick.",
    "SELLING": "Pin it where new visitors land first; record today's numbers as baseline.",
}


def parse_number(raw):
    if raw is None:
        return None
    text = str(raw).strip()
    if text == "" or text.lower() in {"unknown", "n/a", "-"}:
        return None
    return float(text.replace(",", "").replace("¥", "").replace("$", ""))


def escalation(waiting_hours):
    if waiting_hours is None:
        return "unknown"
    if waiting_hours >= 72:
        return "72h: raise as a decision item"
    if waiting_hours >= 48:
        return "48h: ask again with options"
    if waiting_hours >= 24:
        return "24h: remind once"
    return "watch"


def diagnose(row):
    views = parse_number(row.get("views"))
    opens = parse_number(row.get("opens"))
    purchases = parse_number(row.get("purchases"))
    revenue = parse_number(row.get("revenue"))
    waiting = parse_number(row.get("waiting_hours"))

    if views is None or opens is None or purchases is None:
        stage = "DATA_GAP"
        open_rate = None
    elif views == 0:
        stage = "NOT_SEEN"
        open_rate = None
    else:
        open_rate = opens / views
        if open_rate < 0.05:
            stage = "NOT_OPENED"
        elif purchases == 0:
            stage = "NOT_BOUGHT"
        else:
            stage = "SELLING"

    return {
        "name": (row.get("name") or "").strip(),
        "views": views,
        "opens": opens,
        "purchases": purchases,
        "revenue": revenue,
        "open_rate": None if open_rate is None else round(open_rate, 4),
        "stage": stage,
        "one_action": ACTIONS[stage],
        "escalation": escalation(waiting),
    }


def fmt(value):
    if value is None:
        return "unknown"
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.2f}"


def render(results, date_label):
    lines = [f"# ShelfDoctor daily check — {date_label}", ""]
    lines.append("| Listing | Views | Opens | Open rate | Purchases | Revenue | Bottleneck |")
    lines.append("|---|---:|---:|---:|---:|---:|---|")
    for r in results:
        rate = "unknown" if r["open_rate"] is None else f"{r['open_rate'] * 100:.1f}%"
        lines.append(
            f"| {r['name']} | {fmt(r['views'])} | {fmt(r['opens'])} | {rate} "
            f"| {fmt(r['purchases'])} | {fmt(r['revenue'])} | {r['stage']} |"
        )
    lines.append("")
    lines.append("## One countermeasure per listing")
    for r in results:
        lines.append(f"- **{r['name']}** ({r['stage']}, {r['escalation']}): {r['one_action']}")
    stuck = [r for r in results if r["stage"] != "SELLING"]
    lines.append("")
    lines.append(
        f"Checked {len(results)} listings; {len(stuck)} stuck, "
        f"{len(results) - len(stuck)} selling. Log line written even when nothing changed."
    )
    return "\n".join(lines) + "\n"


def main(argv):
    if len(argv) != 3:
        print("usage: shelf_doctor.py <listings.csv> <YYYY-MM-DD>", file=sys.stderr)
        return 2
    csv_path, date_label = Path(argv[1]), argv[2]
    with csv_path.open(newline="", encoding="utf-8") as fh:
        results = [diagnose(row) for row in csv.DictReader(fh)]
    print(render(results, date_label), end="")
    print("```json")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print("```")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
