import unittest
from unittest.mock import patch
import discovery81 as n, signaldesk_v7 as d, test_signaldesk, history86
from datetime import date
from html import escape
DAY=date(2026,12,18)
TITLE='Cloudflare Appoints Christian Smith as President of Revenue'
def rss(title=TITLE):
    return f'<rss><item><title>{escape(title)}</title><link>/release</link><pubDate>2026-11-05</pubDate></item></rss>'.encode()
PAGE=f'<li data-kind="press-release"><time datetime="2026-11-05"></time><h3>{TITLE}</h3><a href="/release2"></a></li>'.encode()
class Multi(unittest.TestCase):
    def setUp(self):
        test_signaldesk.Workflow.setUp(self)
        clock=patch.object(d,'now',return_value='2026-12-18T12:00:00+00:00')
        clock.start()
        self.addCleanup(clock.stop)
        d.save('SCAN',d.report('cloudflare',str(DAY),[]))
    def test_migration(self):
        with d.db() as c:
            c.execute('CREATE TABLE IF NOT EXISTS feeds81(board TEXT PRIMARY KEY,url TEXT,due REAL,status TEXT)')
            c.execute("INSERT INTO feeds81 VALUES('cloudflare',?,45,'ok')",(n.IR,))
        n.init(d)
        with d.db() as c:
            c.execute("INSERT INTO feeds81 VALUES('cloudflare',?,50,'test')",(n.CLOUD,))
            c.execute("INSERT INTO inbox81(board,state) VALUES('cloudflare','Approved')")
        n.init(d)
        with d.db() as c:
            self.assertEqual(c.execute('SELECT status FROM feeds81 ORDER BY due').fetchall(),[('ok',),('test',)])
            self.assertEqual(c.execute('SELECT state FROM inbox81').fetchone(),('Approved',))
    def test_sources(self):
        with patch.object(n,'download',side_effect=[PAGE,rss()]):
            for url in [n.CLOUD,n.IR]:n.action(d,'cloudflare',dict(op='save',url=url))
        html=d.page('/inbox',{})
        self.assertIn('Duplicates 1',html)
        self.assertIn('Official · Cloudflare investor RSS',html)
        self.assertEqual(html.count(TITLE+'</h2>'),1)
        self.assertFalse(d.events5('cloudflare'))
        n.action(d,'cloudflare',dict(op='remove',url=n.IR))
        with d.db() as c:
            self.assertEqual(c.execute('SELECT url FROM feeds81').fetchall(),[(n.CLOUD,)])
            self.assertEqual(c.execute('SELECT kind,state FROM inbox81').fetchall(),[('Sales leadership change','Pending')])
    def test_contract(self):
        self.assertFalse(list(n.parse(rss('Cloudflare Announces $8.6+ Billion Agreement with Leading AI Company'),n.IR,DAY)))
        self.assertEqual(next(n.parse(rss('Company raises $20m in funding'),n.IR,DAY))[0],'Funding')
    def test_replay(self):
        for b,title in history86.EXAMPLES:
            self.assertTrue(n.expansion_match(title,b))
            self.assertFalse(list(n.parse(rss(title).replace(b'2026',b'2024'),n.IR,DAY)))
    def test_newsroom(self):
        raw=b'<article><h1><a href="/gb/newsroom/news/example">Stripe expands in Toronto</a></h1><time datetime="2026-12-03"></time></article>'
        self.assertEqual(next(n.parse(n.newsroom(raw,n.STRIPE),n.STRIPE,DAY))[0],'Expansion')
        with self.assertRaises(ValueError):n.newsroom(b'<html>blocked</html>',n.CLOUD)
        with self.assertRaises(ValueError):n.action(d,'cloudflare',dict(op='save',url=n.STRIPE))
