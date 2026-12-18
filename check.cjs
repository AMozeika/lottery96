const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const vectors = require("./tests/vectors.json");
const root = path.resolve(process.argv[2] || "build");
async function load(name) {
  const dir = path.join(root, name + "_js");
  const calculator = require(path.join(dir, "witness_calculator.js"));
  return calculator(fs.readFileSync(path.join(dir, name + ".wasm")));
}
(async () => {
  const w = await load("c8");
  for (const {rate, value, ticket, win} of vectors) {
    const witness = await w.calculateWitness({rate, value, ticket}, true);
    assert.equal(witness[1], BigInt(win), JSON.stringify({value, ticket}));
  }
  console.log(vectors.length, "lottery witnesses passed");
  const pol = await load("pol_c8");
  const bytes = await pol.calculateWTNSBin(require("./tests/full-input.json"), true);
  const digest = require("node:crypto").createHash("sha256").update(bytes).digest("hex");
  assert.equal(digest, "5bb3e846b4c329c2646ca0389f5b61f297f5d638ee466c187ab49b6906261b9b");
  console.log("Full PoL witness matches the benchmark");
})().catch(err => {console.error(err); process.exitCode = 1;});
