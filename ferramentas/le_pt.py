r"""Releitura so em portugues: le_pt.py <saida.txt> [--jp]  -> todas as cenas em ordem, "indice quem: fala" (falas seguidas do mesmo dono juntas com /indice)"""
import os,sys,glob,csv,collections
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N={'110':'Yu','111':'Yu','112':'Yu','120':'Miy','121':'Miy','130':'Mik','210':'Mik','215':'MikT','216':'MikT','220':'STJ','225':'STJ','310':'Ito','410':'Mei','510':'Rab','610':'Ter','620':'Yu2','710':'Gli','810':'Chi','910':'Muh','1010':'Tom','1020':'Kam','1110':'Chiyo','1120':'Guri','1130':'Pine','1210':'Aki','1310':'Tenge','1410':'Aoi','1510':'Ran','1610':'Ishi','1710':'Tsu'}
R=collections.defaultdict(dict)
for l in open(P+'/dados/falas.tsv',encoding='utf-8').read().split('\n')[1:]:
    if l:a,i,v,q,j,e=l.split('\t')[:6];R[a][int(i)]=(v,q,j,e)
o=[];visto={}
for a in sorted(R):
    p=f'{P}/traducao/cenas/{a[:-4]}.tsv'
    if not os.path.exists(p):continue
    L=[l.split('\t',1) for l in open(p,encoding='utf-8').read().split('\n') if l];s=[];u=None
    for i,t in L:
        v,q,j,e=R[a][int(i)];c=str(int(v)//10000) if v.isdigit() and int(v) else ''
        n=N.get(c,N.get(c[:-1]+'0',c) if c else ('~' if t.startswith('●') else q));t=t.replace('\\n',' ').replace('●','')
        if '--jp' in sys.argv:t+=' ['+j+']'
        if n==u:s[-1]+=f' /{i} {t}'
        else:s.append(f'{i} {n}: {t}');u=n
    b='\n'.join(s)
    if b in visto:o.append(f'=== {a[3:-4]} igual a {visto[b]}');continue
    visto[b]=a[3:-4];o.append(f'=== {a[3:-4]}\n'+b)
open(sys.argv[1],'w',encoding='utf-8',newline='\n').write('\n'.join(o)+'\n')
