import sys,json,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import reference as r
slot,ticket=map(int,Path('sample.txt').read_text().split())
base=json.loads(Path('keys/exp.json').read_text())
m=2**32-1
f=[(1,m),(1,1000),(1,100),(1,30),(1,20),(1,10),(1,2),(9,10),(99,100),(m-1,m)]
Path('ten').mkdir(exist_ok=True)
with open('ten/config.csv','w') as file:
 out=csv.writer(file)
 out.writerow(['id','fraction','D','v','slot','rate','ticket','threshold'])
 for j,ab in enumerate(f):
  d=23 if j==0 else 10**8
  v=int(base['value'])
  k=r.certified_rate(d,ab)
  t=r.threshold(d,v,ab)
  assert ticket<t
  out.writerow([j,'%d/%d'%ab,d,v,slot,k,ticket,t])
  Path(f'ten/{j}.json').write_text(json.dumps(dict(base,sl=str(slot),rate=str(k))))
