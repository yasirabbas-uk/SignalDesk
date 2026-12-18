import unittest
from unittest.mock import patch
import alerts82 as a, signaldesk_v7 as d, preview82, test_signaldesk, discovery81 as n

class Alerts(unittest.TestCase):
    def setUp(self):
        test_signaldesk.Workflow.setUp(self)
        clock=patch.object(d,'now',return_value='2026-12-18T09:00:00+00:00')
        clock.start()
        self.addCleanup(clock.stop)
        preview82.seed()
    def page(self,**args):return d.page('/alerts',args)
    def test_samples(self):
        for _ in range(2):
            page=self.page()
            self.assertIn('5 unread alerts',page)
            self.assertIn('28 → 33/100',page)
            self.assertIn('10 → 0 points on 21 Dec',page)
    def test_read(self):
        a.action(d,dict(op='read',id='1'))
        self.assertIn('4 unread alerts',self.page())
        with d.db() as c:self.assertEqual(c.execute("SELECT count(*) FROM inbox81 WHERE state='Pending'").fetchone()[0],3)
    def test_gain(self):
        n.action(d,'sd_demo_pinewave',dict(id='1',op='Approved',checked='yes',day='2026-12-18',summary='Series A funding'))
        self.assertIn('52 → 62/100',self.page(account='sd_demo_pinewave'))
    def test_preferences(self):
        a.action(d,dict(op='prefs',gain='20',horizon='0'))
        n.action(d,'sd_demo_pinewave',dict(id='1',op='Approved',checked='yes',day='2026-12-18',summary='Series A funding'))
        self.assertNotIn('52 → 62/100',self.page())
        with self.assertRaises(ValueError):a.action(d,dict(op='prefs',gain='-1',horizon='500'))
    def test_day(self):
        with patch.object(d,'now',return_value='2026-12-19T10:00:00+00:00'):
            self.assertIn('No alerts in this view',self.page(show='today'))
            self.assertIn('5 unread alerts',self.page())
    def test_health(self):
        d.watch.configure('cloudflare',6)
        self.assertIn('Waiting for first check',self.page())
    def test_scheduled_feed(self):
        d.save('SCAN',d.report('sampleco','2026-12-18',[]))
        with d.db() as c:c.execute("INSERT INTO feeds81 VALUES('sampleco','https://sample.example/rss',0,'Checking feed')")
        raw=b'<rss><channel><item><title>SampleCo raises $10m &lt;script&gt;</title><pubDate>2026-12-17</pubDate><link>https://sample.example/a</link></item></channel></rss>'
        with patch.object(n,'download',return_value=raw) as download,patch.object(n.time,'sleep',side_effect=StopIteration):
            for _ in range(2):
                with self.assertRaises(StopIteration):n.loop(d)
            self.assertEqual(download.call_count,1)
        self.assertIn('SampleCo raises $10m &lt;script&gt;',self.page())
        self.assertFalse(d.events5('sampleco'))
    def test_bulk(self):
        with d.db() as c:limit=c.execute('SELECT max(id) FROM alerts82').fetchone()[0]
        n.action(d,'sd_demo_pinewave',dict(id='1',op='Approved',checked='yes',day='2026-12-18',summary='Series A funding'))
        self.page()
        a.action(d,dict(op='all',through=limit))
        self.assertIn('1 unread alert',self.page())
        with d.db() as c:self.assertEqual(c.execute("SELECT count(*) FROM inbox81 WHERE state='Pending'").fetchone()[0],2)
    def test_chart(self):
        html=self.page(account='sd_demo_northbay')
        self.assertIn('1 priority increase</strong>',html)
        self.assertIn('1 expiry warning</strong>',html)
        self.assertIn('3 days left',html)
        self.assertIn('#2 · 18 Dec 2026 · 09:00:00 UTC · 33/100',html)
        self.assertIn('1 point</option>',html)
    def test_categories(self):
        self.assertEqual(self.page(show='news').count('>Mark read</button>'),3)
        for mode in ('warn','rise'):
            self.assertEqual(self.page(show=mode).count('>Mark read</button>'),1)
    def test_brief_and_unread(self):
        a.action(d,dict(op='all',through='5'))
        page=self.page()
        self.assertIn('0 unread alerts',page)
        self.assertIn('3 announcements await review',page)
        self.assertIn('gained 5 points',page)
    def test_decision_link(self):
        self.assertIn('#story-1">Review signal',self.page())
        self.assertIn('id="story-1"',d.page('/inbox',dict(company='sd_demo_pinewave')))
        n.action(d,'sd_demo_pinewave',dict(id='1',op='Approved',checked='yes',day='2026-12-18',summary='Series A funding'))
        page=self.page()
        self.assertIn('2 announcements await review',page)
        self.assertIn('#past">View decision',page)
        self.assertIn('gained 10 points',page)
    def test_trend(self):
        self.assertIn('+5 points since previous observation',self.page(account='sd_demo_northbay'))
        self.assertIn('18 Dec<br>#2',self.page(account='sd_demo_northbay'))
        self.assertIn('No comparison available',a.chart([(d.now(),None),(d.now(),5)]))
    def test_preserve_filter(self):
        self.assertEqual(a.action(d,dict(op='read',id=1,show='news')),'/alerts?show=news#list82')
        self.assertEqual(a.action(d,dict(op='read',id=1,show='//external')),'/alerts')
