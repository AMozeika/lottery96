"""Create a new build tree from existing pinned Logos and circomlib checkouts."""
from pathlib import Path
from hashlib import sha256
import sys,shutil,re

here=Path(__file__).resolve().parent
legacy = sys.argv[1:2] == ["--legacy"]
args = sys.argv[2:] if legacy else sys.argv[1:]
if len(args)!=3:
    sys.exit("Usage: python3 prepare.py [--legacy] LOGOS_SOURCE CIRCOMLIB NEW_DIRECTORY")
logos,lib,dest=map(lambda p:Path(p).resolve(),args)
pins={"pol.circom":"f8a02a0e699dca46e3019949685909f849a118a8337061d1c7406442920c36f1",
      "pol_lib.circom":"d64934119270c8e7854152899c464108cfc95585ccb68e47f8785a88de73632d"}
for file,digest in pins.items():
    if sha256((logos/'mantle'/file).read_bytes()).hexdigest()!=digest:
        sys.exit(f"Unexpected source for {file}. Check your Logos revision.")
if not (lib/'circuits/bitify.circom').is_file():
    sys.exit("Missing circomlib circuits")
dest.mkdir()
m=dest/'mantle'
shutil.copytree(here/'circuits',m)
template = "Compact(8,220)" if legacy else "Compact(8,229)"
if legacy:
    standalone = m / "c8.circom"
    standalone.write_text(standalone.read_text().replace("Compact(8,229)", template))
for file in pins:
    shutil.copy(logos/'mantle'/file,m)
for folder in ('hash_bn','ledger','misc'):
    shutil.copytree(logos/folder,dest/folder)
shutil.copytree(lib/'circuits',dest/'circomlib/circuits')
s=(m/'pol_lib.circom').read_text()
i=s.index('    // Compute the lottery threshold')
j=s.index('    // Check that every constraint holds',i)
label,source,public,decl='c8','compact','rate','rate'
new=s[:i]+f"""    component winning = {template};
    winning.ticket <== ticket.out;
    winning.value <== value;
    winning.{public} <== {public};
"""+s[j:]
new=re.sub(r'signal input t0;[^\n]*\n    signal input t1;',f'signal input {decl};',new)
new=new.replace('lottery_checker.t0 <== t0;\n    lottery_checker.t1 <== t1;',f'lottery_checker.{public} <== {public};')
assert 't0' not in new and 't1' not in new
name='pol_'+label
(m/f'{name}_lib.circom').write_text(new.replace('include "../misc/comparator.circom";',f'include "../misc/comparator.circom";\ninclude "{source}.circom";'))
(m/f'{name}.circom').write_text((m/'pol.circom').read_text().replace('pol_lib',name+'_lib').replace('t0, t1',public))
