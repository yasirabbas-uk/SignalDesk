# SignalDesk

**v8.6.1 · Python 3.12+ · SQLite · 99 automated tests**

Which accounts deserve a closer look, and what evidence belongs in the CRM? SignalDesk helps a B2B sales researcher answer both questions. It groups public sales vacancies, checks company announcements and shows how each signal affects account priority. A reviewer decides what to send to Attio.

[Case study](docs/case-study.md) · [Windows setup](START-HERE.txt) · [Release notes](RELEASE-v8.6.1.md)

## Try the demo in three minutes

Extract the project and open a terminal in the folder containing this file. The application uses the Python standard library. The fictional demo needs no CRM account or API key.

```powershell
python -m unittest -v
python preview82.py
```

1. Open the local address printed in the terminal. Find Pinewave’s funding announcement in **Signal inbox**.
2. Review the source and projected impact. Approve the fictional announcement and open **Research priority**. Look for the funding contribution alongside the hiring score.
3. Visit **Decision history** for hiring decisions and **Signal inbox → Review history** for announcement decisions. Press Ctrl+C to stop. The demo uses a temporary database.

For a static tour, download and open [Signal inbox](docs/inbox.html) and [Research priority](docs/priority.html) in a browser. These snapshots use fictional records and disabled controls.

## What the score tells you

In the 18 December 2026 pilot, Cloudflare had 101 eligible sales groups out of 142. Hiring earned 35 points. A reviewed sales leadership change added eight, bringing priority to **43/100**. The CRM hiring field still held **35/35**. Keeping those measures separate lets a reviewer see why an account moved up the list without assuming it plans to buy.

## Architecture

```mermaid
flowchart TD
  G[Greenhouse vacancies] --> H[Group roles and review hiring]
  F[RSS, Atom and newsroom pages] --> D[Filter dates and flag duplicates]
  D --> I{Review announcement}
  I -->|Reject| X[Review history]
  I -->|Approve| DB[(Local SQLite)]
  H --> DB
  DB --> P[Research priority and alerts]
  DB --> L[Approve local CRM preview]
  L --> S[Local simulation]
  L --> C[Compare existing Attio record]
  C -->|No difference| N[Already up to date]
  C -->|Changes| R[Inspect current and proposed values]
  R -->|Write mode and explicit approval| A[Update Attio]
```

The dashboard runs on the local loopback interface. The **Sample accounts** tile counts fictional examples from `data/companies.json`. **Researched boards** counts saved board research. These totals can differ. The AI Intelligence Centre supports a manual, reviewed copy-and-paste workflow.

| Component | Responsibility |
| --- | --- |
| `signaldesk_v7.py` | Local dashboard, research review and Attio controls |
| `monitor.py` and `discovery81.py` | Watchlist checks, feed parsing and announcement review |
| `scoring8.py` and `alerts82.py` | Priority scores, evidence ageing and alert history |
| `intelligence83.py` | Evidence summaries and research recommendations |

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

## Verification and limits

The 99 automated tests cover hiring decisions, scoring, discovery, alerts, corrections, views, pilot domain validation and simulated CRM behaviour. The optional historical replay runs with `python history86.py`. No live Attio credentials are required for these checks.

The [v8.6.0 pilot](RELEASE-v8.6.0.md) separately verified one approved Cloudflare update in an independent workspace. A repeat comparison found zero differences. The v8.6.1 regression run did not perform another live write.

For maintainers, the standalone `attio_write_test.py` utility now requires an explicit `--domain` for an authorised test company named SignalDesk. It defaults to preview. Its write and restore modes affect real records and are outside the demo. Run `python attio_write_test.py --help` for details.
