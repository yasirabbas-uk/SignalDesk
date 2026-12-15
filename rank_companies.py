"""Rank the fictional Phase 3 snapshot. No network or CRM writes."""
import json
from datetime import date
from pathlib import Path

DATA = Path(__file__).parent / "data" / "companies.json"
POINTS = {"CRM evaluation": 30, "Sales hiring": 20, "Funding": 15,
          "New sales leader": 10, "Expansion": 10}


def score(company, today):
    events = list(company["events"])
    if company["open_sales_roles"] >= 3:
        events.append({"type": "Sales hiring", "date": company["roles_posted_on"]})

    # Keep only the newest eligible occurrence of each category.
    latest = {}
    reasons = []
    for event in events:
        kind = event["type"]
        when = date.fromisoformat(event["date"])
        if kind not in POINTS:
            raise ValueError(f"Unknown signal: {kind}")
        if 0 <= (today - when).days <= 90:
            latest[kind] = max(when, latest.get(kind, when))
        else:
            reasons.append(f"{kind} ({when}) outside 0-90 days: +0")

    total = 0
    for kind, when in latest.items():
        total += POINTS[kind]
        reasons.append(f"{kind} ({when}) +{POINTS[kind]}")
    if latest and (today - max(latest.values())).days <= 30:
        total += 15
        reasons.append("Within 30 days +15")
    if not latest:
        reasons.append("No qualifying signals")
    return total, reasons, "CRM evaluation" in latest


def main():
    with DATA.open(encoding="utf-8-sig") as file:
        snapshot = json.load(file)
    today = date.fromisoformat(snapshot["as_of"])
    rows = []
    for company in snapshot["companies"]:
        try:
            points, reasons, review = score(company, today)
        except (KeyError, TypeError, ValueError) as error:
            print(f"Needs review: {company.get('name', '?')} ({error})")
            continue
        rows.append((points, company["name"], reasons, review))

    print(f"Mock CRM | {today} | {len(rows)} companies scored")
    rows.sort(key=lambda row: (-row[0], row[1]))
    for rank, (points, name, reasons, review) in enumerate(rows, 1):
        priority = "High" if points >= 70 else "Medium" if points >= 40 else "Low"
        flag = " | REVIEW NOW: verify CRM evaluation" if review else ""
        print(f"{rank:2}. {name:<15} {points:3}/100  {priority}{flag}")
        print("    " + "; ".join(reasons))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Please check {DATA}: {error}")
