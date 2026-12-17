import unittest
from unittest.mock import patch, MagicMock
import signaldesk_v7 as a

class Attio(unittest.TestCase):
    def setUp(self):
        self.rid='12345678-1234-1234-1234-123456789abc'
        self.row={'id':{'record_id':self.rid},'values':{'domains':[{'domain':'example.org'}]}}
        self.attrs=[dict(api_slug=k,type=v,is_writable=True) for k,v in a.FIELDS.items()]
        self.enterContext(patch.object(a,'ACCESS','fake'))
        self.enterContext(patch.object(a,'WRITE',False))
        self.enterContext(patch.object(a,'HTTPSConnection',side_effect=AssertionError))
    def lookup(self,rows):
        with patch.object(a,'api6',side_effect=[rows,self.attrs]) as api:
            result=a.match6('example.org')
            self.assertEqual([c.args[0] for c in api.call_args_list],['POST','GET'])
            return result
    def test_empty_fields(self):
        self.assertEqual(self.lookup([self.row])[2],{})
    def test_ambiguous(self):
        for rows in [[],[self.row]*2]:
            with self.assertRaises(ValueError):self.lookup(rows)
    def test_wrong_domain(self):
        self.row['values']['domains'][0]['domain']='other.org'
        with self.assertRaises(ValueError):self.lookup([self.row])
    def test_invalid_schema(self):
        self.attrs[0]['type']='text'
        with self.assertRaises(ValueError):self.lookup([self.row])
    def test_read_guard(self):
        for m in ['PUT','PATCH','DELETE','POST']:
            with self.assertRaises(ValueError):a.api6(m,'records/'+self.rid)
    def test_approval_and_changed_only(self):
        new=dict(zip(a.FIELDS,[35,99,'approved']))
        p=dict(old=dict(new,signaldesk_hiring_score=12),new=new,target=self.rid,domain='example.org',mode='Attio',report='')
        f=dict(domain=p['domain'],digest=a.key(p),checked='yes',confirm='UPDATE example.org')
        result={'id':self.row['id'],'values':{k:[dict(value=v)] for k,v in new.items()}}
        with patch.object(a,'plan6',return_value=p),patch.object(a,'api6',return_value=result) as api,patch.object(a,'db',MagicMock()):
            with self.assertRaises(ValueError):a.send6('test',f)
            a.WRITE=True
            for k in ('digest','checked','confirm'):
                with self.assertRaises(ValueError):a.send6('test',dict(f,**{k:''}))
            api.assert_not_called()
            a.send6('test',f)
            api.assert_called_once_with('PUT','records/'+self.rid,{'data':{'values':{'signaldesk_hiring_score':35}}})
            p['old']=new
            with self.assertRaises(ValueError):a.send6('test',dict(f,digest=a.key(p)))
            self.assertEqual(api.call_count,1)
