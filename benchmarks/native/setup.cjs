// Local test setup only. No generated material belongs in a deployment.
const snark = require('./sj.cjs');
const fs = require('node:fs');
const entropy = () => require('node:crypto').randomBytes(32).toString('hex');

async function main() {
  const phase2 = {type: 'mem'};
  if (fs.existsSync('bench.ptau')) {
    phase2.data = fs.readFileSync('bench.ptau');
  } else {
    const curve = await snark.curves.getCurveFromName('bn128', {singleThread: true});
    const initial = {type: 'mem'}, contributed = {type: 'mem'};
    await snark.powersOfTau.newAccumulator(curve, 16, initial);
    console.log('Preparing power-16 test setup. This can take hours.');
    await snark.powersOfTau.contribute(initial, contributed, 'test', entropy());
    await snark.powersOfTau.preparePhase2(contributed, phase2);
    fs.writeFileSync('bench.ptau', phase2.data);
  }
  for (const name of ['pol', 'pol_c8']) {
    const initial = {type: 'mem'}, key = {type: 'mem'};
    await snark.zKey.newZKey(fs.readFileSync(name + '.r1cs'), phase2, initial, console);
    await snark.zKey.contribute(initial, key, 'test', entropy());
    fs.writeFileSync(name + '.zkey', key.data);
    console.log(name, key.data.length, 'bytes');
  }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
