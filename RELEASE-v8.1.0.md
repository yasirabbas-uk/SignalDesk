## Automated Signal Discovery & Review

SignalDesk can now check a company’s public newsroom for funding, sales leadership changes and expansion. Each suggestion shows how approval could change the account’s research priority.

- Connect one RSS or Atom feed per researched company. Check immediately or every six hours while the app runs.
- Filter suggestions by company, category or decision. Review the original source, edit the event date and summary, then approve or reject.
- Compare projected scores using the suggested date. Each category counts once. A repeated category can add evidence without adding points.
- Review decisions with UTC timestamps. Archive approved evidence from the company profile to remove its contribution.

Approval saves evidence locally. Attio updates still require separate review and approval. Scores help prioritise research and do not establish buying intent.

## Compatibility and validation

Python 3.11 or later. The app adds feeds81 and inbox81 tables to the existing SQLite database on startup. Back up the database before upgrading. CRM simulation remains the default.

53 offline tests passed. RC2 manual checks covered two fictional approvals and one rejection. Cloudflare’s live RSS feed returned zero matches on 17 December 2026. Positive live detection and a full six-hour live polling cycle remain unverified. No live Attio write was tested for this release.

English headline rules can miss relevant events and produce false positives. Only items dated within 90 days with a usable link qualify. Direct public HTTPS feeds only, UTF-8 XML up to 1.5 MB, without redirects, credentials or query parameters.
