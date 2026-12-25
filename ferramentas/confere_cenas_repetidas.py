# mesma fala + vizinhas iguais no japones (cena repetida) mas PT diferente
import glob,collections
import os;P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
J=collections.defaultdict(dict)
for l in open(P+'/dados/falas.tsv',encoding='utf-8').read().split('\n')[1:]:
    if l: x=l.split('\t'); J[x[0][:-4]][int(x[1])]=x[4].replace('\\n','').replace('　','')
D=collections.defaultdict(list)
for c in J:
    try:T={int(a.split('\t',1)[0]):a.split('\t',1)[1] for a in open(f'{P}/traducao/cenas/{c}.tsv',encoding='utf-8').read().split('\n') if a}
    except OSError: continue
    k=sorted(J[c])
    for n,i in enumerate(k):
        for v in ([k[n-1]] if n else [])+([k[n+1]] if n+1<len(k) else []):
            if i in T: D[(J[c][i],J[c][v],v>i)].append((c[3:],i,T[i]))
s=set()
for q,L in D.items():
    if len({t.replace('\\n',' ').strip('●') for _,_,t in L})>1 and (q[0],tuple(L)) not in s:
        s.add((q[0],tuple(L)));print('##',q[0]);[print('  ',*x) for x in L]
