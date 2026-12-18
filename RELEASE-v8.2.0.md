## Intelligent Alerts & Account Monitoring

SignalDesk now highlights changes in account research priority, new announcements and evidence approaching expiry. The daily brief is generated locally without an API key.

- Filter alerts by unread status, today's activity or category. Open the relevant announcement, decision or company profile.
- Set a minimum score increase, adjust the warning period and switch announcement alerts on or off.
- Compare the latest 12 observations on an interactive chart and inspect the full history in the table.
- Check monitoring schedules and recent results for Greenhouse boards and company feeds.

Marking alerts as read leaves evidence and approvals unchanged. CRM simulation remains the default. Live Attio updates require separate human approval.

## Upgrade notes

Requires Python 3.11 or later. No new packages required. Start with `python signaldesk_v7.py`. The first run adds three SQLite tables and establishes a baseline. Earlier score history is not reconstructed. Existing pending announcements may generate alerts.

The local app checks for changes every minute while running. Refresh the page to see new alerts. Daily counts use UTC and include read alerts. Warnings assume the evidence stays unchanged. Scores prioritise research and cannot establish buying intent.

## Validation

67 offline tests passed. RC3 visual review covered the daily briefing and Northbay’s 28 to 33 score change. Feed scheduling was simulated. A positive live feed match and a complete six-hour live monitoring cycle remain unverified. No live CRM writes were tested for this release.
