"""Recalculate the three-way native comparison with Python 3.9+."""
import csv
from pathlib import Path
from statistics import median, quantiles
from math import isclose

root = Path(__file__).resolve().parent
names = ["pol", "pol_c8", "pol_general"]
orders = [(0,1,2),(1,2,0),(2,0,1),(2,1,0),(1,0,2),(0,2,1)]

def read(file, rounds):
    with (root/file).open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == rounds*3
    for i, row in enumerate(rows):
        r, j = divmod(i, 3)
        assert int(row['round']) == r
        assert row['name'] == names[orders[r%6][j]]
        if 'total_ms' in row:
            assert isclose(float(row['total_ms']),sum(float(row[k]) for k in ('witness_ms','prove_ms','encoding_ms')))
    return rows

fresh = read('wruns.csv',60)
cached = [r for i in range(1,6) for r in read(f'runs{i}.csv',12)]
with (root/'summary.csv').open('w',newline='') as f:
    out = csv.writer(f)
    out.writerow(['mode','metric',*names,'general_vs_taylor_pct','general_vs_original_pct','original_vs_taylor_pct'])
    with (root/'dispersion.csv').open('w',newline='') as g:
        dist = csv.writer(g)
        dist.writerow(['mode','metric','case_or_paired_difference','p25','median','p75'])
        for mode, rows in [('fresh',fresh),('precomputed',cached)]:
            for field in list(rows[0])[2:]:
                v = [[float(r[field]) for r in rows if r['name']==n] for n in names]
                assert all(len(a)==60 and min(a)>0 for a in v)
                if field=='zkey_bytes':
                    assert all(len(set(a))==1 for a in v)
                t,o,u = map(median,v)
                out.writerow([mode,field,t,o,u,100*(u/t-1),100*(u/o-1),100*(o/t-1)])
                for n,a in zip(names,v):
                    dist.writerow([mode,field,n,*quantiles(a,method='inclusive')])
                for n,a in zip(names[:2],v):
                    delta = [x-y for x,y in zip(v[2],a)]
                    dist.writerow([mode,field,'pol_general minus '+n,*quantiles(delta,method='inclusive')])
