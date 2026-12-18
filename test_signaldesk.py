import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import demo
import signaldesk_v7 as d

class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        (folder/'companies.json').write_bytes((d.DATA/'companies.json').read_bytes())
        env = patch.multiple(d, DATA=folder, DB=folder/'test.sqlite3', ACCESS='', WRITE=False)
        env.start()
        self.addCleanup(env.stop)

    def test_thresholds(self):
        r = demo.sample()
        self.assertEqual((r['n'],r['points']), (3,35))
        self.assertEqual(d.report('x',r['day'],r['rows'][1:])['points'],0)
        r['rows'][0]['date']=str(d.date.fromisoformat(r['day'])-demo.timedelta(days=31))
        self.assertEqual(d.report('x',r['day'],r['rows'])['points'],20)

    def test_repeat_seed(self):
        demo.seed()
        demo.seed()
        self.assertEqual(len(d.state()[0]),1)
        self.assertIn('Fablepeak',d.page('/',{}))

    def test_approval_and_duplicate(self):
        demo.seed()
        b='fablepeak'
        self.assertIsNone(d.preview5(b))
        d.save('APPROVED',demo.sample())
        d.submit5('/stage',b,dict(checked='yes',digest=d.key(d.preview5(b))))
        domain='fablepeak.example'
        p=d.plan6(b,domain,'')
        form=dict(domain=domain,checked='yes',digest=d.key(p))
        d.send6(b,form)
        with self.assertRaises(ValueError):
            d.send6(b,form)
        self.assertEqual(len(d.local6()),1)

    def test_demo_cannot_sync(self):
        with patch.object(d,'ACCESS','dummy'), patch.object(d,'api6') as api:
            with self.assertRaises(ValueError):
                d.plan6('fablepeak','example.com','')
            api.assert_not_called()
