# SignalDesk 8.4.0
[Release notes](RELEASE-v8.4.0.md) · [Attio setup](START-7.1.txt) · [7.1 live pilot](RELEASE-v7.1.0.md)


8.4.0 — Review older reports against current evidence before CRM use. See RELEASE-v8.4.0.md.

8.3.0 — Open AI Intelligence Centre and select a researched account. The local rules explain priority and suggest a question. ChatGPT review is optional and manual. See RELEASE-v8.3.0.md.

Read [the Windows quick start](START-HERE.txt) for batch research, scheduling, trend comparisons and activity logs.

**A sales research and approval workspace for B2B SaaS teams using Attio.**

A sales rep sees four vacancies on a prospect’s careers page. Which are recent enough to count? Can another rep check the evidence? Should anything change in the CRM?

SignalDesk groups sales postings, explains the hiring score and shows the proposed CRM changes side by side. A reviewer decides what to save. Hiring activity alone cannot establish buying intent.

**Project by Yasir Abbas** · Independent Python portfolio prototype · Version 8.3.0

| Capability | Status |
| --- | --- |
| Greenhouse research | Tested with public job boards during development |
| Review, reporting and CRM simulation | Tested locally |
| AI-assisted briefs | Manual copy and paste with human review |
| Attio connector | One live company update verified on 17 December 2026. Repeat comparison found no changes. |

## Alerts and account monitoring

Open **Alerts** for a daily briefing on account changes, announcements awaiting review and evidence that may lose points. Use **Alert preferences** to choose a minimum increase and warning period. Reading an alert never approves an announcement.

Choose an account under **Priority history** and select a dated bar to see the score and time. The chart shows up to 12 observations in sequence. The table retains the full history. **Monitoring health** shows the most recent checks and upcoming schedules.

Start a temporary demo with `python preview82.py`. Compare Northbay’s scores, mark alerts as read and check that the inbox still requires a decision. Demo scores depend on the current UTC date.

## Signal inbox

Run `python preview81.py` for a temporary fictional walkthrough. Approve Pinewave’s funding announcement and watch the projected leadership score update. Reject Lumora’s expansion and check the decision history. Demo changes disappear on exit.

For real research, start the regular dashboard, research a Greenhouse board and connect its official RSS or Atom feed in **Signal inbox**. Check the company, source and event date before approving. The inbox proposes funding, sales leadership and expansion signals. You can still enter all six additional categories manually. See the [release notes](RELEASE-v8.1.0.md) for feed limits and validation.

## Explore the workspace

**Research priority** ranks accounts using hiring and six additional commercial signals. Open a company to compare saved and rolling scores. [View scoring rules](RELEASE-v8.0.0.md) or run `python preview8.py` for a temporary demo.

[Read the product case study](docs/case-study.md) · [Try the offline demo](#try-the-offline-demo)

![SignalDesk Overview comparing eligible job groups across seven fictional accounts](docs/overview-rc2.webp)

*7.2 RC2 design preview with fictional data. Fablepeak and Orbitvale both score 35/35, yet their eligible group counts differ fourfold. Switch between the two measures to see why.*

Start in **Overview** to compare hiring scores and review pending evidence. **Directory** filters fictional examples and researched boards separately. **Analytics** compares the latest two snapshots per company. Open **Company profile** to review evidence and saved reports. **AI Intelligence Centre** uses a manual ChatGPT workflow. CRM approval remains separate.

To reproduce the seven-company demonstration, run `python preview72.py` in a separate clean copy before starting the dashboard. This adds fictional data to that copy.

## Monitor recruitment over time

The monitoring screenshots below show a local development session on 16 December 2026. Stripe and LaunchDarkly are public board examples. The offline demonstration uses fictional data.

Enter board slugs under **Watchlist**. Save the interval and select **Check all now** for an immediate scan. This restarts each board’s interval. Scheduled checks need the server running and the computer awake.

![LaunchDarkly and Stripe with six-hour intervals and pending reviews](docs/watchlist.webp)

The change column compares eligible group counts across successive scans. A zero means the count stayed constant. Individual listings can still change.

![Two snapshots for each monitored company](docs/trends.webp)

In **Hiring review**, choose **Correct approved action** to replace the full recommendation. Decision history keeps the original. Approve the new preview before comparing CRM fields.

![Corrected Stripe decision and supporting vacancy evidence](docs/correction.webp)

## System architecture

![Greenhouse or demo data flows through the Python engine to a local dashboard backed by SQLite. A reviewer controls optional AI content and CRM changes.](docs/architecture.png)

Dashed connections show optional external steps. A reviewer manually transfers AI prompts and responses. The dashboard runs on the local computer and defaults to CRM simulation.

[Read the Version 7 release candidate notes](RELEASE-v7.0.0.md)

## Try the offline demo

Use Python 3.11 or newer. The application uses the Python standard library. No API key or package installation is needed for the demo.

From the project folder, run these commands in PowerShell.

```powershell
python demo.py
python signaldesk_v7.py
```

A local browser tab opens. If it does not, open the address printed in the terminal. Press Ctrl+C to stop the server.

1. Open **Hiring review** and select **Fablepeak (fictional)**. Use the saved example. The example links are placeholders.
2. Inspect the four vacancies. Three fall within 90 days, including one exactly 90 days old. The 91-day-old role is excluded.
3. Review the suggested action, tick the confirmation and choose **Approve locally**.
4. Open **CRM Integration Centre** for Fablepeak. Check the evidence and choose **Approve preview locally**.
5. Confirm `fablepeak.example`, leave AI content excluded and select **Compare fields**. Expect a hiring score of 35 and three eligible groups.
6. Check the proposed fields and select **Simulate update locally**. Compare again with the same options. SignalDesk should show **Already up to date** and one history entry.

Running the seed again preserves the original decision. The demo board is blocked from live research and Attio synchronisation.

## How the evidence reaches the CRM

```mermaid
flowchart TD
    A[Public board or fictional fixture] --> B[Group roles and check dates]
    B --> C[Calculate hiring score]
    C --> D{Review evidence}
    D -->|Reject| E[Keep decision history]
    D -->|Approve| F[Review local preview]
    F --> G[Compare current and proposed values]
    H[Optional reviewed AI report] --> G
    G --> I{Values changed?}
    I -->|No| J[Skip duplicate]
    I -->|Yes| K[Confirm update and any AI content]
    K --> L[Simulate by default or update one matched company]
```

### Scoring and limitations

| Matching sales groups | Hiring score |
| --- | --- |
| Fewer than three within 90 days | 0/35 |
| At least three within 90 days | 20/35 |
| At least three within 90 days and one within 30 days | 35/35 |

The researcher matches selected sales job titles and groups postings by internal job ID using the earliest visible publication date in each group. Two previously reviewed LaunchDarkly postings have explicit exceptions. Job groups are a proxy for vacancies. They cannot establish headcount growth, budget or purchasing plans.

The ten fictional accounts use a separate 100-point prioritisation model. CRM evaluation contributes 30 points, sales hiring 20, funding 15, a new sales leader 10 and expansion 10. A recent qualifying event adds 15 once. The dashboard flags CRM evaluation claims for verification. Manually recorded events on researched boards do not alter the hiring score.

### Optional research and reports

Enter a public Greenhouse board slug in **Hiring review** to fetch a snapshot over the internet. A board slug is the company identifier in a Greenhouse jobs URL. Verify the domain separately before comparing CRM fields.

In **AI Intelligence Centre**, review the prompt before sharing any public evidence with an AI service. Check the response against the sources and save it locally. **Saved AI Reports** offers individual views and PDF printing. Disable browser headers and footers to omit local URLs. AI content requires separate approval for inclusion in an update.

## Attio integration

The default command runs the CRM simulation. For a live test, use an authorised test workspace with one existing company matching the domain and three dedicated writable single-value company attributes.

| API slug | Type | Proposed content |
| --- | --- | --- |
| `signaldesk_hiring_score` | Number | Hiring score out of 35 |
| `signaldesk_eligible_groups` | Number | Eligible sales groups |
| `signaldesk_research` | Text | Research snapshot, approved action and optional reviewed report |

Start with `python signaldesk_v7.py --attio-read` for comparison. Enter the token at the hidden terminal prompt. The application needs object configuration read access and record read access. Live updates require record read-write access and an explicit launch with `--attio-write`. Review the record ID, domain and all three fields before confirming. The text field is replaced in full, so excluding AI content can remove an earlier AI report. No company is created.

See [Attio records](https://docs.attio.com/rest-api/endpoint-reference/records/list-records) and [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html).

## Reviewing changes

Compare the same report to check for duplicates. Selecting **Exclude AI content** proposes removing an existing report. Review any warning before proceeding. The warning recognises the SignalDesk report heading. Manually edited CRM text may lack that heading, so always review the full field.

For inline citations, paste plain Markdown such as `[role](https://...)` with the exact vacancy URL. Plain text copied without link destinations cannot recover those inline links. The report includes a separate list of supporting vacancies when the original snapshot is available.

## Development and privacy

Run `python -m unittest -v` for offline tests covering score boundaries, repeat seeding, the approval workflow, duplicate prevention and demo isolation.

- `monitor.py` schedules checks and records board activity.
- `signaldesk_v7.py` serves the local dashboard, stores decisions and handles CRM comparison.
- `rank_companies.py` calculates scores. `research_sales.py` and `review_hiring.py` provide matching and date handling.
- `approval.py` validates recommendations and reads compatible legacy brief formats.
- `data/companies.json` holds the fictional ranking dataset.

This is a single-user local prototype. SQLite files contain clear-text research and decisions. Keep them private and use a separate working folder for demonstrations. Only the fictional JSON dataset belongs in source control. Never commit credentials, exports or customer data.

## Next validation steps

Test concurrent edits and interrupted updates in a sandbox. Measure review time and correction rates with users before claiming productivity gains.