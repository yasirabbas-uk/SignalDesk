# SignalDesk

SignalDesk helps B2B sales teams decide which accounts to research next. It combines public job listings with company announcements and shows the evidence behind each score. A reviewer decides what belongs in Attio.

**Version 8.6.0** · Python standard library · Local SQLite storage · Optional Attio connection

## Try the fictional demo

From the extracted project folder, run the following commands with Python 3.12 or later.

```powershell
python -m unittest -v
python preview82.py
```

Open the local address printed in the terminal if the browser does not open. In **Signal inbox**, expand a fictional announcement and inspect the projected score. Approve the example, then open **Research priority** to see which category changed. Stop with Ctrl+C. The demo uses a temporary folder.

For a quick offline look, open [Research priority](docs/priority.html) and [Signal inbox](docs/inbox.html) in a browser after downloading the project. These static examples use fictional records. Controls are disabled.

## How a signal reaches the CRM

```mermaid
flowchart TD
  G[Greenhouse vacancies] --> H[Review hiring]
  F[RSS, Atom and newsroom pages] --> D[Filter dates and remove duplicates]
  D --> I[Review announcement]
  I -->|Reject| X[Decision history]
  I -->|Approve| E[Local evidence]
  H --> P[Account profile and priority]
  E --> P
  P --> L[Approve local CRM preview]
  L --> C[Compare three fields]
  C -->|No change| S[Already up to date]
  C -->|Changes| R[Review exact values]
  R -->|Explicit confirmation in live mode| A[Update existing Attio company]
```

## Work with your own accounts

Run `python signaldesk_v7.py` for persistent local research and simulated CRM updates. The entry point retains its original filename. Public research uses the network. No Attio token is needed in simulation.

Research a Greenhouse board such as `cloudflare` or `stripe`. Add newsroom sources in Signal inbox. Each connected source is checked every six hours while the app runs. The diagnostics show how many articles qualified, matched or repeated a previous suggestion.

Sales hiring contributes up to 35 points. CRM evaluation adds 20, revenue operations 12, technology adoption 10, funding 10, sales leadership 8 and expansion 5. Each additional category counts once within 90 days. The score measures research priority. Buying intent remains unknown.

Headline rules can miss events or misclassify them. Expansion also checks feed summaries. The two webpage adapters read dated headlines on the current listing. Verify dates, company identity and original sources before approving. Run `python history86.py` to replay two historical headlines without changing scores.

## Optional Attio integration

Use a test workspace with one existing company matching the domain. Configure three single-value company attributes.

| API slug | Type | Value |
|---|---|---|
| signaldesk_hiring_score | Number | Hiring points out of 35 |
| signaldesk_eligible_groups | Number | Eligible sales vacancy groups |
| signaldesk_research | Text | Research details, sources and optional report |

Start with `python signaldesk_v7.py --attio-read`. Enter the token at the private terminal prompt. Approve the local preview and compare the company domain. Zero or multiple matches stop the comparison.

Only use `--attio-write` when ready to replace the three fields. Review the entire text field, including previous reports. Confirm the target and type the requested phrase. Compare again after any timeout before retrying. Restart without flags to return to simulation.

Keep tokens, databases, exports and real CRM screenshots private. The included sample JSON contains fictional companies. This independent portfolio project is designed for local use.
