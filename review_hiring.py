"""Review Greenhouse publication dates. Read only; keep beside the two earlier scripts."""
import argparse
import json
from datetime import datetime, timezone, timedelta
from http.client import HTTPException
from urllib.request import urlopen
from research_sales import SALES, URL, demo, group_key
from rank_companies import score


def published(job):
    try:
        stamp = datetime.fromisoformat(job["first_published"].replace("Z", "+00:00"))
        if stamp.tzinfo is not None:
            return stamp.astimezone(timezone.utc).date()
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        pass
    return None  # An edit date cannot establish the original publication date.


def review(data, today):
    jobs = data["jobs"]
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("Missing or empty jobs list")
    if data.get("meta", {}).get("total", len(jobs)) != len(jobs):
        raise ValueError("Incomplete jobs list")
    groups = {}
    for job in jobs:
        if SALES.search(job["title"]):
            key = group_key(job)
            groups.setdefault(key, []).append(job)

    dates = []
    uncertain = False
    for key, posts in groups.items():
        times = [published(job) for job in posts]
        if not key or any(t is None or t > today for t in times):
            uncertain = True
            label = "Needs review: check job ID and first publication"
        else:
            first = min(times)  # Count one job once, using its earliest visible post.
            days = (today - first).days
            label = f"{first} ({days} days old)"
            if days <= 90:
                dates.append(first)
                label += " - eligible"
            else:
                label += " - too old"
        if key and key[0] == "confirmed":
            label += " | manually confirmed separate"
        print(label)
        for post in posts:
            print(" ", post["title"], "|", post["absolute_url"])

    print("Distinct jobs within 90 days:", len(dates))
    if uncertain:
        print("Needs review: incomplete evidence. Preview withheld.")
        return None
    company = {"events": [], "open_sales_roles": len(dates),
               "roles_posted_on": max(dates).isoformat() if dates else None}
    points, reasons, _ = score(company, today)
    print("Hiring-only preview:", points, "points |", "; ".join(reasons))
    return points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    today = datetime.now(timezone.utc).date()
    if args.live:
        print("LaunchDarkly |", today, "UTC |", URL)
        with urlopen(URL, timeout=15) as response:
            data = json.load(response)
    else:
        print("Offline | fictional dates and vacancies")
        data = demo()
        for job, age in zip(data["jobs"], [60, 40, 2, 90, 12]):
            job["first_published"] = f"{today - timedelta(days=age)}T12:00:00Z"
    review(data, today)
    print("Check the links before accepting any evidence. No CRM changes.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError) as error:
        raise SystemExit(f"Needs review: {error}. No score applied.")
