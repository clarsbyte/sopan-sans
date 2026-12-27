import sys;sys.path.insert(0,'src')
from model import *; from lexicon import *; from evaluate import predict_marked
m=Model('build/model.json'); ok={"MAD":0,"BANTER":0}; n={"MAD":0,"BANTER":0}
for l in open('data/mood_test.tsv'):
    if l[0]=='#': continue
    t,w=l.rstrip('\n').split('\t'); plain,g=predict_marked(m,t); n[w]+=1; ok[w]+=g[0]==w
    if g[0]!=w and '-v' in sys.argv: print('  miss',t,w,g)
print('mood test',ok,'of',n)
if '-w' in sys.argv:
    M,B=SENSES.index('MAD'),SENSES.index('BANTER')
    for w in "marah emosi kesel benci muak kecewa bete sakit hati nangis jijik wkwk ngakak kocak kangen lucu".split():
        i=m.vocab.get(w); print(w, None if i is None else [m.weights[b][i][M]-m.weights[b][i][B] for b in range(4)])
