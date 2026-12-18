"""Local snapshots and deduplicated alerts. Never calls Attio."""
import time
from datetime import date,timedelta,datetime,timezone
from html import escape as e
from scoring8 import evaluate

def init(d):
    d.discovery81.init(d)
    with d.watch.connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS scores82(id INTEGER PRIMARY KEY, board TEXT, stamp TEXT, total INTEGER);
        CREATE INDEX IF NOT EXISTS score_board82 ON scores82(board,id);
        CREATE TABLE IF NOT EXISTS alerts82(id INTEGER PRIMARY KEY, ref TEXT UNIQUE, board TEXT, stamp TEXT, kind TEXT, body TEXT, seen INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS prefs82(id INTEGER PRIMARY KEY, gain INTEGER, horizon INTEGER, news INTEGER);
        INSERT OR IGNORE INTO prefs82 VALUES(1,1,7,1);
        """)

def sample(d):
    with d.LOCK:
        init(d)
        _,_,latest,prior,pending,_=d.state()
        stamp=d.now()
        today=date.fromisoformat(stamp[:10])
        values=d.batch84(latest)
        with d.db() as c:
            c.execute('BEGIN IMMEDIATE')
            gain,horizon,news=c.execute('SELECT gain,horizon,news FROM prefs82').fetchone()
            def notify(ref,b,kind,text,enabled=True):
                c.execute('INSERT OR IGNORE INTO alerts82(ref,board,stamp,kind,body,seen) VALUES(?,?,?,?,?,?)',
                          (ref,b,stamp,kind,text,0 if enabled else -1))
            for i,b,k,title in c.execute("SELECT id,board,kind,title FROM inbox81 WHERE state='Pending'"):
                notify('news:'+str(i),b,k,title,news)
            for b,scan in latest.items():
                prev=c.execute('SELECT total,stamp FROM scores82 WHERE board=? ORDER BY id DESC LIMIT 1',(b,)).fetchone()
                excluded=b not in pending and prior[b][0].upper()=='REJECTED'
                total,parts=evaluate(scan,values[b],today)
                if excluded:total=None
                if not prev or prev[0]!=total or prev[1][:10]!=stamp[:10]:
                    row=c.execute('INSERT INTO scores82(board,stamp,total) VALUES(?,?,?)',(b,stamp,total))
                    if prev and prev[0] is not None and total is not None and total-prev[0]>=gain:
                        notify('gain:'+str(row.lastrowid),b,'Priority increased',f'{prev[0]} → {total}/100  ·  +{total-prev[0]} points')
                if excluded or not horizon:continue
                active={k:v for k,v,_,_ in parts if v}
                for offset in range(1,horizon+1):
                    if not active:break
                    when=today+timedelta(days=offset)
                    for k,v,_,_ in evaluate(scan,values[b],when)[1]:
                        if k in active and v<active[k]:
                            points=active.pop(k)
                            notify(f'exp:{b}:{k}:{when}:{points}:{v}',b,'Evidence ageing',
                                   f'{k} · {points} → {v} points on {when:%d %b} if evidence stays unchanged')
def cycle(d):
    try:sample(d)
    except Exception as err:print('Alert check failed',type(err).__name__,flush=True)

def loop(d):
    while True:
        time.sleep(60)
        cycle(d)

def action(d,f):
    init(d)
    with d.db() as c:
        if f['op']=='read':
            c.execute('UPDATE alerts82 SET seen=1 WHERE id=? AND seen=0',(int(f['id']),))
        elif f['op']=='all':
            c.execute('UPDATE alerts82 SET seen=1 WHERE seen=0 AND id<=?',(int(f['through']),))
        elif f['op']=='prefs':
            g,h=int(f['gain']),int(f['horizon'])
            if g not in (1,5,10,20,101) or h not in (0,3,7,14):raise ValueError('Invalid alert preferences')
            c.execute('UPDATE prefs82 SET gain=?,horizon=?,news=? WHERE id=1',(g,h,int(f.get('news')=='yes')))
        else:raise ValueError('Unknown alert action')
    mode=f.get('show','unread')
    return '/alerts?show='+mode+'#list82' if mode in ('today','all','news','warn','rise') else '/alerts' 

def health(c,d):
    rows=''
    def due(t):
        return ('Overdue · ' if t<time.time()-120 else '')+datetime.fromtimestamp(t,timezone.utc).strftime('%d %b %H:%M')
    for b,status,t,url in c.execute('SELECT board,status,due,url FROM feeds81'):
        rows+=d.line(e(d.brand(b)),e(d.discovery81.source_label(b,url)),e(status),due(t))
    for b,h,t in c.execute('SELECT board,hours,due FROM watch7'):
        last=c.execute('SELECT stamp,result FROM activity7 WHERE board=? ORDER BY rowid DESC LIMIT 1',(b,)).fetchone()
        rows+=d.line(e(d.brand(b)),'Hiring',e(d.fmt(last[0])+' · '+last[1]) if last else 'Waiting for first check',due(t) if h else 'Manual')
    return d.table('Company|Source|Last check|Next check (UTC)',rows) if rows else '<p>No sources connected. Add a board to the watchlist or connect a company feed.</p>'

def view(d,args):
    today=d.now()[:10]
    with d.db() as c:
        gain,horizon,news=c.execute('SELECT gain,horizon,news FROM prefs82').fetchone()
        alerts=list(c.execute('SELECT id,board,stamp,kind,body,seen FROM alerts82 WHERE seen>=0 ORDER BY id DESC'))
        history=list(c.execute('SELECT board,stamp,total FROM scores82 ORDER BY id DESC'))
        sources=health(c,d)
        refs=dict(c.execute('SELECT id,ref FROM alerts82'))
        decisions=dict(c.execute('SELECT id,state FROM inbox81'))
    pending=sum(state=='Pending' for state in decisions.values())
    recent=[r for r in alerts if r[2][:10]==today]
    unread=sum(not r[-1] for r in alerts)
    changes=sum(r[3]=='Priority increased' for r in recent)
    ageing=sum(r[3]=='Evidence ageing' for r in recent)
    out=f"""<section style="background:linear-gradient(115deg,#211f3c,#47417e);color:white">
    <div class="spread"><strong style="color:#99ebd9">DAILY BRIEF · {today} UTC</strong><a style="color:white" href="/alerts">Refresh ↻</a></div>
    <h2 style="color:white;font-size:1.6rem">{unread} unread {'alert' if unread==1 else 'alerts'}</h2>
    {brief(d,recent,pending,refs,today)}
    </section>"""
    news_count=len(recent)-changes-ageing
    cards=[(changes,'priority increase','rise','↗'),(news_count,'new announcement','news','✦'),(ageing,'expiry warning','warn','◷')]
    out+='<div class="brief82">'
    for number,label,style,symbol in cards:
        out+=f'<a class="card82" aria-current="{str(args.get("show")==style).lower()}" href="/alerts?show={style}#list82"><span class="tag82 {style}">{symbol}</span><strong>{number} {label}{"s" if number!=1 else ""}</strong><small>Today · UTC</small></a>'
    out+='</div>'
    hidden=d.hidden(token=d.TOKEN,board='alerts')
    out+=f'''<details class="settings82"><summary>⚙ &nbsp; Alert preferences</summary>
    <form class="row" method="post" action="/alerts">{hidden}
    <label>Minimum increase{d.select('gain',{str(i):'1 point' if i==1 else str(i)+' points' if i<101 else 'Off' for i in (1,5,10,20,101)},str(gain))}</label>
    <label>Expiry warning{d.select('horizon',{str(i):str(i)+' days' if i else 'Off' for i in (0,3,7,14)},str(horizon))}</label>
    <label><input type="checkbox" name="news" value="yes" {'checked' if news else ''}> New announcements</label>
    <button name="op" value="prefs">Save preferences</button></form><p>Applies to future alerts. Alerts stay local. Refresh to see updates.</p></details>'''
    mode=args.get('show','unread')
    views={'unread':'Unread','today':'Today','all':'All','rise':'Priority increases today','news':'Announcements today','warn':'Expiry warnings today'}
    if mode not in views:mode='unread'
    tabs=''.join(f'<a aria-current="{str(mode==key).lower()}" href="/alerts?show={key}#list82">{views[key]}</a>' for key in ('unread','today','all'))
    heading='Account alerts' if mode in ('unread','today','all') else views[mode]
    out+=f'<section id="list82"><div class="spread"><h2>{heading}</h2><div class="tools82"><div class="seg82">{tabs}</div>'
    if unread and mode=='unread':
        out+=f'<form action="/alerts" method="post">{hidden}{d.hidden(through=str(alerts[0][0]))}<button class="soft" name="op" value="all">Mark all as read</button></form>'
    out+='</div></div>'
    visible=alerts if mode=='all' else recent if mode=='today' else [r for r in alerts if not r[-1]] if mode=='unread' else [r for r in recent if category(r[3])==mode]

    if not visible:out+='<p>No alerts in this view.</p>'
    for i,b,stamp,k,body,seen in visible:
        isnews=k in d.discovery81.RULES
        profile=d.link('/profile',board=b)+'#priority'
        url=d.link('/inbox',company=b) if isnews else profile
        button=f'<form method="post" action="/alerts">{hidden}{d.hidden(id=str(i),show=mode)}<button class="soft" name="op" value="read">Mark read</button></form>' if not seen else '<small>Read</small>'
        action='View company'
        state=''
        if isnews:
            story=int(refs[i].split(':')[1])
            state=decisions.get(story,'Unavailable')
            action='Review signal' if state=='Pending' else 'View decision'
            url+=f'#story-{story}' if state=='Pending' else '#past'
        button=f'<div class="tools82"><a href="{url}">{action} →</a>{button}</div>'
        style=category(k)
        symbol={'rise':'↗','warn':'◷','news':'✦'}[style]
        label=k
        if style=='warn':
            due=date.fromisoformat(refs[i].split(':')[-3])
            days=(due-date.fromisoformat(today)).days
            label+=' · '+(f'{days} day{"s" if days!=1 else ""} left' if days>0 else 'Due today' if days==0 else 'Past forecast')
        out+=f'<div class="spread" style="border-top:1px solid #9898ad44;padding:14px 0"><div><a href="{profile}">{e(d.brand(b))} ↗</a> &nbsp; <span class="tag82 {style}">{symbol} {e(label)}</span><div style="margin:5px 0">{e(body)}</div><small>{d.fmt(stamp)}{" · "+e(state) if isnews else ""}</small></div>{button}</div>'
    out+='</section><section id="trends"><div class="spread"><h2>Priority history</h2><a href="/priority">Compare accounts →</a></div><p>Daily snapshots and score changes since monitoring began. Pending research is provisional.</p>'
    names={b:d.brand(b) for b,_,_ in history}
    if names:
        b=args.get('account')
        if b not in names:b=next(iter(names))
        out+='<form class="row" action="/alerts#trends"><label>Company'+d.select('account',names,b)+'</label><button>Show history</button></form>'
        points=[(stamp,total) for company,stamp,total in reversed(history) if company==b]
        out+=chart(points)
        rows='';last=None
        index=0
        for company,stamp,total in reversed(history):
            if company!=b:continue
            index+=1
            delta='—' if last is None or total is None else f'{total-last:+}'
            rows=d.line(f'#{index} · '+d.fmt(stamp),'Excluded' if total is None else str(total)+'/100',delta,d.bar(total or 0,100))+rows
            last=total
        out+=d.table('Observed|Priority|Change|Score out of 100',rows)
    else:out+='<a href="/review">Research a board →</a>'
    return out+'</section><section><div class="spread"><h2>Monitoring health</h2><div><a href="/watch">Watchlist</a> · <a href="/inbox">Signal inbox</a></div></div><p>Automatic checks require SignalDesk to stay running.</p>'+sources+'</section>'

def brief(d,recent,pending,refs,today):
    lines=[]
    rises=[r for r in recent if category(r[3])=='rise']
    if rises:
        _,b,_,_,body,_=rises[0]
        amount=body.split('+')[-1]
        if amount=='1 points':amount='1 point'
        lines.append(f'{e(d.brand(b))} gained {e(amount)} in research priority today.')
    if pending:
        lines.append(f'{pending} {"announcement awaits" if pending==1 else "announcements await"} review.')
    else:
        lines.append('No announcements are awaiting review.')
    warnings=sorted((refs[r[0]].split(':')[-3],r[1],refs[r[0]].split(':')[2]) for r in recent if category(r[3])=='warn')
    if warnings:
        due,b,kind=warnings[0]
        days=(date.fromisoformat(due)-date.fromisoformat(today)).days
        lines.append(f'Today’s forecast showed {e(d.brand(b))} could lose {e(kind.lower())} points in {days} {"day" if days==1 else "days"}.')
    return '<div class="digest82">'+' '.join(lines)+'</div><div class="links82"><a href="/alerts?show=rise#list82">View priority increases →</a><a href="/inbox?decision=Pending#queue">Review announcements →</a></div>'

def category(kind):
    return {'Priority increased':'rise','Evidence ageing':'warn'}.get(kind,'news')

STYLE="""
.count82{margin-left:auto;background:#a6efda;color:#153d36;border-radius:20px;padding:1px 8px;font-size:12px;font-weight:750}
@media(min-width:781px){
body aside{gap:1px;padding:12px 9px;scrollbar-width:thin;scrollbar-color:#4b4866 #19182c}
body aside a,body aside button{padding:clamp(4px,0.85vh,9px) 9px;gap:8px;font-size:12.5px}
body aside small{margin:7px 9px 2px}
body aside footer{padding:9px 8px 4px}
}
.brief82{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:16px 0}
.card82{display:grid;grid-template-columns:auto 1fr;align-items:center;gap:3px 12px;color:inherit;padding:16px;border-radius:14px;border:1px solid #9694ba55;background:#ffffffa8}
.dark .card82{background:#29283e;color:white}
.card82:hover{border-color:#8073dd;text-decoration:none}
.tag82{display:inline-block;border-radius:18px;padding:3px 10px;font-size:12px;font-weight:650}
.card82 .tag82{grid-row:span 2;font-size:20px;border-radius:12px}
.rise{background:#daf7ef;color:#106349}.news{background:#edeaff;color:#483aaa}.warn{background:#fff0ce;color:#804900}
.plot82{display:flex;align-items:end;gap:8px;overflow:auto;background:repeating-linear-gradient(to top,#ffffff19 0 1px,transparent 1px 36px),linear-gradient(110deg,#211e39,#443e77);border-radius:15px;padding:14px 18px 0}
.plot82 button{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:end;background:none;color:white;min-width:52px;height:212px;padding:0 0 8px;gap:3px}
.plot82 button:is(:hover,:focus-visible,[aria-pressed=true]) i{outline:2px solid #b1f4e6;outline-offset:3px}
.plot82 button:focus-visible span{text-decoration:underline}
.plot82 button{min-width:82px;gap:7px}
.plot82 button span{font-size:12px;line-height:1.2;color:#eeeefa}
.digest82{max-width:85ch;line-height:1.55;color:#f4f3ff}
.links82,.tools82,.seg82{display:flex;flex-wrap:wrap;align-items:center;gap:14px}
.links82{margin-top:14px;gap:24px}
.links82 a{color:#9ae8d8}
.tools82 form{margin:0}
.tools82 button{font-size:13px;padding:8px 12px}
.seg82{background:#9894be23;border-radius:10px;padding:4px;gap:2px}
.seg82 a{padding:6px 12px;border-radius:7px;font-weight:500}
.seg82 a[aria-current=true],.brief82 .card82[aria-current=true]{background:#5749be;color:white}
.brief82 .card82[aria-current=true] small{color:#eee}
.brief82 strong{font-weight:600}
.settings82{margin:10px 0 16px;border:0;padding:0}
.settings82 summary{display:inline-block;padding:7px 13px;border:1px solid #9996be66;border-radius:9px;font-weight:500;cursor:pointer}
.settings82[open]{padding:14px;border:1px solid #9996be55;border-radius:14px}
#list82 h2{font-weight:650}
#list82 .spread{flex-wrap:wrap;gap:10px}
#list82 a{font-weight:550}
#list82 .spread>div{overflow-wrap:anywhere;min-width:0}
@media print{.plot82 button{display:flex!important}.tools82,.settings82{display:none}}
.plot82 i{width:65%;max-width:62px;background:linear-gradient(#bbb3ff,#7461dc);border-radius:6px 6px 0 0}
.plot82 button[aria-pressed=true] i{background:linear-gradient(#a0f4db,#57b8ac)}
"""
def chart(points):
    badge='First observation'
    tone='news'
    if len(points)>1:
        before,after=points[-2][1],points[-1][1]
        badge='No comparison available'
        if None not in (before,after):
            delta=after-before
            tone='rise' if delta>0 else 'warn' if delta<0 else 'news'
            badge=f'{delta:+} {"point" if abs(delta)==1 else "points"} since previous observation' if delta else 'No change'
    out=f'<div class="spread"><p>Latest observations · Select a bar for details.</p><span class="tag82 {tone}">{badge}</span></div><div class="plot82">'
    for index,(stamp,total) in list(enumerate(points,1))[-12:]:
        value='Excluded' if total is None else f'{total}/100'
        detail=f'#{index} · {datetime.fromisoformat(stamp):%d %b %Y · %H:%M:%S} UTC · {value}'
        out+=f"""<button type="button" aria-label="{detail}" aria-pressed="{'true' if index==len(points) else 'false'}"
        onclick="for(const b of this.parentNode.children)b.setAttribute('aria-pressed','false');this.setAttribute('aria-pressed','true');document.getElementById('point82').textContent=this.getAttribute('aria-label')">
        {total if total is not None else '—'}<i style="height:{(total or 0)*1.44}px"></i><span>{datetime.fromisoformat(stamp):%d %b}<br>#{index}</span></button>"""
    return out+f'</div><p id="point82" aria-live="polite">{detail}</p>'
