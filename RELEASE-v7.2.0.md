# SignalDesk 7.2.0 | Dashboard and research workflow

The Overview shows eligible groups, hiring scores and a queue of companies awaiting review. Select a company to see how hiring activity has changed since the last scan.

- Filter the Directory by source and mock priority.
- Compare eligible sales groups across consecutive scans in Analytics.
- Prepare prompts and review responses side by side in the AI Intelligence Centre.
- Follow hiring review, local preview and field comparison in the CRM Integration Centre.
- Read previous updates and expand the original JSON when needed.

The seven-company demo is optional. Run python preview72.py in a separate copy only. Fictional boards are blocked from live Attio updates.

## Compatibility and validation

Python 3.11 or later. No database migration. CRM simulation remains the default. Live writes require explicit approval. The hiring score measures recruitment activity only.

27 automated tests passed. The design was reviewed in RC3. The previous live Attio pilot was on 7.1 RC1. No live CRM writes were performed for this release.
