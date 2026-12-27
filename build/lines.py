"""Lines that must come out right: the examples people see first. Run after every retrain."""
import sys; sys.path.insert(0,'src')
from pathlib import Path
from model import Model
m=Model('build/model.json'); bad=0; rows=[l.split("|") for l in Path('data/must_pass.txt').read_text().splitlines()]
for t,w in rows:
    s=m.soften(t); ok=any(x in s.replace("'"," ").split() or x in s.replace(","," ").split() for x in w.split()) and (s!=t or w in t.split())
    if not ok: bad+=1; print("  WRONG",t,"->",s,"| want",w)
print(f"must pass: {len(rows)-bad}/{len(rows)}")
