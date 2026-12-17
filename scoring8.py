"""Local research ranking. No persistence or CRM dependencies."""
from datetime import date

WEIGHTS = {'CRM evaluation':20, 'Revenue operations':12, 'Technology adoption':10,
           'Funding':10, 'Sales leadership change':8, 'Expansion':5}

def evaluate(scan, events, today):
    age = lambda day: (today - date.fromisoformat(day)).days
    dates = [r['date'] for r in scan['rows'] if 0 <= age(r['date']) <= 90]
    valid = 0 <= age(scan['day']) <= 90
    hiring = 0
    if valid and len(dates) >= 3:
        hiring = 35 if age(max(dates)) <= 30 else 20
    reason = f'{len(dates)} groups within 90 days'
    if not valid:
        reason = 'Scan outside the scoring window. Refresh the board.'
    elif dates:
        reason += ' · newest ' + max(dates)
    parts = [('Sales hiring', hiring, 35, reason)]
    for kind, weight in WEIGHTS.items():
        days = sorted(d for _,k,d,_,_ in events if k == kind)
        eligible = [d for d in days if 0 <= age(d) <= 90]
        note = 'No evidence recorded'
        if days:
            note = f'{len(days)} outside the 90-day window'
        if eligible:
            note = 'Counted ' + eligible[-1]
            if len(days)>1:
                note += f' · {len(days)-1} other entries excluded'
        parts.append((kind, weight if eligible else 0, weight, note))
    return sum(p[1] for p in parts), parts
