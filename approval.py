"""Local review of LaunchDarkly Phase 6 briefs. No network access."""
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def proposal(text):
    header, marker, evidence = text.partition("\nEvidence:\n")
    source = re.search(r"^Public source: (https://\S+)$", header, re.M)
    company = re.search(r"^Company: LaunchDarkly \| (\d{4}-\d\d-\d\d) UTC \| refreshed$", header, re.M)
    counts = re.findall(r"^Distinct jobs within 90 days: (\d+)$", evidence, re.M)
    scores = re.findall(r"^Hiring-only preview: (\d+) points", evidence, re.M)
    if not (marker and company and source and len(counts)==len(scores)==1) or "Needs review" in evidence:
        raise ValueError("Use a complete refreshed brief from a prior local installation")
    n, points = int(counts[0]), int(scores[0])
    if points not in ([0] if n < 3 else [20,35]):
        raise ValueError("Count and score disagree. Refresh evidence.")
    action = ("Monitor hiring and recheck the board in 30 days." if n < 3 else
              "Verify the eligible openings and research other signals before outreach.")
    return dict(company="LaunchDarkly", as_of=company[1], source=source[1],
                eligible_jobs=n, hiring_points=points, hiring_max=35,
                evidence=evidence.strip(), recommendation=action)


def valid(value):
    return len(value.split()) >= 2 and any(c.isalpha() for c in value)

