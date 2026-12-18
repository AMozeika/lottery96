"""96 fractional bits, f=1/30. All decimal rounding decisions use intervals."""
from decimal import Decimal,localcontext,ROUND_CEILING,ROUND_FLOOR
from functools import lru_cache
P=21888242871839275222246405745257275088548364400416034343698204186575808495617
Q=1<<96

@lru_cache(None)
def certified_rate(D):
    if type(D) is not int or not 1<=D<1<<64: raise ValueError('D')
    for prec in (100,200,400):
        ends=[]
        with localcontext() as ctx:
            ctx.prec=prec
            for down in (True,False):
                ctx.rounding=ROUND_FLOOR if down else ROUND_CEILING
                adj=ctx.next_minus if down else ctx.next_plus
                opp=ctx.next_plus if down else ctx.next_minus
                rate=adj((Decimal(30)/29).ln())/opp(Decimal(2).ln())
                ends.append(int(rate*(1<<160)/D))
        if ends[0]==ends[1]: return ends[0]
    raise ArithmeticError('inconclusive')
    
@lru_cache(None)
def multiplier(D):
    if type(D) is not int or not 1<=D<1<<64: raise ValueError('D')
    return 71481461184103493011754997850262774630243430958//D

@lru_cache(None)
def entry(start,k):
    if k==0: return Q
    if start==96: return max(1,Q>>k)
    for prec in (100,200,400):
        ends=[]
        with localcontext() as ctx:
            ctx.prec=prec
            for down in (True,False):
                ctx.rounding=ROUND_FLOOR if down else ROUND_CEILING
                adj=ctx.next_minus if down else ctx.next_plus
                opp=ctx.next_plus if down else ctx.next_minus
                z=Decimal(-(k<<start))*opp(Decimal(2).ln())/Q
                ends.append(int((adj(z.exp())*Q).to_integral_value(rounding=ROUND_CEILING)))
        if ends[0]==ends[1]: return ends[0]
    raise ArithmeticError('inconclusive')

def loss(D,v):
    w=8
    if type(v) is not int or not 0<=v<1<<64: raise ValueError('input')
    t=multiplier(D)*v>>64
    acc=Q
    for j in range(0,96,w):
        c=entry(j,(t>>j)&((1<<w)-1))
        acc=(acc*c+Q-1)//Q
    return (acc*entry(96,min(96,t>>96))+Q-1)//Q

def threshold(D,v):
    return (P*(Q-loss(D,v))+Q-1)//Q

def wins(D, value, ticket):
    """Compare a canonical ticket to the first losing ticket."""
    if type(ticket) is not int or not 0 <= ticket < P:
        raise ValueError("noncanonical ticket")
    return ticket < threshold(D, value)


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description="Paired four-bit lottery, f = 1/30")
    parser.add_argument("D", type=int)
    parser.add_argument("value", type=int)
    parser.add_argument("ticket", type=int)
    args = parser.parse_args()
    print(json.dumps(dict(rate=str(multiplier(args.D)),
                          threshold=str(threshold(args.D, args.value)),
                          win=wins(args.D, args.value, args.ticket)), indent=2))
