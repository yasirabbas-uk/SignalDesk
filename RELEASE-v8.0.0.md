# SignalDesk v8.0.0 – Multi-signal research priority

Rank accounts for further research using seven evidence categories. Select a priority band in Overview, then open a company to inspect dates, score contributions and a suggested research step.

## Scoring

- Three qualifying sales job groups within 90 days earn 20 points. A group within 30 days adds 15 once that threshold is met.
- Additional signals are entered manually with a date, summary and public source. CRM evaluation earns 20, revenue operations 12, technology adoption 10, funding 10, sales leadership change 8 and expansion 5.
- Each additional category counts once within 90 days. Archiving the last qualifying entry removes those points. A source may support more than one category.
- High starts at 70, Medium at 40 and Low at 1. Zero means insufficient evidence. Pending results are provisional and rejected boards are excluded from rankings.

The weights are experimental and do not predict buying intent. The rolling score stays local. The saved hiring snapshot and separate Attio approval process remain in place. Active supporting evidence can still be included in the reviewed CRM research text.

## Validation

43 offline tests passed. In the fictional Pinewave scenario, adding funding and a sales leadership change raised priority from 52 to 70 while hiring stayed at 20/35. The RC2 Windows preview showed the High classification. No live CRM writes were made during these checks.

Use Python 3.11 or later. Run `python preview8.py` for a temporary demo or `python signaldesk_v7.py` for the persistent workspace. Demo evidence ages with the UTC date.
