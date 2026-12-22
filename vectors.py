from reference import P,threshold,multiplier
from pathlib import Path
import random,json
M=(1<<64)-1
rng=random.Random(608)
pairs=[(1,0),(1,1),(1,M),(M,1),(M,M),(M,1<<63),(10**19,10**12),
       (2*10**17,10**19),(1<<32,0x5555555555555555),(10**9,10**9)]
pairs+=[(rng.randrange(1,M),rng.randrange(1,M)) for _ in range(8)]
for k in [1,63,64,95,96,127,128,129,256]:
    v=(k*(1<<160)+multiplier(1)-1)//multiplier(1)
    pairs.extend([(1,v-1),(1,v)])

vectors=[]
pairs.extend([(10**8,50_000_000),(934466094201709,149265507981299)])
for D,v in pairs:
    cut=threshold(D,v)
    for t in sorted({cut-1,cut,0,P-1,rng.randrange(P)}):
        if 0<=t<P:
            vectors.append(dict(D=str(D),value=str(v),ticket=str(t),rate=str(multiplier(D)),
                                threshold=str(cut),win=int(t<cut)))
Path("tests/vectors.json").write_text(json.dumps(vectors,indent=2)+"\n")

# Shared boundary cases for the configurable coefficient. The case 3/4
# at v=2^63 has whole exponent 2^64, which must not wrap to zero.
B = 2**32 - 1
fractions = []
for a,b in [(1,B), (1,30), (2,60), (1,20), (1,10), (1,2), (632,1000),
            (633,1000), (3,4), (7,8), (31,32), (B-1,B)]:
    for D,v in [(1,0),(1,1),(1,M),(1,1<<63),(M,M),(M,1),(10**8,50_000_000)]:
        fractions.append((a,b,D,v))
for n in [95,96,97,127,128,129]:
    fractions.append((1,2,1,n))
for _ in range(32):
    b = rng.randrange(2,B+1)
    fractions.append((rng.randrange(1,b), b, rng.randrange(1,M+1), rng.randrange(0,M+1)))
rows = [dict(a=a,b=b,D=str(d),value=str(v),rate=str(multiplier(d,(a,b))),
             threshold=str(threshold(d,v,(a,b)))) for a,b,d,v in fractions]
Path("tests/fractions.json").write_text(json.dumps(rows,indent=2)+"\n")
