import unittest,sqlite3
import discovery81 as d
from datetime import date,timedelta
from xml.sax.saxutils import escape
from contextlib import closing

class Discovery85(unittest.TestCase):
    def check_feed(self,title,summary='',age=0):
        today=date(2026,12,18)
        url='https://example.org/rss'
        raw=f'<rss><channel><item><title>{escape(title)}</title><description>{escape(summary)}</description><pubDate>{today-timedelta(days=age)}</pubDate><link>/story</link></item></channel></rss>'.encode()
        self.stats=d.Counter()
        self.reasons={}
        self.rows=list(d.parse(raw,url,today,[],self.stats,self.reasons,title.split()[0]))
        return self.stats['Expansion']

    def test_headlines(self):
        for title in ['Stripe expands into Japan','Cloudflare opens a London office','Stripe launches in Japan','Cloudflare expands its presence in Europe','Stripe enters three new markets']:
            self.assertEqual(self.check_feed(title),1,title)

    def test_products(self):
        for title in ['Stripe launches Radar in Japan','Stripe Radar launches in Japan','Cloudflare expands network coverage in Europe','Stripe helps merchants expand into Japan','Stripe plans to open a new office','Cloudflare opens a new API']:
            self.assertEqual(self.check_feed(title),0,title)

    def test_summary(self):
        self.assertTrue(self.check_feed('Stripe news','<p>Stripe opens an office in Tokyo.</p>'))
        self.assertIn('Summary',next(iter(self.reasons.values())))
        self.assertFalse(self.check_feed('Stripe news','A client opens an office in Tokyo.'))

    def test_window(self):
        for age in [-1,0,90,91]:
            self.assertEqual(self.check_feed('Stripe opens an office',age=age),0<=age<=90)
            self.assertEqual(self.stats['outside'],int(age in [-1,91]))

    def test_repeat(self):
        self.check_feed('Stripe news','We opened a new office in Paris.')
        with closing(sqlite3.connect(':memory:')) as c:
            class App:
                def db(self):return c
            d.init(App())
            for n in (1,0):
                self.assertEqual(d.ingest(c,'stripe','https://example.org/rss',None,None,self.rows,self.reasons),n)
            self.assertEqual(c.execute('SELECT state FROM inbox81').fetchall(),[('Pending',)])
            self.assertEqual(c.execute('SELECT count(*) FROM reasons85').fetchone(),(1,))
