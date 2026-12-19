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

from html import unescape
from collections import Counter

RULES['Expansion'] = (
    r'\b(?:opens?|opened|opening|launches|unveils?|establishes|established)\b[^.!?]{0,60}\b(?:offices?|headquarters|regional hubs?|operations centres?)\b'
    r'|\b(?:expand(?:s|ed|ing)?|expansion) (?:into|to) (?!include\b|support\b|cover\b)[\w-]+(?: [\w-]+){0,2}'
    r'|\b(?:enters?|entered|entering) (?:[\w-]+ ){1,5}markets?\b'
    r'|\b(?:expand(?:s|ed|ing)?|grow(?:s|ing)?) (?:its |our |their )?(?:global |regional |international )?(?:presence|footprint|operations) (?:in|to|across|into) [\w-]+'
    r'|\b(?:international|geographic(?:al)?|overseas) expansion (?:into|across|in|to) [\w-]+'
    r'|\b(?:launches|launched|launching|begins operations|starts operations) in (?-i:[A-Z])[\w-]+'
)

STRIPE='https://stripe.com/gb/newsroom/news'
CLOUD='https://www.cloudflare.com/press/press-releases/'
IR='https://cloudflare.net/rss/pressrelease.aspx'
PRESETS={STRIPE:('stripe','Stripe UK newsroom'),CLOUD:('cloudflare','Cloudflare press releases'),IR:('cloudflare','Cloudflare investor RSS')}
def source_label(b,url):
    if url in PRESETS and PRESETS[url][0]==b:return 'Official · '+PRESETS[url][1]
    if (b,url) in [('stripe','https://stripe.com/blog/feed.rss'),('cloudflare','https://blog.cloudflare.com/rss/')]:return 'Official blog'
    return 'Custom RSS / Atom · verify publisher'

def newsroom(raw,url):
    if len(raw)>1500000:raise ValueError('Page too large')
    html=raw.decode('utf-8-sig')
    root=ET.Element('rss')
    stripe=url==STRIPE
    cards=re.findall(r'<article\b[^>]*>(.*?)</article>' if stripe else r'<li\b[^>]*data-kind="press-release"[^>]*>(.*?)</li>',html,re.S|re.I)
    for card in cards:
        stamp=re.search(r'<time\b[^>]*datetime="([^"]+)"',card)
        heading=re.search(r'<h1\b[^>]*>(.*?)</h1>' if stripe else r'<h3\b[^>]*>(.*?)</h3>',card,re.S)
        if not heading or not stamp:continue
        link=re.search(r'href="([^"]+)"',heading[1] if stripe else card)
        if not link:continue
        href=urljoin(url,unescape(link[1]))
        if address(href).hostname!=address(url).hostname:continue
        title=' '.join(unescape(re.sub('<[^>]*>',' ',heading[1])).split())
        node=ET.SubElement(root,'item')
        for field,val in [('title',title),('pubDate',stamp[1]),('link',href)]:
            ET.SubElement(node,field).text=val
    if not len(root):raise ValueError('Newsroom layout not recognised')
    return ET.tostring(root,encoding='utf-8')

RULES['Expansion']+=r'|\bexpands? (?:EMEA|APAC|LATAM|European|Asian|regional|global) operations\b|\bexpands? in (?-i:[A-Z][a-z]+)\b|\bopening of (?:a |its )?new (?:office|headquarters)\b'
RULES['Sales leadership change']+=r'|\b(?:appoints?|names?|hires?|welcomes?|promotes?|new)\b.{0,80}\bpresident of (?:global )?revenue\b'

def expansion_match(text, company):
    for match in re.finditer(RULES['Expansion'],text,re.I):
        prefix=re.split(r'[.!?]',text[:match.start()])[-1].strip()
        if re.search(r'\b(?:customers?|clients?|merchants?|users?|products?|features?|software|services?|platform|network|coverage|beta|api|plans? to|aims? to|may|could|will|helping|helps?|how to|does not|not|never)\b',prefix,re.I):
            continue
        if re.search(r'\b(?:beta|payments|features?|products?|services?|software|cloud|ai|new verticals|production)\b',match.group(),re.I):
            continue
        if 'launch' in match.group().lower() and ' in ' in match.group().lower():
            if prefix.casefold() not in ('we',company.casefold()):
                continue
        return match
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

def parse(raw,url,today,skipped=None,stats=None,reasons=None,company=""):
    if stats is None: stats=Counter()
    if len(raw)>1500000:raise ValueError('Feed too large.')
    text=raw.decode('utf-8-sig')
    if re.search('<!DOCTYPE|<!ENTITY|\x00',text,re.I):raise ValueError('Unsupported XML.')
    root=ET.fromstring(text)
    for node in root.iter():node.tag=node.tag.split('}')[-1]
    if root.tag not in ('rss','feed','RDF'):raise ValueError('Expected RSS or Atom.')
    for item in root.iter():
        if item.tag not in ('item','entry'):continue
        stats['articles']+=1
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
            if not 0<=(today-day).days<=90:
                stats['outside']+=1
                continue
        except (ValueError,OverflowError,TypeError):continue
        stats['eligible']+=1
        summary=''
        for tag in ('description','summary'):
            node=item.find(tag)
            if node is not None:
                summary=' '.join(unescape(re.sub(r'<[^>]{0,500}>',' ',' '.join(node.itertext())[:3000])).split())
                if summary:break
        for kind,pattern in RULES.items():
            field='Headline'
            if kind=='Expansion':
                match=expansion_match(title,company)
                if not match:
                    field='Summary'
                    for sentence in re.split(r'(?<=[.!?])\s+',summary):
                        if not re.search(r'\bwe\b',sentence,re.I) and not (company and re.search(r'\b'+re.escape(company)+r'\b',sentence,re.I)):
                            continue
                        match=expansion_match(sentence,company)
                        if match:break
            else:
                match=re.search(pattern,title,re.I)
            if kind=='Funding' and match:
                if re.search(r'\b(?:agreement|contract|deal|partnership|acquisition|revenue|sales)\b',title,re.I) and not re.search(r'\b(?:funding|financing|series [a-z]|seed round)\b',title,re.I):continue
                if re.search(r'\bannounces?\b',match.group(),re.I) and not re.search(r'\b(?:investment|funding|financing|series [a-z]|seed round)\b',title,re.I):continue
            if match:
                stats[kind]+=1
                if reasons is not None:
                    reasons[kind,link,title]=field+' · '+match.group()
                yield kind,day.isoformat(),title,link,p.hostname+p.path.rstrip('/')

def init(d):
    with d.db() as c:
        c.execute('BEGIN IMMEDIATE')
        c.execute('CREATE TABLE IF NOT EXISTS feeds81(board TEXT PRIMARY KEY,url TEXT, due REAL, status TEXT)')
        if not any(r[1]=='url' and r[5] for r in c.execute('PRAGMA table_info(feeds81)')):
            c.execute('CREATE TABLE sources86(board TEXT,url TEXT,due REAL,status TEXT,PRIMARY KEY(board,url))')
            c.execute('INSERT INTO sources86 SELECT board,url,due,status FROM feeds81')
            c.execute('DROP TABLE feeds81')
            c.execute('ALTER TABLE sources86 RENAME TO feeds81')
        schema="CREATE TABLE IF NOT EXISTS inbox81(id INTEGER PRIMARY KEY, board TEXT,kind TEXT,day TEXT,title TEXT,url TEXT,feed TEXT,identity TEXT,headline TEXT,state TEXT DEFAULT 'Pending',stamp TEXT, UNIQUE(board,kind,identity),UNIQUE(board,kind,headline,day))"
        c.execute('CREATE TABLE IF NOT EXISTS reasons85(id INTEGER PRIMARY KEY,reason TEXT)')
        c.execute(schema)
        old=c.execute("SELECT sql FROM sqlite_master WHERE name='inbox81'").fetchone()[0]
        if 'unique(board,kind,headline)' in ''.join(old.lower().split()):
            c.execute('ALTER TABLE inbox81 RENAME TO inbox81_old84')
            c.execute(schema)
            c.execute('INSERT INTO inbox81 SELECT * FROM inbox81_old84')
            c.execute('DROP TABLE inbox81_old84')

def ingest(c,b,url,raw,today,records=None,reasons=None):
    count=0
    for k,day,title,link,identity in (records if records is not None else parse(raw,url,today,company=b)):
        # Preserve article IDs on sites using query-based permalinks.
        if '?' in link:
            from urllib.parse import parse_qsl
            identity+=str(sorted((key,val) for key,val in parse_qsl(urlsplit(link).query) if not key.lower().startswith(('utm_','fbclid','gclid'))))
            identity=identity.removesuffix('[]')
        headline=re.sub(r'\W+',' ',title.casefold()).strip()
        # Syndicated releases can cross midnight between publishers.
        if c.execute('SELECT 1 FROM inbox81 WHERE board=? AND kind=? AND headline=? AND feed<>? AND abs(julianday(day)-julianday(?))<=1',(b,k,headline,url,day)).fetchone():continue
        cur=c.execute('INSERT OR IGNORE INTO inbox81(board,kind,day,title,url,feed,identity,headline) VALUES(?,?,?,?,?,?,?,?)',(b,k,day,title,link,url,identity,headline))
        count+=cur.rowcount
        if cur.rowcount and reasons:
            c.execute('INSERT OR REPLACE INTO reasons85 VALUES(?,?)',(cur.lastrowid,reasons[k,link,title]))
    return count

def scan(d,b,url=None):
    if url is None:
        with d.db() as c:urls=list(c.execute('SELECT url FROM feeds81 WHERE board=?',(b,)))
        for source, in urls:scan(d,b,source)
        return
    with busy:
        with d.db() as c:row=c.execute('SELECT url FROM feeds81 WHERE board=? AND url=?',(b,url)).fetchone()
        if not row or d.fictional(b):return
        url=row[0]
        try:
            raw=download(url)
            if url in (STRIPE,CLOUD):raw=newsroom(raw,url)
            skipped=[]; stats=Counter(); reasons={}
            records=list(parse(raw,url,date.fromisoformat(d.now()[:10]),skipped,stats,reasons,d.brand(b)))
        except (ValueError,ET.ParseError,OSError,http.client.HTTPException,OverflowError):
            raw=None
        with d.db() as c:
            c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT url FROM feeds81 WHERE board=? AND url=?',(b,url)).fetchone()!=row:return
            result='Feed unavailable. Check the final HTTPS URL and XML format.'
            if raw is None and url in (STRIPE,CLOUD):result='Newsroom unavailable. Check access, page size or layout.'
            if raw is not None:
                n=ingest(c,b,url,raw,date.fromisoformat(d.now()[:10]),records,reasons)
                result=f'{len(records)} matching signals · {n} new'
                result+=f" · Articles {stats['articles']} · Eligible (0–90 days) {stats['eligible']} · Outside window {stats['outside']} · Invalid or incomplete {stats['articles']-stats['eligible']-stats['outside']} · Expansion {stats['Expansion']} · Funding {stats['Funding']} · Sales leadership {stats['Sales leadership change']} · Duplicates {len(records)-n}"
                if skipped:result+=f' · Atom entries skipped (update date only) · {len(skipped)}'
            c.execute('UPDATE feeds81 SET due=?,status=? WHERE board=? AND url=?',(time.time()+21600,d.now()[:16]+' UTC · '+result,b,url))

def loop(d):
    while True:
        try:
            with d.db() as c:boards=list(c.execute('SELECT board,url FROM feeds81 WHERE due<=?',(time.time(),)))
            for b,url in boards:scan(d,b,url)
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
                if url in PRESETS and PRESETS[url][0]!=b:raise ValueError('Select the matching company.')
                if urlsplit(url).query or urlsplit(url).fragment or not url.isascii():raise ValueError('Use a public feed with no query string.')
                c.execute('INSERT OR REPLACE INTO feeds81 VALUES(?,?,?,?)',(b,url,time.time()+600,'Checking feed'))
            else:
                url=f.get('url','')
                if not url:
                    rows=list(c.execute('SELECT url FROM feeds81 WHERE board=?',(b,)))
                    if len(rows)!=1:raise ValueError('Select one source.')
                    url=rows[0][0]
                if op=='remove':c.execute('DELETE FROM feeds81 WHERE board=? AND url=?',(b,url))
        if op!='remove':scan(d,b,url)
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
        reasons=dict(c.execute("SELECT id,reason FROM reasons85"))
        feeds=list(c.execute('SELECT board,url,status FROM feeds81'))
        items=list(c.execute('SELECT id,board,kind,day,title,url,feed,state,stamp FROM inbox81 ORDER BY day DESC,id'))
    pending=sum(i[-2]=='Pending' for i in items)
    out=d.tiles(*[(label,count,anchor) for label,count,anchor in [
        ('Awaiting review',pending,'#queue'),('Approved',sum(i[-2]=='Approved' for i in items),'#past'),
        ('Rejected',sum(i[-2]=='Rejected' for i in items),'#past'),('Active feeds',len(feeds),'#feeds')]])
    out+='''<section id="feeds"><div class="spread"><h2>Newsroom feeds · Discovery 8.6.1</h2><a href="/priority">Compare scores →</a></div>
    <p>Check connected feeds and newsroom headlines every six hours while SignalDesk runs. Expansion checks headlines and feed summaries. Funding and sales leadership use headlines. Verify each suggestion. Only approved evidence affects research priority.</p>'''
    live={b:name for b,name in boards.items() if not d.fictional(b)}
    if live:
        out+=f'''<form class="row" method="post" action="/inbox">{d.hidden(token=d.TOKEN,op="save")}
        <label>Company{d.select("board",live,"")}</label><label>Company newsroom feed<input type="url" required name="url" placeholder="https://…/feed.xml"></label>
        <button>Save and check</button></form><p>Each URL is monitored separately. Use a public URL without tokens or query parameters.</p>'''
    else:out+='<a href="/review">Research a Greenhouse board to connect a feed →</a>'
    for source,(board,name) in PRESETS.items():
        if board in live and not any(row[:2]==(board,source) for row in feeds):
            out+=f'<form method="post" action="/inbox">{d.hidden(token=d.TOKEN,op="save",board=board,url=source)}<button class="soft">Add {esc(name)}</button></form>'
    for b,url,status in feeds:
        out+=f'''<form class="row" action="/inbox" method="post">{d.hidden(board=b,token=d.TOKEN,url=url)}
        <strong>{esc(d.brand(b))}</strong> {esc(source_label(b,url))} · {esc(url)} <button name="op" value="scan">Check now</button>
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
        <h2>{esc(title)}</h2><p>Matched on {esc(reasons.get(i,"earlier scan · verify original"))}</p><div class="spread"><small>Published {day} · {source}</small><strong>Projected priority · {impact}</strong></div>
        <details><summary>Review announcement</summary>
        <small>{esc(source_label(b,feed))} · {esc(feed)}</small>
        <form method="post" action="/inbox">{d.hidden(board=b,token=d.TOKEN,id=str(i),op='Approved')}
        <div class="row"><label>Event date<input name="day" type="date" required value="{day}"></label></div>
        <label>Confirmed event<textarea required name="summary" maxlength="800" rows="2">{esc(title)}</textarea></label>
        <label><input type="checkbox" name="checked" value="yes" required> I checked the company, event and date against the {'fictional example' if demo else 'original source'}.</label>
        <button>Approve for {name}</button></form>
        <form method="post" action="/inbox">{d.hidden(board=b,token=d.TOKEN,id=str(i),op='Rejected')}<button class="soft">Reject suggestion</button></form></details></section>'''
    return out+'<section id="past"><h2>Review history</h2><p>Approval adds local evidence. Archive it on the company profile to remove its contribution. CRM updates require separate approval.</p>'+ (d.table('Company|Signal|Headline and source|Published|Decision|Reviewed (UTC)',history) if history else 'No matching decisions.')+'</section>'
