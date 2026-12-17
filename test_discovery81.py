import unittest
from unittest.mock import patch
from datetime import date
import discovery81 as n, preview81, signaldesk_v7 as d, test_signaldesk as base
TODAY=date(2026,12,17)
URL='https://news.example/feed'
ATOM=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Company opens a London office</title><published>2026-12-15T11:00:00Z</published><link href="/office"/></entry></feed>'
class Inbox(unittest.TestCase):
    def setUp(self):
        base.Workflow.setUp(self)
        clock=patch.object(d,'now',return_value='2026-12-17T15:00:00+00:00')
        clock.start()
        self.addCleanup(clock.stop)
        preview81.seed()
        self.b='sd_demo_pinewave'
    def decide(self,i,op='Approved',checked='yes'):
        n.action(d,self.b,dict(op=op,id=str(i),checked=checked,summary='Confirmed fictional announcement',day=str(TODAY)))
    def total(self):
        return d.evaluate(d.state()[2][self.b],d.events5(self.b),TODAY)[0]
    def test_approval(self):
        self.assertEqual(self.total(),52)
        self.decide(1)
        self.assertEqual(self.total(),62)
        self.decide(2)
        self.assertEqual(self.total(),70)
        self.assertIn('Approved',d.page('/inbox',{}))
    def test_reject(self):
        self.decide(1,'Rejected')
        self.assertEqual(self.total(),52)
        with self.assertRaises(ValueError):self.decide(1)
    def test_confirm(self):
        with self.assertRaises(ValueError):self.decide(1,checked='no')
        with self.assertRaises(ValueError):self.decide(3)
        self.assertEqual(self.total(),52)
    def test_double(self):
        self.decide(1)
        with self.assertRaises(ValueError):self.decide(1)
        self.assertEqual(len(d.events5(self.b)),3)
    def test_repeat(self):
        with d.db() as c:
            for data,count in [(ATOM,1),(ATOM,0),(ATOM.replace(b'/office',b'/other'),0),(ATOM.replace(b'London',b'Paris'),0)]:
                self.assertEqual(n.ingest(c,self.b,URL,data,TODAY),count)
    def test_atom(self):
        self.assertEqual(list(n.parse(ATOM,URL,TODAY))[0][3],'https://news.example/office')
        for stamp in (b'2025-12-15',b'2027-12-15'):
            self.assertFalse(list(n.parse(ATOM.replace(b'2026-12-15',stamp),URL,TODAY)))
    def test_block(self):
        with self.assertRaises(ValueError):n.download('https://127.0.0.1/feed')
        with self.assertRaises(ValueError):list(n.parse(b'<!DOCTYPE feed>'+ATOM,URL,TODAY))
        with self.assertRaises(ValueError):n.action(d,self.b,dict(op='save',url=URL))
    def test_feed(self):
        d.save('SCAN',d.report('testboard',str(TODAY),[]))
        with patch.object(n,'download',return_value=ATOM):
            n.action(d,'testboard',dict(op='save',url=URL))
            n.scan(d,'testboard')
        html=d.page('/inbox',{})
        self.assertEqual(html.count('Company opens a London office</h2>'),1)
        self.assertIn('0 new',html)
        self.assertEqual(d.events5('testboard'),[])
        n.action(d,'testboard',dict(op='remove'))
        self.assertNotIn('Stop monitoring',d.page('/inbox',{}))

class PreviewChecks(unittest.TestCase):
    setUp=Inbox.setUp
    decide=Inbox.decide
    def test_impacts(self):
        page=d.page('/inbox',{})
        self.assertIn('52 → 62/100 · +10',page)
        self.assertIn('50 → 50/100 · No change',page)
        self.decide(1)
        self.assertIn('62 → 70/100 · +8',d.page('/inbox',{}))
    def test_filter(self):
        self.decide(1,'Rejected')
        page=d.page('/inbox',dict(company=self.b,signal='Funding',decision='Rejected'))
        self.assertIn('Series A funding',page)
        self.assertNotIn('Chief Revenue Officer',page)
        self.assertNotIn('office in Bristol',page)
        self.assertNotIn('Series A funding',d.page('/inbox',dict(decision='Pending')))
