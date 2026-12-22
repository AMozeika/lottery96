"""96 fractional bits, proper u32 fractions (default 1/30). All decimal rounding decisions use intervals."""
from decimal import Decimal,localcontext,ROUND_CEILING,ROUND_FLOOR
from functools import lru_cache
P=21888242871839275222246405745257275088548364400416034343698204186575808495617
Q=1<<96

DEFAULT_F = (1, 30)


def _validate(D, f):
    if type(D) is not int or not 1 <= D < 1 << 64:
        raise ValueError("D must be a positive u64")
    if (type(f) is not tuple or len(f) != 2 or any(type(x) is not int for x in f)
            or not 0 < f[0] < f[1] < 1 << 32):
        raise ValueError("f must be (a, b) with 0 < a < b < 2**32")


def certified_rate(D, f=DEFAULT_F):
    """Enclose 2^160 log2(b/(b-a))/D and certify its integer part."""
    _validate(D, f)
    a, b = f
    q, remainder = divmod(b, b - a)
    # Exact powers of two can sit on a floor boundary at every precision.
    if remainder == 0 and q & (q - 1) == 0:
        return ((q.bit_length() - 1) << 160) // D
    prec = 100
    while True:
        ends = []
        with localcontext() as ctx:
            ctx.prec = prec
            for down in (True, False):
                ctx.rounding = ROUND_FLOOR if down else ROUND_CEILING
                adj = ctx.next_minus if down else ctx.next_plus
                opp = ctx.next_plus if down else ctx.next_minus
                # Decimal.ln rounds to nearest. Pad both logs outwards.
                rate = adj((Decimal(b) / (b - a)).ln()) / opp(Decimal(2).ln())
                ends.append(int(rate * (1 << 160) / D))
        if ends[0] == ends[1]:
            return ends[0]
        prec *= 2


@lru_cache(256)
def _constant(f):
    return certified_rate(1, f)


def multiplier(D, f=DEFAULT_F):
    _validate(D, f)
    return _constant(f) // D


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

def loss(D, v, f=DEFAULT_F):
    w=8
    if type(v) is not int or not 0<=v<1<<64: raise ValueError('input')
    t=multiplier(D, f)*v>>64
    acc=Q
    for j in range(0,96,w):
        c=entry(j,(t>>j)&((1<<w)-1))
        acc=(acc*c+Q-1)//Q
    return (acc*entry(96,min(96,t>>96))+Q-1)//Q

def threshold(D, v, f=DEFAULT_F):
    return (P*(Q-loss(D, v, f))+Q-1)//Q

def wins(D, value, ticket, f=DEFAULT_F):
    """Compare a canonical ticket to the first losing ticket."""
    if type(ticket) is not int or not 0 <= ticket < P:
        raise ValueError("noncanonical ticket")
    return ticket < threshold(D, value, f)


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description="Paired four-bit lottery, default f = 1/30")
    parser.add_argument("D", type=int)
    parser.add_argument("value", type=int)
    parser.add_argument("ticket", type=int)
    parser.add_argument("--f", default="1/30", metavar="A/B")
    args = parser.parse_args()
    try:
        f = tuple(map(int, args.f.split("/")))
        print(json.dumps(dict(rate=str(multiplier(args.D, f)),
                              threshold=str(threshold(args.D, args.value, f)),
                              win=wins(args.D, args.value, args.ticket, f)), indent=2))
    except ValueError as exc:
        parser.error(str(exc))
