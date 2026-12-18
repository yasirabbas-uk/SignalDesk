import unittest
import demo
import signaldesk_v7 as d
import test_preview7 as pilot
import test_signaldesk as base

class ProductViews(unittest.TestCase):
    def setUp(self):
        base.Workflow.setUp(self)

    def test_empty_and_populated(self):
        self.assertIn("Research a board",d.page('/',{}))
        demo.seed()
        for path in ('/','/watch','/analytics','/crm','/review','/profile','/ai','/history','/reports'):
            html=d.page(path,{})
            self.assertIn("8.6.0",html)
            self.assertIn("Switch theme",html)
        self.assertIn('Hiring / 35',d.page('/',{}))
        self.assertIn('Select all to replace',d.page('/review',{}))

    def test_escaped_display(self):
        text='{"Company":"<img>"}\n1. <script>alert(1)</script>'
        html=d.readable(text)
        self.assertNotIn('<script>',html)
        self.assertNotIn('<img>',html)
        self.assertIn('Exact field text',html)
        self.assertIn('&lt;img&gt;',html)

class History(unittest.TestCase):
    setUp=pilot.Preview.setUp
    form=pilot.Preview.form

    def test_reviewed_report_repeat(self):
        page=d.page('/crm',dict(board=self.b,domain='fablepeak.example',ref=self.a,compare='1'))
        for value in ('Already up to date','Original JSON','0 of 3','Hiring score','Exact field text'):
            self.assertIn(value,page)
        self.assertEqual(len(d.local6()),1)

class Overview(unittest.TestCase):
    setUp=base.Workflow.setUp

    def test_showcase(self):
        import preview72
        preview72.seed()
        preview72.seed()
        self.assertEqual(len(d.state()[0]),13)
        self.assertEqual(len(d.state()[2]),7)
        page=d.page('/',{})
        self.assertIn('Recent research',page)
        self.assertIn('Orbitvale',page)
        self.assertIn('+2',page)
        self.assertIn('-2',page)
        self.assertIn('First scan',page)
        self.assertIn('7 results',d.page('/directory',{'source':'demo'}))
        self.assertIn('0 results',d.page('/directory',{'source':'public'}))
        self.assertIn('10 results',d.page('/',{'source':'mock'}))
        self.assertIn('Orbitvale',d.page('/profile',{'board':'sd_demo_orbitvale'}))
    def test_demo_guard(self):
        from unittest.mock import patch
        with patch.object(d,'ACCESS','mock'),patch.object(d,'api6') as api:
            with self.assertRaises(ValueError):d.plan6('sd_demo_orbitvale','stripe.com','')
            with self.assertRaises(ValueError):d.watch.configure('sd_demo_orbitvale',0)
            api.assert_not_called()

    def test_focused_pages(self):
        import preview72
        preview72.seed()
        args={'board':'sd_demo_orbitvale'}
        for path,expected in [('/profile','Since last scan<b>+2'),('/analytics','Changes in eligible'),('/crm','Open hiring review'),('/ai','Reviewed report')]:
            page=d.page(path,args)
            self.assertIn(expected,page)
            self.assertNotIn('class="tiles"',page)
            self.assertNotIn('class="queue"',page)
            self.assertIn('aria-label="Toggle navigation"',page)
