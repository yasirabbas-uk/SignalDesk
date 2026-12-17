"""Local watchlist and serial, read-only Greenhouse polling."""
from contextlib import contextmanager
import re
import threading
import time
from datetime import datetime, timezone
from html import escape
from urllib.error import HTTPError


class Monitor:
    def __init__(self, desk):
        self.d = desk
        self.busy = threading.Lock()

    @contextmanager
    def connect(self):
        with self.d.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS watch7(board TEXT PRIMARY KEY, hours INTEGER, due REAL);
            CREATE TABLE IF NOT EXISTS activity7(stamp TEXT, board TEXT, result TEXT);
            """)
            yield c

    def configure(self, raw, hours):
        names = list(dict.fromkeys(re.split(r'[,\s]+', raw.strip().lower().strip(','))))
        if hours not in (0, 6, 24) or len(names)>20 or any(
            not re.fullmatch('[a-z0-9_-]{1,65}', b) or self.d.fictional(b) for b in names):
            raise ValueError('Enter 1–20 public board slugs, separated by commas or spaces.')
        with self.connect() as c:
            for b in names:
                c.execute('INSERT OR REPLACE INTO watch7 VALUES(?,?,?)',
                          (b,hours,time.time()+hours*3600))
        return names

    def run(self, names=None):
        if not self.busy.acquire(False):
            return False
        try:
            with self.connect() as c:
                if names is None:
                    names=[b for b, in c.execute(
                        'SELECT board FROM watch7 WHERE hours>0 AND due<=?',(time.time(),))]
            for b in names:
                with self.connect() as c:
                    row=c.execute('SELECT hours FROM watch7 WHERE board=?',(b,)).fetchone()
                if not row:
                    continue
                try:
                    item=self.d.fetch(b)
                    item['fresh']=True
                    with self.d.LOCK:
                        old=self.d.state()[2].get(b)
                        result=('First scan' if not old else 'Unchanged' if
                                old['fingerprint']==item['fingerprint'] else 'Changed')
                        result+=f" · {item['n']} eligible · {item['points']}/35"
                        self.d.save('SCAN',item)
                except HTTPError as err:
                    result=f'Failed · HTTP {err.code} · check slug or retry later'
                except Exception as err:
                    result='Failed · '+type(err).__name__+' · check network and board data'
                with self.connect() as c:
                    c.execute('INSERT INTO activity7 VALUES(?,?,?)',(self.d.now(),b,result))
                    c.execute('UPDATE watch7 SET due=?+hours*3600 WHERE board=?',(time.time(),b))
        finally:
            self.busy.release()
        return True

    def loop(self):
        while True:
            try:
                self.run()
            except Exception as err:
                print('Monitoring paused for one minute', type(err).__name__)
            time.sleep(60)

    def action(self, f):
        op=f['op']
        if self.busy.locked():
            raise ValueError('A scan is in progress. Refresh the watchlist shortly.')
        if op=='save':
            self.configure(f.get('names',''),int(f['hours']))
        elif op=='remove':
            with self.connect() as c:
                c.execute('DELETE FROM watch7 WHERE board=?',(f['board'],))
        elif op=='scan':
            with self.connect() as c:
                names=[b for b, in c.execute('SELECT board FROM watch7 ORDER BY board')]
            if names:
                threading.Thread(target=self.run,args=(names,),daemon=True).start()
        else:
            raise ValueError('Unknown watchlist action.')
        return '/watch'

    def trends(self, scans):
        d=self.d
        groups={}
        for stamp,r in scans:
            groups.setdefault(r['board'],[]).append(r)
        body=''
        for b,series in sorted(groups.items()):
            peak=max(r['n'] for r in series)
            rows=''
            prev=None
            for r in series[-12:]:
                diff='—' if prev is None else f"{r['n']-prev:+d}"
                rows+=d.line(escape(r['day']),str(len(r['rows'])),str(r['n']),
                             d.bar(r['n'],peak),diff,str(r['points'])+'/35')
                prev=r['n']
            body+=f'<h3>{escape(d.brand(b))}</h3>'+d.table('Date|Groups|Eligible|Relative to peak|Change|Hiring',rows)
        return '<section><h2>Hiring trends</h2><p>Latest 12 snapshots per board, oldest first. Change compares eligible groups with the preceding displayed scan.</p>'+ (body or 'Run a scan to begin.')+'</section>'

    def view(self, scans, latest, pending):
        d=self.d
        def form(op, label, b='watch', controls=''):
            return ('<form method="post" action="/watch" class="row">'+
                    d.hidden(token=d.TOKEN,board=b,op=op)+controls+
                    '<button>'+label+'</button></form>')
        controls=('<label>Greenhouse board slugs<input name="names" required placeholder="stripe, launchdarkly"></label>'
                  '<label>Check every'+d.select('hours',{'0':'Manual only','6':'6 hours','24':'24 hours'},'0')+'</label>')
        out='<section><h2>Monitor companies</h2><p>Add up to 20 slugs at a time. Saving an existing slug changes its schedule. Automatic checks run while SignalDesk is open. Each scan saves evidence for human review.</p>'+form('save','Save to watchlist',controls=controls)
        with self.connect() as c:
            boards=list(c.execute('SELECT * FROM watch7 ORDER BY board'))
            logs=list(c.execute('SELECT * FROM activity7 ORDER BY rowid DESC LIMIT 30'))
        rows=''
        for b,h,due in boards:
            r=latest.get(b)
            link='<a href="'+d.link('/review',board=b)+'">'+escape(d.brand(b))+'</a>' if r else escape(d.brand(b))
            when=datetime.fromtimestamp(due,timezone.utc).strftime('%d %b %H:%M UTC') if h else 'Manual'
            rows+=d.line(link,str(h)+'h' if h else '—',when,
                         f"{r['n']} · {r['points']}/35" if r else 'No scan',
                         'Pending' if b in pending else '—',form('remove','Remove',b))
        if rows:
            out+=d.table('Company|Interval|Next check|Eligible · score|Review|Watchlist',rows)
            out+=('<p>Checking boards…</p><script>setTimeout(()=>location.reload(),3000)</script>' if self.busy.locked() else form('scan','Check all now'))
        out+='<p>Removing a board retains its history. A failed scan keeps the previous evidence.</p></section>'
        out+='<section><h2>Watchlist activity</h2><a href="/watch">Refresh results</a>'
        out+=d.table('Time|Board|Result',''.join(d.line(d.fmt(t),escape(b),escape(msg)) for t,b,msg in logs)) if logs else '<p>No checks yet.</p>'
        return out+'</section>'+self.trends(scans)
