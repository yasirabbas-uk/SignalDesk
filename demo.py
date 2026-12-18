"""Seed a single fictional hiring review without a network request."""
from datetime import date, timedelta
import signaldesk_v7 as desk

def sample():
    day = date.fromisoformat(desk.now()[:10])-timedelta(days=2)
    titles = ['Account Executive', 'Sales Development Representative',
              'Business Development Representative', 'Account Executive, EMEA']
    rows = []
    for i, age in enumerate([7, 45, 90, 91]):
        post = [str(i), titles[i], f'https://fablepeak.example/jobs/{i}']
        rows.append(dict(date=(day-timedelta(days=age)).isoformat(),
                         posts=[post], separate=False))
    return desk.report('fablepeak', day.isoformat(), rows)

def seed():
    if 'fablepeak' in desk.state()[2]:
        return 'Demo already present. Existing decisions kept.'
    desk.save('SCAN', sample())
    return 'Fictional Fablepeak review added. Use fablepeak.example in simulation.'

if __name__ == '__main__':
    print(seed())
