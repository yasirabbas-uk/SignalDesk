# SignalDesk v7.0.0 release candidate

A local Python workspace for reviewing sales recruitment before deciding what belongs in a CRM.

## Changes since v6

- Monitor up to 20 Greenhouse board slugs per submission. Check manually or every six or 24 hours while the local server runs.
- Review the latest 30 checks and compare up to 12 snapshots per board. A failed request leaves the previous evidence available.
- Correct an approved action while preserving the original decision. The corrected preview needs fresh approval.
- Compare three CRM fields with individual change labels. Replacing or removing a recognised SignalDesk AI report requires separate confirmation. Simulation remains the default.
- Print a report with an accessible board link, supporting vacancy links and inline citations when the saved text includes matching Markdown links.
- Close SQLite connections explicitly to release temporary files on Windows.

## Validation and limits

Run `python -m unittest -v` with Python 3.11 or newer. The suite covers scheduling and changed data with controlled inputs. Check a scheduled scan on Windows, verify a real change and test Attio read-only in a separate workspace before claiming live validation. AI-assisted briefs use manual copy and review. Recruitment alone cannot establish buying intent.

Follow the README for the offline demo. Existing preview users should stop the server and back up their private data folder before replacing code. Keep local databases out of Git.
