"""Read public newsroom feeds. Keep candidates separate from approved evidence."""
import re, socket, ipaddress, threading, time, ssl, http.client
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urljoin, urlunsplit
from xml.etree import ElementTree as ET
from html import escape as esc

RULES={
 'Funding':r'\b(raises?|raised|secures?|closes?|announces?)\b.{0,65}(?:\b(?:funding|financing|investment|series [a-z]|seed round)\b|[$£€]\s*\d)|\b(?:funding round|series [a-z] funding)\b',
 'Sales leadership change':r'\b(appoints?|names?|hires?|welcomes?|promotes?|joins?|new)\b.{0,80}\b(chief revenue officer|cro|chief sales officer|(?:vp|vice president|head|director) of (?:global )?sales|sales director|vp sales)\b',
 'Expansion':r'\b(opens?|launches?|unveils?|establishes?)\b.{0,60}\b(office|headquarters|regional hub)\b|\b(expands? into|enters? (?:the )?.{1,45} market)\b'}
busy=threading.Lock()

def address(url):
    p=urlsplit(url)
    if (not url.startswith('https://') or not p.hostname or p.username is not None or
        p.port not in (None,443) or re.search(r'[\s\\\x00-\x1f]',url) or len(url)>1500 or
        not re.fullmatch('[a-zA-Z0-9.-]+',p.hostname) or '.' not in p.hostname):
        raise ValueError('Use a public HTTPS URL without credentials.')
    return p

def download(url):
    p=address(url)
    ip=socket.getaddrinfo(p.hostname,443,type=socket.SOCK_STREAM)[0][4][0]
    addr=ipaddress.ip_address(ip)
    if not addr.is_global or addr.is_multicast or addr.is_reserved:raise ValueError('Public addresses only.')
    conn=http.client.HTTPSConnection(p.hostname,timeout=10,context=ssl.create_default_context())
    conn._create_connection=lambda *a,**kw:socket.create_connection((ip,443),timeout=10)
    try:
        conn.request('GET',urlunsplit(('', '',p.path or '/',p.query,'')),headers={'User-Agent':'SignalDesk/8.1'})
        response=conn.getresponse()
        if response.status!=200:raise ValueError('Supply the final feed URL.')
        return response.read(1500001)
    finally:conn.close()

def parse(raw,url,today,skipped=None):
    if len(raw)>1500000:raise ValueError('Feed too large.')
    text=raw.decode('utf-8-sig')
    if re.search('<!DOCTYPE|<!ENTITY|\x00',text,re.I):raise ValueError('Unsupported XML.')
    root=ET.fromstring(text)
    for node in root.iter():node.tag=node.tag.split('}')[-1]
    if root.tag not in ('rss','feed','RDF'):raise ValueError('Expected RSS or Atom.')
    for item in root.iter():
        if item.tag not in ('item','entry'):continue
        title=' '.join((item.findtext('title') or '').split())
        stamp=item.findtext('pubDate') or item.findtext('published') or item.findtext('date')
        href=next((l.get('href') or l.text for l in item.findall('link') if l.get('rel','alternate')=='alternate'),None)
        if not stamp and item.tag=="entry" and item.findtext("updated") and skipped is not None:skipped.append(1)
        if not stamp or not href or not 5<=len(title)<=400:continue
        try:
            try: dt=datetime.fromisoformat(stamp.strip())
            except ValueError:dt=parsedate_to_datetime(stamp.strip())
            day=(dt.astimezone(timezone.utc) if dt.tzinfo else dt).date()
            link=urljoin(url,href.strip())
            p=address(link)
            if not 0<=(today-day).days<=90:continue
        except (ValueError,OverflowError,TypeError):continue
        for kind,pattern in RULES.items():
            if re.search(pattern,title,re.I):
                yield kind,day.isoformat(),title,link,p.hostname+p.path.rstrip('/')

def init(d):
    with d.db() as c:
        c.execute('BEGIN IMMEDIATE')
        c.execute('CREATE TABLE IF NOT EXISTS feeds81(board TEXT PRIMARY KEY,url TEXT, due REAL, status TEXT)')
        schema="CREATE TABLE IF NOT EXISTS inbox81(id INTEGER PRIMARY KEY, board TEXT,kind TEXT,day TEXT,title TEXT,url TEXT,feed TEXT,identity TEXT,headline TEXT,state TEXT DEFAULT 'Pending',stamp TEXT, UNIQUE(board,kind,identity),UNIQUE(board,kind,headline,day))"
        c.execute(schema)
        old=c.execute("SELECT sql FROM sqlite_master WHERE name='inbox81'").fetchone()[0]
        if 'unique(board,kind,headline)' in ''.join(old.lower().split()):
            c.execute('ALTER TABLE inbox81 RENAME TO inbox81_old84')
            c.execute(schema)
            c.execute('INSERT INTO inbox81 SELECT * FROM inbox81_old84')
            c.execute('DROP TABLE inbox81_old84')

def ingest(c,b,url,raw,today):
    count=0
    for k,day,title,link,identity in parse(raw,url,today):
        # Preserve article IDs on sites using query-based permalinks.
        if '?' in link:
            from urllib.parse import parse_qsl
            identity+=str(sorted((key,val) for key,val in parse_qsl(urlsplit(link).query) if not key.lower().startswith(('utm_','fbclid','gclid'))))
            identity=identity.removesuffix('[]')
        headline=re.sub(r'\W+',' ',title.casefold()).strip()
        count+=c.execute('INSERT OR IGNORE INTO inbox81(board,kind,day,title,url,feed,identity,headline) VALUES(?,?,?,?,?,?,?,?)',(b,k,day,title,link,url,identity,headline)).rowcount
    return count

def scan(d,b):
    with busy:
        with d.db() as c:row=c.execute('SELECT url FROM feeds81 WHERE board=?',(b,)).fetchone()
        if not row or d.fictional(b):return
        url=row[0]
        try:
            raw=download(url)
            skipped=[]
            records=list(parse(raw,url,date.fromisoformat(d.now()[:10]),skipped))
        except (ValueError,ET.ParseError,OSError,http.client.HTTPException,OverflowError):
            raw=None
        with d.db() as c:
            c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT url FROM feeds81 WHERE board=?',(b,)).fetchone()!=row:return
            result='Feed unavailable. Check the final HTTPS URL and XML format.'
            if raw is not None:
                n=ingest(c,b,url,raw,date.fromisoformat(d.now()[:10]))
                result=f'{len(records)} matching signals · {n} new'
                if skipped:result+=f' · Atom entries skipped (update date only) · {len(skipped)}'
            c.execute('UPDATE feeds81 SET due=?,status=? WHERE board=?',(time.time()+21600,d.now()[:16]+' UTC · '+result,b))

def loop(d):
    while True:
        try:
            with d.db() as c:boards=list(c.execute('SELECT board FROM feeds81 WHERE due<=?',(time.time(),)))
            for b, in boards:scan(d,b)
        except sqlite3.Error:pass
        time.sleep(60)

import sqlite3
def action(d,b,f):
    init(d)
    if b not in d.state()[2]:raise ValueError('Unknown company.')
    op=f['op']
    if op in ('save','remove','scan'):
        if d.fictional(b):raise ValueError('Demo feeds are offline.')
        with d.db() as c:
            if op=='save':
                url=f['url'].strip()
                address(url)
                if urlsplit(url).query or urlsplit(url).fragment or not url.isascii():raise ValueError('Use a public feed with no query string.')
                c.execute('INSERT OR REPLACE INTO feeds81 VALUES(?,?,?,?)',(b,url,time.time()+600,'Checking feed'))
            if op=='remove':c.execute('DELETE FROM feeds81 WHERE board=?',(b,))
        if op!='remove':scan(d,b)
    elif op in ('Approved','Rejected'):
        d.events5(b)
        with d.db() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute("SELECT kind,day,title,url FROM inbox81 WHERE id=? AND board=? AND state='Pending'",(f['id'],b)).fetchone()
            if not row:raise ValueError('Already reviewed or company changed.')
            k,day,title,url=row
            if op=='Approved':
                if f.get('checked')!='yes':raise ValueError('Check the source and company first.')
                today=date.fromisoformat(d.now()[:10])
                event=date.fromisoformat(f['day'])
                summary=f['summary'].strip()
                if not 0<=(today-event).days<=90 or not 5<=len(summary)<=800:raise ValueError('Check event date and summary.')
                if c.execute('SELECT 1 FROM signals5 WHERE board=? AND kind=? AND url=? AND active=1',(b,k,url)).fetchone():raise ValueError('Evidence already recorded. Reject the duplicate.')
                c.execute('INSERT INTO signals5(board,kind,day,summary,url) VALUES(?,?,?,?,?)',(b,k,event.isoformat(),summary,url))
            c.execute('UPDATE inbox81 SET state=?,stamp=? WHERE id=?',(op,d.now(),f['id']))
    else:raise ValueError('Unknown action.')
    return '/inbox'

def view(d,boards,args,latest,review_status):
    init(d)
    with d.db() as c:
        feeds=list(c.execute('SELECT board,url,status FROM feeds81'))
        items=list(c.execute('SELECT id,board,kind,day,title,url,feed,state,stamp FROM inbox81 ORDER BY day DESC,id'))
    pending=sum(i[-2]=='Pending' for i in items)
    out=d.tiles(*[(label,count,anchor) for label,count,anchor in [
        ('Awaiting review',pending,'#queue'),('Approved',sum(i[-2]=='Approved' for i in items),'#past'),
        ('Rejected',sum(i[-2]=='Rejected' for i in items),'#past'),('Active feeds',len(feeds),'#feeds')]])
    out+='''<section id="feeds"><div class="spread"><h2>Newsroom feeds</h2><a href="/priority">Compare scores →</a></div>
    <p>Check one public RSS or Atom feed per researched company every six hours while SignalDesk runs. Headline matches are suggestions. Only approved evidence affects research priority.</p>'''
    live={b:name for b,name in boards.items() if not d.fictional(b)}
    if live:
        out+=f'''<form class="row" method="post" action="/inbox">{d.hidden(token=d.TOKEN,op="save")}
        <label>Company{d.select("board",live,"")}</label><label>Company newsroom feed<input type="url" required name="url" placeholder="https://…/feed.xml"></label>
        <button>Save and check</button></form><p>Saving replaces the selected company’s feed. Use a public URL without tokens or query parameters.</p>'''
    else:out+='<a href="/review">Research a Greenhouse board to connect a feed →</a>'
    for b,url,status in feeds:
        out+=f'''<form class="row" action="/inbox" method="post">{d.hidden(board=b,token=d.TOKEN)}
        <strong>{esc(d.brand(b))}</strong> {esc(url)} <button name="op" value="scan">Check now</button>
        <button class="soft" name="op" value="remove">Stop monitoring</button></form><p>{esc(status)}</p>'''
    out+='</section><section id="queue"><div class="spread"><h2>Review announcements</h2><a href="/inbox">Reset filters</a></div>'
    options=[('company','Company',{b:d.brand(b) for b in sorted({r[1] for r in items})},1),
             ('signal','Signal',{k:k for k in sorted({r[2] for r in items})},2),
             ('decision','Decision',{k:k for k in ('Pending','Approved','Rejected')},7)]
    out+='<form class="row" action="/inbox#queue">'
    for field,label,values,index in options:
        choice=args.get(field,'')
        if choice in values:
            items=[r for r in items if r[index]==choice]
        out+='<label>'+label+d.select(field,{'':'All',**values},choice)+'</label>'
    out+=f'<button>Filter</button></form><p>{len(items)} matching announcements · Score previews use the suggested event date. Editing it can change the result.</p></section>'
    if not any(r[7]=='Pending' for r in items):out+='<section>No announcements awaiting review with these filters.</section>'
    today=d.date.fromisoformat(d.now()[:10])
    cache={}
    history=''
    for i,b,k,day,title,url,feed,state,stamp in items:
        name=esc(d.brand(b))
        profile=d.link('/profile',board=b)+'#priority'
        demo=d.fictional(b)
        source='Fictional source · no external link' if demo else f'<a href="{esc(url)}" rel="noreferrer noopener" target="_blank">Read original ↗ · {esc(urlsplit(url).hostname)}</a>'
        if state!='Pending':
            colour='#d9f6ec;color:#125a47' if state=='Approved' else '#ffe4e4;color:#922525'
            chip=f'<em style="white-space:nowrap;background:{colour}">{esc(state)}</em>'
            when=d.datetime.fromisoformat(stamp)
            history+=d.line(f'<a href="{profile}">{name}</a>',esc(k),esc(title)+'<br><small>'+source+'</small>',f'<time style="white-space:nowrap">{day}</time>',chip,when.strftime('<time style="white-space:nowrap">%d %b %Y<br>%H:%M</time>'))
            continue
        impact='Excluded from rankings'
        if b in latest and review_status(b).upper()!='REJECTED':
            if b not in cache:
                events=d.events5(b)
                cache[b]=(events,d.evaluate(latest[b],events,today)[0])
            events,before=cache[b]
            after=d.evaluate(latest[b],events+[(0,k,day,title,url)],today)[0]
            change=f'+{after-before}' if after>before else 'No change'
            impact=f'{before} → {after}/100 · {change}'
        out+=f'''<section id="story-{i}" class="note"><div class="spread"><a href="{profile}">{name} ↗</a>
        <strong>{esc(k)}</strong> {d.badge('Pending')}</div>
        <h2>{esc(title)}</h2><div class="spread"><small>Published {day} · {source}</small><strong>Projected priority · {impact}</strong></div>
        <details><summary>Review announcement</summary>
        <small>Feed · {esc(feed)}</small>
        <form method="post" action="/inbox">{d.hidden(board=b,token=d.TOKEN,id=str(i),op='Approved')}
        <div class="row"><label>Event date<input name="day" type="date" required value="{day}"></label></div>
        <label>Confirmed event<textarea required name="summary" maxlength="800" rows="2">{esc(title)}</textarea></label>
        <label><input type="checkbox" name="checked" value="yes" required> I checked the company, event and date against the {'fictional example' if demo else 'original source'}.</label>
        <button>Approve for {name}</button></form>
        <form method="post" action="/inbox">{d.hidden(board=b,token=d.TOKEN,id=str(i),op='Rejected')}<button class="soft">Reject suggestion</button></form></details></section>'''
    return out+'<section id="past"><h2>Review history</h2><p>Approval adds local evidence. Archive it on the company profile to remove its contribution. CRM updates require separate approval.</p>'+ (d.table('Company|Signal|Headline and source|Published|Decision|Reviewed (UTC)',history) if history else 'No matching decisions.')+'</section>'
