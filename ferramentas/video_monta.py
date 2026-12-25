"""video_monta.py: fonte/*.txt + tempos medidos (video/leg) -> traducao/videos/NNN.tsv (ini fim cor linha1 linha2). Confere largura e falas esquecidas."""
import glob,re,sys
from PIL import ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',61.6);L=lambda t:F.getlength(t)
IG={34:{2682},48:{46,370,384,505,514}}
FIXO={(16,16):(16,86,'C'),(16,62):(62,132,'B'),(34,2681):(2720,2771,'B'),(28,263):(263,299,'B'),(28,300):(300,320,'B'),(13,1084):(1082,1141,'B')}   # tempos vistos a mao
n=None;T={}
for f in sorted(glob.glob('traducao/videos/fonte/*.txt')):
    for l in open(f,encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('# '):n=int(l[2:]);T[n]=[]
        elif l:a,b=l.split('|',1);T[n].append((int(a),b))
tot=0
for n,E in T.items():
    R=[l.rstrip().split('\t') for l in open(f'video/leg/{n:03d}.tsv')];R=[[int(c[1]),int(c[2]),int(c[0]),int(c[6]),0] for c in R];o=[];ant=''
    for a,t in E:
        if (n,a) in FIXO:
            x,y,c=FIXO[n,a];o.append((x,y,c,t));tot+=1
            for r in R:
                if abs(r[0]-a)<=3:r[4]=1
            continue
        am=t.startswith('^');t=t.lstrip('^')
        g=[r for r in R if abs(r[0]-a)<=3 and (r[3]==1)==am]
        if not g:print(n,a,'sem tempo',t);continue
        for r in g:r[4]=1
        ini=min(r[0] for r in g);fim=max(r[1] for r in g)
        if t=='=':t=ant
        t=t.lstrip('=');ant=t;q=t.split(' / ')
        if len(q)==1 and L(t)>1560:   # quebra equilibrada
            w=t.split(' ');k=min(range(1,len(w)),key=lambda k:max(L(' '.join(w[:k])),L(' '.join(w[k:])))+(0 if w[k-1][-1] in ',.!?' else 60));q=[' '.join(w[:k]),' '.join(w[k:])]
        for x in q:
            if L(x)>1760:print(n,a,'LARGO',round(L(x)),x)
        cps=len(t)/((fim-ini+1)/23.976)
        if cps>26 and len(t)>14:print(n,a,'rapido',round(cps),t)
        o.append((ini,fim,'A' if am else 'B',*q));tot+=1
    for r in R:
        if not r[4] and r[0] not in IG.get(n,()):print(n,'esqueci',r)
    open(f'traducao/videos/{n:03d}.tsv','w',encoding='utf-8').write(''.join('\t'.join(map(str,x))+'\n' for x in o))
print(len(T),'videos',tot,'falas')
