"""Generate the constant tables used by the circuit. Write only to stdout."""
from reference import entry


def lines():
    yield 'pragma circom 2.2.3;'
    yield 'function constants(w,start){'
    yield ' var a[256];'
    yield ' for(var i=0;i<256;i++) a[i]=0;'
    for width in (4, 8, 7):
        offsets = [96] if width == 7 else range(0, 96, width)
        for start in offsets:
            yield f' if(w=={width} && start=={start}){{'
            for k in range(1 << width):
                yield f' a[{k}]={entry(start,k)};'
            yield ' return a; }'
    yield ' assert(0==1); return a; }'


if __name__ == "__main__":
    print("\n".join(lines()))
