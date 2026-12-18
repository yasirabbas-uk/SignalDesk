# SignalDesk v8.4.0 – Data Integrity & Performance

This maintenance release improves the reliability of research reviews and CRM comparisons.

## Review history and CRM

- Older AI reports remain readable. Review the current evidence and save a fresh copy before including a legacy report in a CRM comparison.
- SignalDesk rechecks the hiring scan, review decision, active evidence and scoring eligibility before including a report. Explicit approval is still required.
- When decisions share a timestamp, the latest recorded decision takes precedence.

## Monitoring and scoring

- Repeat submissions of an identical active manual signal create one record. Archived signals can be entered again. Existing duplicates remain for review.
- Stories with identical headlines on different dates and distinct URLs can reach the inbox. Same-day duplicate headlines and tracking variants remain suppressed. The inbox migration preserves existing decisions.
- Feed status counts Atom entries skipped because only an update date was available.
- New examples use relative dates. Real scoring windows remain unchanged.
- Rankings and alerts load active evidence in batches. With 407 simulated boards, database connections per render fell from 816 to 3 for rankings and from 414 to 8 for alerts.

## Validation

The suite includes 86 tests. Windows testing covered the release candidate. Live Attio and external feed checks were outside this release run. Keep the pre-upgrade database backup separate from Git.
