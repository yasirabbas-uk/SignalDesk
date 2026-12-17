from pathlib import Path
import tempfile,shutil,sys,subprocess

def seed():
    import preview8, discovery81 as news, signaldesk_v7 as d
    from datetime import date
    preview8.seed()
    news.init(d)
    today=date.fromisoformat(d.now()[:10])
    with d.db() as c:
        for name,headline in [('pinewave','Pinewave raises £12m in Series A funding'),('pinewave','Pinewave appoints a new Chief Revenue Officer'),('lumora','Lumora opens a new office in Bristol')]:
            url='https://'+name+'.example/news/'
            raw=f'<rss><channel><item><title>{headline}</title><link>{url}{headline.split()[1]}</link><pubDate>{today}</pubDate></item></channel></rss>'.encode()
            news.ingest(c,'sd_demo_'+name,url,raw,today)
if __name__=='__main__':
    src=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as folder:
        dst=Path(folder)
        for file in src.glob('*.py'):shutil.copy2(file,dst)
        (dst/'data').mkdir()
        shutil.copy2(src/'data/companies.json',dst/'data')
        subprocess.run([sys.executable,'-c','from preview81 import seed; seed()'],cwd=dst,check=True)
        subprocess.run([sys.executable,'signaldesk_v7.py'],cwd=dst,check=True)
