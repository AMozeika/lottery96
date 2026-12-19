// Give the pinned Circom WASM compiler access only to the circuit build tree.
const {WASI} = require('node:wasi');
const fs = require('node:fs');
const wasi = new WASI({
  version: 'preview1',
  args: ['circom', ...process.argv.slice(2)],
  preopens: {'.': process.cwd()},
});
const compiler = new WebAssembly.Module(fs.readFileSync('package/circom.wasm'));
wasi.start(new WebAssembly.Instance(compiler, wasi.getImportObject()));
