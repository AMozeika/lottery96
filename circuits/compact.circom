pragma circom 2.2.3;
include "../circomlib/circuits/bitify.circom";
include "../circomlib/circuits/comparators.circom";
include "tables.circom";

// Incoming bits are already constrained by Num2Bits.
template OneHot(n) {
    signal input bits[n];
    signal output out[2**n];
    signal nodes[2*(2**n)-1];
    nodes[0] <== 1;
    for (var i=0;i<n;i++){
        for(var j=0;j<2**i;j++){
            var p=2**i-1+j;
            nodes[2*p+2] <== nodes[p]*bits[n-i-1];
            nodes[2*p+1] <== nodes[p]-nodes[2*p+2];
        }
    }
    for(var j=0;j<2**n;j++) out[j] <== nodes[2**n-1+j];
}

// 4-bit digit, pair of 4-bit digits, or 7-bit integer part.
template Lookup(w,start) {
    signal input bits[w];
    signal output out;
    var data[256]=constants(w,start);
    component lo=OneHot(4);
    for(var i=0;i<4;i++) lo.bits[i] <== bits[i];
    if(w==4){
        var s=0;
        for(var i=0;i<16;i++) s+=lo.out[i]*data[i];
        out <== s;
    } else {
        component hi=OneHot(w-4);
        for(var i=4;i<w;i++) hi.bits[i-4] <== bits[i];
        signal terms[2**(w-4)];
        var sum=0;
        for(var j=0;j<2**(w-4);j++){
            var row=0;
            for(var i=0;i<16;i++) row+=lo.out[i]*data[j*16+i];
            terms[j] <== row*hi.out[j];
            sum+=terms[j];
        }
        out <== sum;
    }
}
// The verifier derives rate from (f,D). Full u32 fractions require 229 bits.
// The 220-bit option reproduces the original f=1/30 benchmark.
template Compact(w, productBits) {
    assert(productBits==229 || productBits==220);
    assert(w==4 || w==8);
    signal input value;
    signal input ticket;
    signal input rate;
    signal output out;
    var n=96;
    var Q=2**96;
    component v=Num2Bits(64);
    v.in <== value;
    component scaled=Num2Bits(productBits);
    scaled.in <== value*rate;
    var count=96\w;
    component fractional[count];
    for(var k=0;k<count;k++){
        fractional[k]=Lookup(w,k*w);
        for(var j=0;j<w;j++) fractional[k].bits[j] <== scaled.out[64+k*w+j];
    }
    component whole=Lookup(7,96);
    for(var j=0;j<7;j++) whole.bits[j] <== scaled.out[160+j];
    component fits=IsZero();
    var high=0;
    for(var j=167;j<productBits;j++) high+=scaled.out[j];
    fits.in <== high;
    signal last <== 1+fits.out*(whole.out-1);
    component prod[count];
    var acc=fractional[0].out;
    for(var k=0;k<count;k++){
        prod[k]=Num2Bits(192);
        if(k==count-1) prod[k].in <== acc*last-1;
        else prod[k].in <== acc*fractional[k+1].out-1;
        acc=1;
        for(var j=96;j<192;j++) acc+=prod[k].out[j]*(2**(j-96));
    }
    signal loss <== acc;
    // Check ticket*Q < p*(Q-loss) by signed carries, radix 2^85.
    component bits=Num2Bits_strict();
    bits.in <== ticket;
    var digits[3]=[30754730205798503553171457,16566283758274153839477709,14625530778444767075111953];
    var offset=2**(n+1);
    var c=-1;
    component part[3];
    for(var i=0;i<3;i++) {
        var digit=0;
        for(var j=0;j<85;j++) {
            if(i*85+j<254) digit+=bits.out[i*85+j]*(2**j);
        }
        part[i]=Num2Bits(n+87);
        part[i].in <== digits[i]*(Q-loss)-digit*Q+c+offset*(2**85);
        c=-offset;
        for(var j=85;j<n+87;j++) c+=part[i].out[j]*(2**(j-85));
    }
    out <== part[2].out[n+86];
}
