// Derive the reference witnesses and verification keys from this build.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const path = require('node:path');
const snark = require(path.resolve('sj.cjs'));
const read = name => new Uint8Array(fs.readFileSync(name));
async function main() {
  for (const [name, fixture, digest] of [
    ['pol', 'input.json', 'cd7d883c610cbc0234572cdb91234333a0da22ef60b4a0092052f78c9140b6d4'],
    ['pol_c8', 'exp.json', '5bb3e846b4c329c2646ca0389f5b61f297f5d638ee466c187ab49b6906261b9b'],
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
