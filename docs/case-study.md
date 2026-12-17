# SignalDesk | When should hiring evidence change a CRM record?

**Yasir Abbas · Independent project · December 2026**  
Product design, Python development, API integration and testing

A company can score 35 out of 35 for hiring while its buying plans remain unknown. I built SignalDesk to help a sales researcher explain that distinction to the person deciding whether to update Attio.

![Overview with seven fictional companies awaiting review](overview-rc2.webp)

*Interface examples throughout this case study come from the 7.2 RC2 demonstration. All accounts pictured are fictional.*

## One score hid a useful difference

In the demo, Fablepeak and Orbitvale both score 35. Fablepeak has three eligible sales groups and Orbitvale has twelve. Sorting by score alone hides that difference. I added a way to switch between the hiring score and the underlying count, then open an account directly from the chart.

Three distinct qualifying sales groups within 90 days earn 20 points. A qualifying role within 30 days adds 15 once that threshold is met. A reviewer can check which roles qualified, including an example at the 90-day boundary.

![Analytics showing eligible group counts alongside the review queue](analytics-rc2.webp)

## A reviewer caught a real editing mistake

During the Stripe pilot, part of the default recommendation remained after a replacement was pasted into the next-action field. The preview exposed the stray text. I corrected the recommendation and approved the revised version before updating Attio.

That experience shaped the review flow. The researcher can revise an action while preserving the original decision. A separate comparison shows what will change in Attio. Including an AI-assisted report requires its own approval because replacing the full research field can also remove an earlier report.

![A pending Fablepeak decision prevents CRM staging](review-rc2.webp)

## What I verified

| Check | Observed result |
| --- | --- |
| Controlled test record | Three values were written and read back. A repeat attempt sent no write. The test values were restored. |
| Stripe pilot on 7.1 RC1 | The 17 December snapshot contained 101 eligible groups out of 137. Attio recorded a score of 35, a count of 101 and the approved research. A repeat comparison found zero differences across the three fields. |
| 7.2 release | 27 automated tests passed offline. The release validation did not repeat the live CRM write. |

The live pilot demonstrated a single-record workflow. It provides no estimate of time saved, lead quality or performance across a sales team.

## What I would test next

Give reviewers two accounts with the same score and different evidence. Ask them to explain which account they would research first and catch an intentionally stale recommendation before approval. Measure how often they catch it, how long the review takes and whether they mistake hiring activity for buying intent.

[Explore the implementation and try the demo](../README.md)
