"""Optional fictional scenarios for the separate Windows preview."""
from datetime import date,timedelta
import demo
import signaldesk_v7 as desk

def seed():
    demo.seed()
    existing=desk.state()[2]
    for i,(name,n,total,age) in enumerate([
        ('orbitvale',12,15,4),('pinewave',9,13,35),('lumora',7,9,6),
        ('northbay',5,6,38),('kitepath',2,4,3),('dayleaf',1,5,19)]):
        b='sd_demo_'+name
        if b in existing:continue
        day=date.fromisoformat(desk.now()[:10])-timedelta(days=i//2)
        for previous in (True,False):
            when=day-timedelta(days=7 if previous else 0)
            eligible=[10,11,7,4,3,1][i] if previous else n
            groups=[]
            for j in range(total):
                title=['Account Executive','Sales Development Representative','Business Development Representative'][j%3]
                posted=when-timedelta(days=age+j if j<eligible else 95+j)
                groups.append(dict(date=posted.isoformat(),posts=[[str(j),f'{title} · Region {j+1}',f'https://{name}.example/jobs/{j}']],separate=False))
            desk.save('SCAN',desk.report(b,when.isoformat(),groups))
if __name__=='__main__':
    seed()
