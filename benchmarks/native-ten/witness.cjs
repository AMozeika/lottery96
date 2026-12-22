const fs=require('fs');
(async()=>{
 const w=await require(process.cwd()+'/general/pol_c8_js/witness_calculator.js')(fs.readFileSync('general/pol_c8_js/pol_c8.wasm'));
 for(let j=0;j<10;j++){
 const bytes=await w.calculateWTNSBin(JSON.parse(fs.readFileSync('ten/'+j+'.json')),true);
 fs.writeFileSync('ten/'+j+'.wtns',bytes);
 console.log(j,bytes.length);
 }
})().catch(e=>{console.error(e);process.exitCode=1});
