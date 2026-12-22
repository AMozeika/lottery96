const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const dir=path.resolve(process.argv[2],'c8_js');
(async()=>{
 const w=await require(path.join(dir,'witness_calculator.js'))(fs.readFileSync(path.join(dir,'c8.wasm')));
 let count=0;
 const rows=JSON.parse(fs.readFileSync('vectors.json','utf8'));
 for (const {rate,value,threshold} of rows){
   const t=BigInt(threshold);
   for(const ticket of [t-1n,t]){
    if(ticket<0n) continue;
    const r=await w.calculateWitness({rate,value,ticket:String(ticket)},true);
    assert.equal(r[1],BigInt(ticket<t));
    count++;
   }
 }
 console.log(rows.length,'cases,',count,'Circom boundary checks passed');
})().catch(err=>{console.error(err);process.exitCode=1});
