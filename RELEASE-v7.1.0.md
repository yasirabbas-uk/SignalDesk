# SignalDesk 7.1.0 | Reviewed Attio updates

Review hiring evidence, compare three fields against an existing Attio company and approve the changes before saving. A reviewer can include a separately approved AI-assisted brief. CRM simulation remains the default.

## Live pilot · 17 December 2026

The reviewer used Stripe’s public Greenhouse board as an example in an independent SignalDesk workspace. Stripe had no role in the test.

| Check | Observed result |
| --- | --- |
| Research | 101 of 137 sales groups eligible. Hiring score 35/35 measures vacancy activity only. |
| Approval | Corrected next action approved locally at 12:57 UTC. Six-section report included. |
| First comparison | Three empty fields on the stripe.com record. |
| Update | SignalDesk recorded the update at 13:03 UTC. Attio activity showed three attributes changed by the integration. |
| Repeat comparison | Score 35, eligible groups 101 and research all unchanged. Zero pending changes. |
| History | One visible entry for the same record with the approved values and report. |

The pilot ran on 7.1 RC1. This package changes version labels and documentation only. The automated suite covers 21 cases including ambiguous matches, wrong domains, invalid schemas and write guards. Run it with `python -m unittest -v`.

## Limits

The pilot covered one existing record. It did not exercise concurrent edits or interrupted writes. Review the target manually. The research field is replaced in full and local history contains sensitive text. Keep backups private. See [setup](START-7.1.txt).
