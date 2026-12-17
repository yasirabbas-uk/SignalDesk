import unittest
from datetime import date,timedelta
from unittest.mock import patch
from scoring8 import evaluate,WEIGHTS
import signaldesk_v7 as d
import test_signaldesk as base
from preview8 import seed

today=date(2026,12,17)
def day(age):return (today-timedelta(days=age)).isoformat()
def event(age,k='Funding'):return (1,k,day(age),'text','https://example.org')
def calc(ages=(),events=()):
    return evaluate(dict(day=day(0),rows=[dict(date=day(a)) for a in ages]),events,today)[0]

class Scores(unittest.TestCase):
    def test_ceiling(self):
        self.assertEqual(set(WEIGHTS),set(d.KINDS))
        self.assertEqual(calc([1,2,3],[event(0,k) for k in WEIGHTS]),100)
    def test_boundaries(self):
        self.assertEqual(calc([30,60,90]),35)
        self.assertEqual(calc([31,60,90]),20)
        self.assertEqual(calc([1,2,91]),0)
    def test_duplicates(self):
        self.assertEqual(calc([], [event(90),event(0),event(1)]),10)
    def test_expiry(self):
        self.assertEqual(calc([], [event(-1),event(91)]),0)
        self.assertEqual(calc([], [event(90)]),10)
    def test_ageing(self):
        scan=dict(day=day(0),rows=[dict(date=day(a)) for a in (1,2,3)])
        self.assertEqual(evaluate(scan,[],today+timedelta(days=91))[0],0)

class Views(unittest.TestCase):
    def setUp(self):
        base.Workflow.setUp(self)
        clock=patch.object(d,'now',return_value='2026-12-17T15:00:00+00:00')
        clock.start()
        self.addCleanup(clock.stop)
        seed()
    def test_ranking(self):
        html=d.page('/priority',{})
        self.assertIn('52/100',html)
        self.assertLess(html.index('Pinewave'),html.index('Orbitvale'))
    def test_archive(self):
        b='sd_demo_pinewave'
        d.submit5('/archive',b,dict(id=d.events5(b)[0][0]))
        self.assertIn('40/100',d.page('/profile',dict(board=b)))
    def test_preview(self):
        b='sd_demo_pinewave'
        d.save('APPROVED',d.state()[2][b])
        obj=d.preview5(b)
        self.assertEqual(obj['Hiring score (out of 35)'],20)
        self.assertFalse(any('priority' in k.lower() for k in obj))
    def test_rejected(self):
        b='sd_demo_pinewave'
        d.save('REJECTED',d.state()[2][b])
        self.assertNotIn('Pinewave',d.page('/priority',{}))
    def test_bands(self):
        self.assertEqual([d.band8(n)[0] for n in (0,1,39,40,69,70,100)],
            ['Insufficient evidence','Low','Low','Medium','Medium','High','High'])
    def test_freshness(self):
        for age,label in [(0,'Recent'),(30,'Recent'),(31,'Ageing'),(90,'Ageing'),(91,'Expired')]:
            self.assertIn(label,d.freshness8(day(age),today))
    def test_distribution(self):
        self.assertIn('Research priority distribution',d.page('/',{}))
        html=d.page('/priority',{'band':'Medium'})
        self.assertIn('Pinewave',html)
        self.assertNotIn('Northbay',html)
        self.assertIn('No accounts in this band',d.page('/priority',{'band':'High'}))
    def test_fablepeak(self):
        html=d.page('/profile',{'board':'fablepeak'})
        for phrase in ['Only 2 of the original 3','35/35','Expired','0/100','Insufficient evidence']:
            self.assertIn(phrase,html)
    def test_action(self):
        html=d.page('/profile',{'board':'sd_demo_pinewave'})
        self.assertIn('who owns the CRM evaluation',html)
    def test_filter_after_archive(self):
        b='sd_demo_pinewave'
        d.submit5('/archive',b,dict(id=d.events5(b)[0][0]))
        html=d.page('/priority',{'band':'Medium'})
        self.assertIn('40/100',html)
        self.assertLess(html.index('Orbitvale'),html.index('Pinewave'))
    def test_pinewave_high_threshold(self):
        b='sd_demo_pinewave'
        for kind,expected in [('Funding',62),('Sales leadership change',70)]:
            d.submit5('/signal',b,dict(kind=kind,day=day(0),summary='Fictional event',url='https://pinewave.example/'+str(expected)))
            scan=d.state()[2][b]
            total,parts=evaluate(scan,d.events5(b),today)
            self.assertEqual((total,parts[0][1],scan['points']),(expected,20,20))
        html=d.page('/priority',{'band':'High'})
        self.assertIn('Pinewave',html)
        self.assertIn('70/100',html)
        self.assertNotIn('Lumora',html)
