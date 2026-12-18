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
