import unittest
from datetime import date
from unittest.mock import patch
import test_signaldesk as base
import signaldesk_v7 as d
import discovery81 as news
import demo, preview82

class Quality(unittest.TestCase):
    setUp=base.Workflow.setUp
    b='fablepeak'
    def approve(self):
        demo.seed()
        r=d.state()[2][self.b]
        d.save('APPROVED',r)
        return r

    def event(self):
        d.submit5('/signal',self.b,dict(kind='Funding',day=d.now()[:10],summary='Funding round',url='https://fablepeak.example/fund'))

    def test_repeat_and_archive(self):
        self.approve()
        self.event()
        self.event()
        self.assertEqual(len(d.events5(self.b)),1)
        d.submit5('/archive',self.b,dict(id=d.events5(self.b)[0][0]))
        self.event()
        self.assertEqual(len(d.events5(self.b)),1)

    def test_report_archive(self):
        r=self.approve()
        self.event()
        d.notes()
        v=d.report_version(r)
        with d.db() as c:
            for ver in [v,d.key(r)]:
                c.execute('INSERT INTO intelligence_v4 VALUES(?,?,?,?)',(d.now(),self.b,ver,'Reviewed funding report'))
        for archived in [False,True]:
            if archived:d.submit5('/archive',self.b,dict(id=d.events5(self.b)[0][0]))
            d.submit5('/stage',self.b,dict(checked='yes',digest=d.key(d.preview5(self.b))))
            page=d.page('/crm',dict(board=self.b))
            for row in d.notes():
                ref=d.key(row)
                args=(self.b,'fablepeak.example',ref)
                if archived or row[2]!=v:
                    self.assertNotIn(ref,page)
                    with self.assertRaisesRegex(ValueError,'Choose a report'):d.plan6(*args)
                else:
                    self.assertIn(ref,page)
                    self.assertIn('Reviewed funding report',str(d.plan6(*args)))

    def test_rollover(self):
        with patch.object(d,'now',return_value='2027-01-01T12:00:00+00:00'):
            r=self.approve()
            self.event()
            v=d.report_version(r)
        with patch.object(d,'now',return_value='2027-01-02T12:00:00+00:00'):
            self.assertEqual(v,d.report_version(r))
        with patch.object(d,'now',return_value='2027-04-02T12:00:00+00:00'):
            self.assertNotEqual(v,d.report_version(r))

    def test_equal_timestamp(self):
        with patch.object(d,'now',return_value='2027-01-01T12:00:00+00:00'):
            r=self.approve()
            form=dict(checked='yes',action='Review changed action',digest=d.key([r,r]))
            d.correct_action(self.b,form)
            self.assertEqual(d.preview5(self.b)['Approved next action'],form['action'])
            with self.assertRaises(ValueError):d.correct_action(self.b,form)

    def test_upgrade(self):
        with d.db() as c:
            c.execute("CREATE TABLE inbox81(id INTEGER PRIMARY KEY, board TEXT,kind TEXT,day TEXT,title TEXT,url TEXT,feed TEXT,identity TEXT,headline TEXT,state TEXT DEFAULT 'Pending',stamp TEXT, UNIQUE(board,kind,identity),UNIQUE(board,kind,headline))")
            c.execute("INSERT INTO inbox81(id,state,stamp) VALUES(77,'Approved','original')")
        news.init(d)
        news.init(d)
        with d.db() as c:
            self.assertEqual(c.execute('SELECT id,state,stamp FROM inbox81').fetchone(),(77,'Approved','original'))
            for link,day,count in [('a',15,1),('b',16,1),('b?utm_source=test',17,0)]:
                raw=f'<rss><item><title>Company raises funding</title><pubDate>2026-12-{day}</pubDate><link>https://news.example/{link}</link></item></rss>'
                self.assertEqual(news.ingest(c,'sample','https://news.example/',raw.encode(),date(2026,12,18)),count)

    def test_updated_only(self):
        news.init(d)
        with d.db() as c:c.execute("INSERT INTO feeds81(board,url) VALUES('sample','https://news.example/')")
        with patch.object(news,'download',return_value=b'<feed><entry><title>Company raises funding</title><updated>2026-12-17</updated><link href="/a"/></entry></feed>'):
            news.scan(d,'sample')
        with d.db() as c:
            self.assertIn('update date only',c.execute('SELECT status FROM feeds81').fetchone()[0])
            self.assertEqual(c.execute('SELECT count(*) FROM inbox81').fetchone()[0],0)

    def test_batch(self):
        preview82.seed()
        latest=d.state()[2]
        with patch.object(d,'db',wraps=d.db) as calls:
            values=d.batch84(latest)
            self.assertEqual(calls.call_count,1)
        self.assertEqual(values,{b:d.events5(b) for b in latest})
