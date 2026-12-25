# corr.py arquivo_de_correcoes: linhas "cena indice|texto" ; frase longa muda a unidade (todas as cenas repetidas), curta (<=10 JP) so ali; "!" antes = so ali
import sys,json,glob,re,os
P=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)));F=json.load(open(P+'/traducao/fila.json',encoding='utf-8'))
W={(a[3:-4],int(i)):u for u in F for a,i in u['onde']}
lot={};
for p in glob.glob(P+'/traducao/pt/lote_*.tsv'):
    for n,l in enumerate(open(p,encoding='utf-8').read().split('\n')):
        if l:lot[int(l.split('\t')[0])]=(p,n)
aj=P+'/traducao/ajustes_cena.tsv';A=[l.split('\t',2) for l in open(aj,encoding='utf-8').read().split('\n') if l];A={(a[3:-4],int(i)):t for a,i,t in A}
ed={}
def limpa(j):return len(re.sub(r'[\s　…。、！？!?―ー～「」●]','',j))
for l in open(sys.argv[1],encoding='utf-8').read().split('\n'):
    if not l.strip():continue
    k,t=l.split('|',1);so=k.startswith('!');c,i=k.strip('!').split();i=int(i);u=W[c,i];j=u['jp']
    old=A.get((c,i))
    if old is None:
        p,n=lot[u['id']];old=open(p,encoding='utf-8').read().split('\n')[n].split('\t',1)[1]
        if (p,n) in ed:old=ed[p,n]
    if old.startswith('●') and not t.startswith('●'):t='●'+t
    if len(u['onde'])>1 and (so or limpa(j)<=10) or (c,i) in A:A[c,i]=t;w='CENA'
    else:ed[lot[u['id']]]=t;w='x%d'%len(u['onde'])
    print(c,i,w,'|',old,'=>',t,'|',j)
for (p,n),t in ed.items():
    L=open(p,encoding='utf-8').read().split('\n');L[n]=L[n].split('\t',1)[0]+'\t'+t;open(p,'w',encoding='utf-8',newline='\n').write('\n'.join(L))
open(aj,'w',encoding='utf-8',newline='\n').write(''.join(f'SCN{c}.lua\t{i}\t{t}\n' for (c,i),t in sorted(A.items())))
