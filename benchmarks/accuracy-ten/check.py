from decimal import Decimal as R, getcontext,localcontext
from pathlib import Path
import subprocess,json,csv,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import reference as ref
getcontext().prec=110
M=2**32-1
U=2**64-1
D=10**8
F=[(1,M),(1,1000),(1,100),(1,30),(1,20),(1,10),(1,2),(9,10),(99,100),(M-1,M)]
V=[100,10**5,10**6,10**7,D//2,D,2*D,10*D,100*D]
N=[2,10,100]
grid=sorted(set([v//n for v in V for n in N+[1]]+[0,U]))
edge=[0,1,2,100,10000,U//2,U-1,U]
dense=list(range(10001))+[10**6*i for i in range(1,10001)]
requests=[]
for a,b in F:
 for d,values in [(D,grid),(1,edge),(U,edge),(D,dense),(U,list(range(10001)))]:
  requests.append(' '.join(map(str,[a,b,d,*values])))
exe=Path(sys.argv[1]).resolve()
run=subprocess.run([exe],input='\n'.join(requests)+'\n',text=True,check=True,stdout=subprocess.PIPE)
data={}
for line in run.stdout.splitlines():
 a,b,d,v,k,t=map(int,line.split())
 data[a,b,d,v]=k,t
def ideal(a,b,d,v,prec):
 with localcontext() as ctx:
  ctx.prec=prec
  z=(R(b-a)/b).ln()*v/d
  return 1-z.exp() if z>-500 else R(1)
def write(name,head,rows):
 with open(name+'.csv','w',newline='') as file:
  w=csv.writer(file)
  w.writerow(head.split())
  w.writerows(rows)
B=(25+2*R(2).ln())/ref.Q
vectors=[]; summary=[]; primary=[]; splits=[]; edges=[]; mono=[]
for a,b in F:
 label=f'{a}/{b}'
 for d,values in [(D,grid),(1,edge),(U,edge)]:
  k0=ref.certified_rate(d,(a,b))
  for v in values:
   k,t=data[a,b,d,v]
   assert k==k0 and t==ref.threshold(d,v,(a,b))
   vectors.append(dict(f=label,D=str(d),value=str(v),rate=str(k),threshold=str(t)))
   p=R(t)/ref.P
   y=ideal(a,b,d,v,110)
   assert abs(y-ideal(a,b,d,v,160))<R('1e-100')
   e=abs(p-y)
   assert e<B
   if d!=D or v not in V:
    edges.append([label,d,v,y,p,e,e/y if y else 'NA'])
  pairs=sorted((v,t) for (aa,bb,dd,v),(k,t) in data.items() if (aa,bb,dd)==(a,b,d))
  diffs=[r[1]-l[1] for l,r in zip(pairs,pairs[1:])]
  mono.append([label,d,len(diffs),sum(x==0 for x in diffs),sum(x<0 for x in diffs)])
 errs=[]; changes=[]
 for v in V:
  y=ideal(a,b,D,v,110)
  p=R(data[a,b,D,v][1])/ref.P
  e=abs(y-p)
  errs.append((e,e/y))
  primary.append([label,R(v)/D,y,p,e,e/y])
  for n in N:
   t=data[a,b,D,v//n][1]
   # Exact integer numerator of split probability minus unsplit probability.
   diff=R((ref.P-data[a,b,D,v][1])*ref.P**(n-1)-(ref.P-t)**n)/R(ref.P**n)
   assert -n*B-R(1)/ref.P<diff<B+R(n)/ref.P
   splits.append([label,R(v)/D,n,diff])
   changes.append(diff)
 summary.append([label,max(x for x,y in errs),max(y for x,y in errs),min(changes),max(changes)])
write('summary','f max_absolute max_relative min_split_delta max_split_delta',summary)
write('grid','f x ideal actual absolute relative',primary)
write('other','f D v ideal actual absolute relative',edges)
write('splits','f x notes split_minus_unsplit',splits)
write('monotonicity','f D comparisons ties decreases',mono)
Path('vectors.json').write_text(json.dumps(vectors,indent=1))
print('Unique cases',len(data),'comparisons/ties/decreases',*[sum(r[i] for r in mono) for i in [2,3,4]])
for r in summary:print(r[0],*[f'{x:.4E}' for x in r[1:]])
print('worst relative edge',max((r for r in edges if r[2]),key=lambda r:r[-1])[:3],max(r[-1] for r in edges if r[2]))

assert len(data)==300170 and len(vectors)==400 and len(primary)==90 and len(splits)==270
assert sum(r[2] for r in mono)==300140 and all(r[4]==0 for r in mono)
