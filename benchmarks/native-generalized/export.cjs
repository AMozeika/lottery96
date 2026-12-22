// Derive the reference witnesses and verification keys from this build.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const path = require('node:path');
const snark = require(path.resolve('sj.cjs'));
const read = name => new Uint8Array(fs.readFileSync(name));
async function main() {
  for (const [name, fixture, digest] of [
    ['pol_general', 'exp.json', '496bd3809b895d8c3e168e6cada8053a1783b490729625eb67b8d2c2400fead8'],
  ]) {
    const witness = {type: 'mem'};
    const input = JSON.parse(fs.readFileSync(fixture, 'utf8'));
    await snark.wtns.calculate(input, read(name + '_js/' + name + '.wasm'), witness);
    assert(await snark.wtns.check(read(name + '.r1cs'), witness));
    assert.equal(createHash('sha256').update(witness.data).digest('hex'), digest);
    const vk = await snark.zKey.exportVerificationKey(read(name + '.zkey'));
    fs.writeFileSync('../' + name + '.vk', JSON.stringify(vk));
    fs.writeFileSync('../' + name + '.wtns', witness.data);
    console.log(name, 'reference witness verified');
  }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
