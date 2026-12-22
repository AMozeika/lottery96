from pathlib import Path
import math,csv,statistics as st
here=Path(__file__).resolve().parent
def read(name):
    with (here/name).open() as f:
        return list(csv.DictReader(f))
cfg=read('config.csv')
rows=read('runs.csv')
assert len(rows)==600 and len(cfg)==10
metrics=['witness_ms','prove_ms','encoding_ms','total_ms','verify_ms']
samples=[{m:[] for m in metrics} for c in cfg]
for i,r in enumerate(rows):
    k,j=divmod(i,10)
    n=(k+[0,1,9,2,8,3,7,4,6,5][j])%10
    assert (int(r['round']),int(r['id']))==(k,n)
    assert math.isclose(sum(float(r[m]) for m in metrics[:3]),float(r['total_ms']))
    for m in metrics:
        x=float(r[m])
        assert 0<x<math.inf
        samples[n][m].append(x)
with (here/'summary.csv').open('w',newline='') as f,(here/'dispersion.csv').open('w',newline='') as g:
    w,z=csv.writer(f),csv.writer(g)
    w.writerow(['fraction','D','rounds',*metrics])
    z.writerow(['fraction','D','metric','q25','median','q75','median_change_pct_vs_1_30','paired_delta_q25','paired_delta_median','paired_delta_q75'])
    for c,s in zip(cfg,samples):
        tag=[c['fraction'],c['D']]
        w.writerow([*tag,60,*[st.median(s[m]) for m in metrics]])
        for m in metrics:
            x,y=s[m],samples[3][m]
            q=st.quantiles(x,method='inclusive')
            delta=st.quantiles([a-b for a,b in zip(x,y)],method='inclusive')
            z.writerow([*tag,m,*q,100*(st.median(x)/st.median(y)-1),*delta])
for m in metrics:
    x=[st.median(s[m]) for s in samples[1:]]
    print(m,min(x),max(x),100*(max(x)/min(x)-1), 'reference',x[2])
# Round-normalized medians adjust for common changes in machine load.
with (here/'normalized.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['fraction','D','metric','q25_pct','median_pct','q75_pct'])
    for c,s in zip(cfg,samples):
        for m in metrics:
            x=[100*(v/st.median(other[m][i] for other in samples[1:])-1) for i,v in enumerate(s[m])]
            w.writerow([c['fraction'],c['D'],m,*st.quantiles(x,method='inclusive')])
