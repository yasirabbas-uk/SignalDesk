# SignalDesk v8.6.1 — Portfolio and setup improvements

19 December 2026

## For reviewers

Start with `python preview82.py` for a disposable walkthrough. The README maps the evidence flow and explains why the hiring and research scores differ. The updated case study includes a duplicate announcement, a corrected recommendation and a verified CRM update.

## For existing users

- The dashboard labels fictional examples as sample accounts. Research scoring and approval rules are unchanged.
- The standalone Attio pilot now requires an explicit bare domain through `--domain`. Existing invocations without it stop before requesting credentials. The main dashboard uses its existing commands.
- No database migration is required from v8.6.0. Stop the server and retain a private backup before updating. Preserve your existing local database. Never extract a package over live data.

## Verification

The suite includes the previous 96 checks and three new tests covering domain normalisation, invalid targets and release labels. Run `python -m unittest -v`. Live Attio testing is documented separately in [v8.6.0](RELEASE-v8.6.0.md).
