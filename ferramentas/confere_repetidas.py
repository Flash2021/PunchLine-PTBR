import re,glob,collections,sys
import os;P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
sys.path.insert(0,P+'/ferramentas')
import json
F=json.load(open(P+'/traducao/fila.json',encoding='utf-8'))
pt={}
for p in glob.glob(P+'/traducao/pt/lote_*.tsv'):
    for l in open(p,encoding='utf-8').read().split('\n'):
        if l: a,b=l.split('\t',1); pt[int(a)]=b
def nj(s):
    s=re.sub(r'｛([^；｝]*)；[^｝]*｝',r'\1',s); return re.sub(r'[\s　…。、！？!?―ー～~「」『』（）()●♪・っッぁぃぅぇぉ\\n]','',s)
def np(s): return re.sub(r'[^\w]+',' ',s.replace('\\n',' ').lower()).strip()
G=collections.defaultdict(list)
for u in F:
    k=nj(u['jp'])
    if len(k)>=7: G[k].append(u)
n=0
for k,us in G.items():
    v={np(pt[u['id']]) for u in us}
    if len(v)>1:
        n+=1; print('##',us[0]['jp'].replace('\n',''))
        for u in us: print('  ',u['onde'][0][0][3:-4],u['onde'][0][1],pt[u['id']])
print(n)
