import unittest
import demo
import signaldesk_v7 as d
import test_signaldesk as base

class Preview(unittest.TestCase):

    def setUp(self):
        base.Workflow.setUp(self)
        self.b='fablepeak'
        demo.seed()
        d.save('APPROVED',demo.sample())
        d.submit5('/stage',self.b,dict(checked='yes',digest=d.key(d.preview5(self.b))))
        self.r=d.state()[2][self.b]
        d.notes()
        version=d.report_version(self.r)
        with d.db() as c:
            for note in ('First research brief','Second research brief'):
                c.execute('INSERT INTO intelligence_v4 VALUES(?,?,?,?)',(d.now(),self.b,version,note))
        self.a,self.bref=map(d.key,d.notes())
        d.send6(self.b,self.form(self.a))

    def form(self,ref):
        domain='fablepeak.example'
        plan=d.plan6(self.b,domain,ref)
        return dict(domain=domain,ref=ref,digest=d.key(plan),ai='yes',checked='yes')

    def test_removal(self):
        f=self.form('')
        html=d.panel6(self.b,self.r,dict(compare='1'))
        self.assertIn('1 of 3 fields would change',html)
        self.assertIn('remove the existing AI report',html)
        with self.assertRaises(ValueError):d.send6(self.b,f)
        d.send6(self.b,dict(f,replace_ai='yes'))
        self.assertNotIn(d.AI_MARK,d.local6()[0][-1])

    def test_replacement(self):
        f=self.form(self.bref)
        with self.assertRaises(ValueError):d.send6(self.b,f)
        with self.assertRaises(ValueError):d.send6(self.b,dict(f,replace_ai='yes',ai=''))
        d.send6(self.b,dict(f,replace_ai='yes'))
        self.assertEqual(len(d.local6()),2)

    def test_same_report(self):
        html=d.panel6(self.b,self.r,dict(compare='1',ref=self.a))
        self.assertIn('Already up to date',html)
        self.assertNotIn('Simulate update locally',html)

    def test_citations(self):
        url='https://stripe.com/jobs/search?gh_jid=8398395'
        html=d.cited('[LATAM & <test>]('+url+')',{url})
        self.assertIn('href="'+url+'"',html)
        self.assertIn('LATAM &amp; &lt;test&gt;',html)
        self.assertNotIn('href=',d.cited('[test](javascript:alert)',set()))
