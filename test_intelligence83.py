import unittest
from datetime import date,timedelta
from intelligence83 import build,render,link,create
import signaldesk_v7 as d
import test_signaldesk as base
import preview82

class Brief(unittest.TestCase):
    def setUp(self):
        self.day=date(2026,12,18)
        self.r=dict(day=str(self.day),rows=[])
        self.events=[(1,'Funding',str(self.day),'Round <script>','https://test.example')]
    def get(self,status='Pending',history=()):
        return build(self.r,self.events,self.day,status,'Demo', '', history)
    def test_duplicate(self):
        self.events*=2
        self.assertEqual(self.get()['score'],'10/100')
    def test_rejected(self):
        i=self.get('REJECTED')
        self.assertEqual((i['score'],i['draft']),('Excluded',''))
    def test_expired(self):
        self.day+=timedelta(days=91)
        self.assertFalse(self.get()['draft'])
    def test_empty(self):
        self.events=[]
        self.assertEqual(self.get()['confidence'],'Insufficient')
    def test_provisional(self):
        self.assertIn('pending',self.get()['action'])
    def test_review(self):
        self.events.append((2,'Expansion',str(self.day),'Office',''))
        self.assertEqual(self.get('APPROVED')['confidence'],'Moderate')
    def test_untrusted(self):
        self.assertNotIn('<script>',render(self.get(),'Demo',False))
        self.assertFalse(link('javascript:alert(1)',False))
    def test_history(self):
        self.assertIn('+5',self.get(history=[('2026-12-17',5)])['movement'])
    def test_demo(self):
        base.Workflow.setUp(self)
        preview82.seed()
        b='sd_demo_pinewave'
        scans,_,latest,*_=d.state()
        def read():return create(d,latest[b],'Pending',scans)
        i,p,k=read()
        self.assertNotIn('£12m',p)
        self.assertIn('CRM evaluation',p)
        self.assertIn('Account timeline',d.page('/ai',dict(board=b)))
        d.submit5('/signal',b,dict(kind='Funding',day=d.now()[:10],summary='Test announcement',url='https://pinewave.example/test'))
        self.assertNotEqual(read()[2],k)
    def test_tied_signals(self):
        self.r['rows']=[{'date':'2026-11-12'}]*3
        self.events.append((2,'CRM evaluation','2026-12-09','Test',''))
        self.assertIn('share the top',render(self.get(),'Demo',True))
        self.assertEqual(self.get()['sources'][0][1],'CRM evaluation')
    def test_pinewave(self):
        self.r['rows']=[{'date':'2026-11-12'}]*9
        self.events=[(2,'CRM evaluation','2026-12-09','Test',''),(3,'Revenue operations','2026-12-10','Test','')]
        self.assertEqual(self.get()['score'],'52/100')
        self.assertIn('pipeline reports',self.get()['draft'])
    def test_northbay(self):
        self.r['rows']=[{'date':'2026-11-08'}]*5
        self.events=[(2,'Expansion','2026-12-18','Test',''),(3,'Sales leadership change','2026-12-08','Test','')]
        self.assertEqual(self.get()['score'],'33/100')
        self.assertIn('hand over',self.get()['draft'])
