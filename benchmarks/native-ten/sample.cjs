const fs=require('fs');
const {nf_sk,staking_sk,nonce,value,epoch_nonce}=JSON.parse(fs.readFileSync('keys/exp.json'));
const P=21888242871839275222246405745257275088548364400416034343698204186575808495617n;
(async()=>{
 const w=await require(process.cwd()+'/general/sample_js/witness_calculator.js')(fs.readFileSync('general/sample_js/sample.wasm'));
 for(let slot=1;slot<=216000;slot++){
 const t=(await w.calculateWitness({nf_sk,staking_sk,nonce,value,epoch_nonce,slot},true))[1];
 if(t*2000n<P){console.log(slot,String(t));return;}
 }
 throw Error('No synthetic winning slot');
})().catch(e=>{console.error(e);process.exitCode=1});
