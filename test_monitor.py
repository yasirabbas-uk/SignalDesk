import unittest
from unittest.mock import patch
import demo
import signaldesk_v7 as d
import test_signaldesk

class Monitoring(unittest.TestCase):
    setUp=test_signaldesk.Workflow.setUp

    def test_batch(self):
        w=d.watch
        names=w.configure('alpha, beta ALPHA',0)
        self.assertEqual(names,['alpha','beta'])
        def fetch(b):
            if b=='beta': raise OSError('private')
            return dict(demo.sample(),board=b)
        with patch.object(d,'fetch',fetch):
            w.run(names)
        self.assertIn('alpha',d.state()[4])
        with patch.object(d,'fetch',side_effect=OSError('private')):
            w.run(names)
        self.assertEqual(len(d.state()[0]),1)
        self.assertIn('Failed · OSError',d.page('/watch',{}))
        self.assertNotIn('private',d.page('/watch',{}))
        self.assertIn('Hiring trends',d.page('/analytics',{}))
        w.action(dict(op='remove',board='alpha'))
        self.assertIn('alpha',d.state()[2])

    def test_due(self):
        w=d.watch
        w.configure('manual',0)
        w.configure('auto',6)
        with patch('monitor.time.time',return_value=3000000000), patch.object(d,'fetch',return_value=dict(demo.sample(),board='auto')) as fetch:
            w.run()
            w.run()
            fetch.assert_called_once_with('auto')
        self.assertFalse(d.state()[1])

    def test_validation(self):
        for slug in ('','stripe, https://test.com','fablepeak','a/b'):
            with self.assertRaises(ValueError):
                d.watch.configure(slug,0)

    def test_event(self):
        demo.seed()
        d.submit5('/signal','fablepeak',dict(kind='Technology adoption',day='2026-01-01',summary='Fictional <signal>',url='https://fablepeak.example/news'))
        self.assertIn('Fictional &lt;signal&gt;',d.page('/analytics',{}))
        self.assertEqual(d.state()[2]['fablepeak']['points'],35)

    def test_change_requires_review(self):
        old=dict(demo.sample(),board='alpha')
        d.save('SCAN',old)
        d.save('APPROVED',old)
        self.assertTrue(d.preview5('alpha'))
        names=d.watch.configure('alpha',0)
        changed=d.report('alpha',old['day'],old['rows'][1:])
        with patch.object(d,'fetch',return_value=changed):
            d.watch.run(names)
        self.assertIsNone(d.preview5('alpha'))
        self.assertIn('-1',d.page('/analytics',{}))

    def test_http(self):
        import threading
        from urllib.request import urlopen, Request
        from urllib.parse import urlencode
        with d.ThreadingHTTPServer(('127.0.0.1',0),d.Dashboard) as srv:
            with patch.object(d,'HOST','127.0.0.1:'+str(srv.server_port),create=True):
                threading.Thread(target=srv.serve_forever,daemon=True).start()
                try:
                    root='http://'+d.HOST
                    data=urlencode(dict(token=d.TOKEN,op='save',board='watch',names='stripe, launchdarkly',hours='0')).encode()
                    with urlopen(Request(root+'/watch',data,{'Origin':root}),timeout=3) as response:
                        html=response.read()
                        self.assertIn(b'Stripe',html)
                        self.assertIn(b'LaunchDarkly',html)
                    demo.seed()
                    for route in ('/','/profile','/reports','/review','/history','/crm','/analytics','/ai'):
                        with urlopen(root+route,timeout=3) as page:
                            self.assertIn(b'Watchlist',page.read())
                finally:
                    srv.shutdown()
