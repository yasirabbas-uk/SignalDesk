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

## One announcement arrived twice

Two Cloudflare sources carried the same sales leadership announcement. The press release feed supplied a new suggestion. The investor feed recorded a duplicate. After approval, a later scan found the same story on both sources and added no new review tasks. This matters because a second publication of the same event provides no additional reason to prioritise the account.

## What changed in Attio

On 18 December 2026 I reviewed a Cloudflare snapshot with 101 eligible sales groups out of 142. Hiring contributed 35 points and the leadership change added eight. The research queue showed 43/100. I kept the CRM hiring score at 35 and put the leadership evidence in the research text so the reviewer could trace both numbers.

| Decision point | Observed result |
| --- | --- |
| Before adding the test company | The domain lookup stopped because it could not identify one existing record. It created no company. |
| Read-only comparison after adding the company | Three empty fields would change. I excluded the optional AI report. |
| Approved live update in an independent Attio workspace | The activity log recorded three attribute changes. The hiring score was 35, the eligible count was 101 and the research text contained the supporting evidence. |
| Follow-up comparison | The same three values matched. The interface reported zero changes and offered no repeat update. |

I used public information in my own test workspace. The companies mentioned did not sponsor the pilots. The local simulation and the live update appear separately in the audit trail.

## Evidence and limitations

The v8.6.1 suite includes 99 automated tests, up from 27 at v7.2. They exercise duplicate detection, review decisions, ageing, corrections and CRM safeguards. The live evidence above comes from v8.6.0. I did not repeat the live update for this documentation release.

Headline rules can miss a reworded story. The observed CRM result covers one record and cannot establish team-wide adoption, lead quality or time savings.

## What I would test next

Give reviewers two accounts with the same score and different evidence. Ask them to explain which account they would research first and catch an intentionally stale recommendation before approval. Measure how often they catch it, how long the review takes and whether they mistake hiring activity for buying intent.

[Explore the implementation and try the demo](../README.md)
