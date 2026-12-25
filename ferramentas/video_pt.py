"""video_pt.py: troca a legenda inglesa queimada por português.
Fundo só é reposto (com o vídeo limpo da Vita) nos pixels das letras inglesas; o resto fica intacto da Steam.
Uso: video_pt.py <num> limites | video_pt.py <num> grava <saida.m1v opcional>"""
import sys,cv2,numpy as np,subprocess,functools
from PIL import Image,ImageDraw,ImageFont
D='saida_teste/video/';Y0,Y1=760,1060
F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',61.6)
def sobe(j):   # 960x540 -> 1080p, com leve nitidez (como no desenho original)
    u=cv2.resize(j[2:542],(1920,1080),interpolation=cv2.INTER_LANCZOS4)[Y0:Y1].astype(np.float32)
    return np.clip(u+.55*(u-cv2.GaussianBlur(u,(0,0),1.6)),0,255)
def segs(n):
    r=[]
    for l in open(f'traducao/videos/{n:03d}.tsv',encoding='utf-8'):
        c=l.rstrip('\n').split('\t');r.append((int(c[0]),int(c[1]),[x.replace('--','—') for x in c[2:]]))
    return r
def le(n):
    A=cv2.VideoCapture(f'{D}en{n:03d}.bin');B=cv2.VideoCapture(f'{D}jp{n:03d}.mp4')
    while 1:
        r,a=A.read();s,b=B.read()
        if not r:break
        yield a,(b if s else None)
def dif(a,u): return np.abs(a.astype(np.float32)-u).max(-1)
def nucleo(a):  # branco ou amarelo da legenda
    a=a.astype(int);return (a[...,1]>195)&(a[...,2]>195)&((a[...,0]>195)|(a[...,0]<120))
def mascaras(n):
    """por fala: pixels onde há letra inglesa (miolo branco/amarelo + contorno preto), iguais na maioria dos quadros"""
    S=segs(n);ac=[[0,0,0,0] for _ in S];K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    for i,(a,b) in enumerate(le(n)):
        for q,(x,y,_) in enumerate(S):
            if x<=i<=y:
                f=a[Y0:Y1];u=sobe(b);d=dif(f,u);e=(f.max(-1)<110)&(u.max(-1)>f.max(-1).astype(np.float32)+45)
                ac[q][0]=ac[q][0]+(d>34);ac[q][1]=ac[q][1]+nucleo(f);ac[q][2]=ac[q][2]+e;ac[q][3]=ac[q][3]+1
    M=[]
    for d,c,e,t in ac:
        br=(c/t>.6);es=(e/t>.5).astype(np.uint8);dd=(d/t>.45)
        # letra = branco/amarelo fixo colado em contorno ou em diferença real; contorno = preto fixo colado em branco fixo
        cont=es&cv2.dilate(br.astype(np.uint8),K(3));cn=(br&((cv2.dilate(cont,K(5))>0)|dd)).astype(np.uint8)
        cont=es&cv2.dilate(cn,K(3));base=cn|cont;m=base|((dd&(cv2.dilate(base,K(3))>0)).astype(np.uint8))
        nl,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,K(3)))   # tira ciscos longe do texto
        for k in range(1,nl):
            if st[k,4]<90:m[lb==k]=0
        M.append((cv2.dilate(m,K(2)),(cn&m)))
    return S,M
@functools.lru_cache(None)
def texto(ls):
    e=3;im=Image.new('RGBA',(1920*e,(Y1-Y0)*e),(0,0,0,0));d=ImageDraw.Draw(im);f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',61.6*e)
    F1=np.zeros((im.size[1],im.size[0]),np.uint8);cor=np.zeros((*F1.shape,4),np.uint8)
    for k,l in enumerate(ls):
        # 2a linha amarela = outra pessoa falando ao mesmo tempo; linha começada por | = mesma fala
        c=(248,230,34) if k==1 and not l.startswith('|') else (234,233,234);l=l.lstrip('|');p=((960+.0)*e,(937-Y0+66*k)*e)
        g=Image.new('L',im.size,0);ImageDraw.Draw(g).text(p,l,font=f,fill=255,anchor='ms');g=np.asarray(g)
        fora=cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*e+1,2*e+1)));dentro=cv2.erode(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*e-1,2*e-1)))
        cor[fora>127]=(0,0,0,255);cor[dentro>127]=c+(255,)
    im=Image.fromarray(cor)
    a=np.asarray(im.convert('RGBa')).astype(np.float32);a=cv2.resize(a,(1920,Y1-Y0),interpolation=cv2.INTER_AREA)
    return a[...,2::-1],a[...,3:]/255
def compoe(a,b,m,ls):
    f=a[Y0:Y1].astype(np.float32);u=sobe(b)
    # acerta a cor da Vita pela vizinhança das letras, faixa por faixa
    anel=(cv2.dilate(m,np.ones((21,21),np.uint8))>0)&(m==0)&(np.abs(f-u).max(-1)<40);w=anel.astype(np.float32)
    s=cv2.GaussianBlur(w,(0,0),14)[...,None]+1e-3;u=u+cv2.GaussianBlur((f-u)*w[...,None],(0,0),14)/s
    al=np.minimum(cv2.GaussianBlur(m.astype(np.float32),(0,0),.8),1)[...,None];al=np.maximum(al,cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32)[...,None])
    limpo=f*(1-al)+u*al;c,A=texto(tuple(ls));o=a.copy();o[Y0:Y1]=np.clip(limpo*(1-A)+c+.5,0,255);return o,np.clip(limpo,0,255).astype(np.uint8)
if __name__=='__main__':
    n=int(sys.argv[1]);S,M=mascaras(n)
    if sys.argv[2]=='limites':
        P=[[] for _ in S]
        for i,(a,b) in enumerate(le(n)):
            c=nucleo(a[Y0:Y1])
            for q in range(len(S)):P[q].append(c[M[q][1]>0].mean() if M[q][1].any() else 0)
        for q,(x,y,t) in enumerate(S):
            v=np.array(P[q]);on=np.where(v>.8)[0];on=on[(on>x-40)&(on<y+40)];print(x,y,'->',on.min() if len(on) else None,on.max() if len(on) else None,int(M[q][1].sum()),t[0])
    elif sys.argv[2]=='mostra':
        fs=[int(x) for x in sys.argv[3].split(',')];L=[]
        for i,(a,b) in enumerate(le(n)):
            if i in fs:
                q=[k for k,s in enumerate(S) if s[0]<=i<=s[1]][0];o,l=compoe(a,b,M[q][0],S[q][2]);L.append(np.vstack([a[Y0:Y1],l,o[Y0:Y1]])[:,300:1620])
        cv2.imwrite(D+'comp.png',np.vstack(L))
    if sys.argv[2]=='grava':
        import glob;ff=glob.glob('instalador/motor/ffmpeg*.exe')[0]
        # guarda o resultado sem perda; a gravação em MPEG-1 é feita depois (video_enc.py)
        P=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24000/1001','-i','-']+'-pix_fmt yuv420p -c:v libx264 -preset ultrafast -qp 0'.split()+[sys.argv[3]],stdin=subprocess.PIPE)
        ini=[next((k for k,s in enumerate(S) if s[0]<=i<=s[1]),None) for i in range(200000 if n<0 else 40000)]
        for i,(a,b) in enumerate(le(n)):
            k=ini[i];P.stdin.write((compoe(a,b,M[k][0],S[k][2])[0] if k is not None and b is not None else a).tobytes())
        P.stdin.close();P.wait()
