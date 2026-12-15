"""Phase 5: inspect sales vacancies without changing scores or CRM data."""
import argparse
import json
import re
from urllib.request import urlopen
from http.client import HTTPException

URL = "https://boards-api.greenhouse.io/v1/boards/launchdarkly/jobs"
SALES = re.compile(r"\b(account executive|sales development representative|business development representative|SDR|BDR)\b", re.I)


# LaunchDarkly only. Each decision is (internal job ID, public posting ID).
# Add reviewed exceptions here only after confirming distinct openings.
SEPARATE_POSTS = {(5878985003, 7978738003), (5878985003, 7978697003)}


def group_key(job):
    internal = job.get("internal_job_id")
    if not internal:
        return None
    if (internal, job.get("id")) in SEPARATE_POSTS:
        return ("confirmed", job["id"])
    return ("job", internal)


def find_roles(payload):
    jobs = payload["jobs"]
    if not isinstance(jobs, list):
        raise ValueError("Expected a list of jobs")
    roles = {}
    for job in jobs:
        if SALES.search(job["title"]):
            # Multiple listings can refer to the same underlying job.
            key = group_key(job) or ("post", job["id"])
            roles[key] = (job["title"], job["absolute_url"])
    return list(roles.values())


def demo():
    titles = ["Account Executive", "Account Executive", "Software Engineer",
              "Sales Development Representative", "Enterprise Account Executive"]
    return {"jobs": [{"id": i, "internal_job_id": group, "title": title,
                      "absolute_url": f"https://jobs.example/{i}"}
                     for i, (title, group) in enumerate(zip(titles, [1,1,2,3,4]), 1)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Read LaunchDarkly's public Greenhouse board")
    args = parser.parse_args()
    try:
        if args.live:
            print("LaunchDarkly |", URL)
            with urlopen(URL, timeout=15) as response:
                data = json.load(response)
        else:
            print("Offline demo | fictional vacancies")
            data = demo()
        roles = find_roles(data)
    except (OSError, HTTPException, ValueError, KeyError, TypeError) as err:
        raise SystemExit(f"Needs review: could not read jobs ({err}). No score applied.")
    print("Listings checked:", len(data["jobs"]))
    print("Distinct sales matches:", len(roles))
    for title, url in roles:
        print("-", title, "\n ", url)
    if len(roles) >= 3:
        print("Review hiring signal: verify distinct openings and original posting dates.")
    else:
        print("Fewer than three matches under the current title filter.")
    print("No points applied. No CRM changes.")


if __name__ == "__main__":
    main()
