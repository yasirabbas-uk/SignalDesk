"""Run a disposable, offline CRM simulation in a separate folder."""
import tempfile, shutil, subprocess, sys
from pathlib import Path

def seed():
    from datetime import date
    import preview72
    import signaldesk_v7 as d
    preview72.seed()
    for name, kind, day, text in [
        ('orbitvale','Funding','2026-12-01','Fictional funding announcement'),
        ('orbitvale','Funding','2026-11-01','Earlier fictional funding announcement'),
        ('pinewave','CRM evaluation','2026-12-09','Fictional CRM evaluation notice'),
        ('pinewave','Revenue operations','2026-12-10','Fictional revenue operations programme'),
        ('lumora','Technology adoption','2026-12-11','Fictional technology rollout'),
        ('lumora','Expansion','2026-12-12','Fictional regional office announcement'),
        ('northbay','Sales leadership change','2026-12-08','Fictional appointment of sales director'),
        ('kitepath','Expansion','2026-08-01','Fictional older office announcement')]:
        day=str(date.fromisoformat(d.now()[:10])+(date.fromisoformat(day)-date(2026,12,17)))
        d.submit5('/signal','sd_demo_'+name,dict(kind=kind,day=day,summary=text,url='https://'+name+'.example/'+day))

if __name__=='__main__':
    src=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as folder:
        dst=Path(folder)
        for file in src.glob('*.py'):shutil.copy2(file,dst)
        (dst/'data').mkdir()
        shutil.copy2(src/'data/companies.json',dst/'data')
        subprocess.run([sys.executable,'-c','from preview8 import seed; seed()'],cwd=dst,check=True)
        subprocess.run([sys.executable,'signaldesk_v7.py'],cwd=dst,check=True)
