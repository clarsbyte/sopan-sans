"""Print how the model rewrites each line given on stdin."""
import sys; sys.path.insert(0,'src')
from model import Model
m=Model('build/model.json')
for t in sys.stdin.read().splitlines():
    if t: print(f"{t:44} -> {m.soften(t)}")
