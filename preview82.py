"""Disposable simulation with examples of score movements."""
from pathlib import Path
import tempfile,shutil,sys,subprocess

def seed():
    import preview81, alerts82, signaldesk_v7 as d
    from datetime import date,timedelta
    preview81.seed()
    today=date.fromisoformat(d.now()[:10])
    d.submit5('/signal','sd_demo_dayleaf',dict(kind='Funding',day=str(today-timedelta(days=88)),summary='Fictional funding round',url='https://dayleaf.example/funding'))
    alerts82.sample(d)
    d.submit5('/signal','sd_demo_northbay',dict(kind='Expansion',day=str(today),summary='Fictional regional office',url='https://northbay.example/office'))
    alerts82.sample(d)
if __name__=='__main__':
    src=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as folder:
        dst=Path(folder)
        for file in src.glob('*.py'):shutil.copy2(file,dst)
        (dst/'data').mkdir()
        shutil.copy2(src/'data/companies.json',dst/'data')
        subprocess.run([sys.executable,'-c','from preview82 import seed; seed()'],cwd=dst,check=True)
        subprocess.run([sys.executable,'signaldesk_v7.py'],cwd=dst,check=True)
