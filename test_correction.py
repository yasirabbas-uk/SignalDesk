import unittest
import test_signaldesk as base
import signaldesk_v7 as d
import demo

class Correction(unittest.TestCase):
    setUp=base.Workflow.setUp

    def test_correct_and_restore(self):
        demo.seed()
        b='fablepeak'
        old=demo.sample()
        d.save('APPROVED',old)
        preview=d.preview5(b)
        d.submit5('/stage',b,dict(digest=d.key(preview),checked='yes'))
        self.assertIn('Correct approved action',d.page('/review',{}))
        def edit(action):
            _,_,latest,prior,*_=d.state()
            return dict(digest=d.key([latest[b],prior[b][1]]),action=action,checked='yes')
        f=edit('Check the account history before outreach.')
        for bad in [dict(f,checked=''),edit(' '),edit(old['action'])]:
            with self.assertRaises(ValueError):d.correct_action(b,bad)
        d.correct_action(b,f)
        with self.assertRaises(ValueError):d.correct_action(b,f)
        self.assertEqual(d.preview5(b)['Approved next action'],f['action'])
        self.assertIn('Correction · ',d.page('/history',{}))
        self.assertIn('Approve preview locally',d.page('/crm',{}))
        d.correct_action(b,edit(old['action']))
        self.assertNotIn(d.key(d.preview5(b)),d.receipts())
        self.assertEqual(len(d.state()[1]),3)
        self.assertEqual(d.state()[1][-1][2],old)
        stale=edit('Check new evidence')
        d.save('SCAN',dict(old,fingerprint='different'))
        with self.assertRaises(ValueError):d.correct_action(b,stale)
