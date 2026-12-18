# SignalDesk 8.6.0 | Multi-source discovery and Attio verification

18 December 2026

Accounts can now follow multiple sources independently. The Signal inbox adds presets for the Stripe UK newsroom, Cloudflare press releases and Cloudflare investor RSS. Diagnostics separate new suggestions from duplicates and explain headline or summary matches.

The discovery rules recognise regional operations and President of Revenue appointments. Commercial agreements with monetary amounts receive additional filtering. Historical replay helps test wording without adding evidence.

## Verification

The automated suite covers 96 tests. A separate manual test on one Cloudflare record in a live Attio workspace updated three attributes after approval. A subsequent read returned matching values for all three. That test excluded optional AI content. Historical replay covered expansion wording. The live feeds did not produce a qualifying expansion during this test.

## Upgrade notes

Stop previous instances and back up the project and database privately before upgrading. First use migrates subscriptions to allow several URLs per company. Restore the matching database backup with the older code if rolling back. The research field still stores structured text. Reworded announcements can require manual duplicate review.
