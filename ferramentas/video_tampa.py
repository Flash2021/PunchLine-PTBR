"""video_tampa.py <n>: faz a 'tampa' do video n: so as letras (fundo limpo + portugues) e a mascara, para os blocos com legenda.
saida: video/tampa/NNN_cor.mkv, NNN_mas.mkv (1920x304 em y=760) e NNN.txt (blocos: quadro inicial, final)"""
import sys,os,glob,time,subprocess,functools,cv2,numpy as np
sys.path.insert(0,'ferramentas');from PIL import Image,ImageDraw,ImageFont
from usm_quadros import D
from usm_troca import chunks
cv2.setNumThreads(2)
FF=glob.glob('instalador/motor/ffmpeg*.exe')[0]
Y0,Y1=760,1064;H=Y1-Y0
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def segs(n):
    r=[]
    for l in open(f'traducao/videos/{n:03d}.tsv',encoding='utf-8'):
        c=l.rstrip('\n').split('\t');r.append((int(c[0]),int(c[1]),c[2],tuple(c[3:])))
    return r
def sobe(j):   # faixa 960 -> 1920, com leve nitidez
    a=2+Y0//2;u=cv2.resize(j[a-8:a+H//2+8],(1920,H+32),interpolation=cv2.INTER_LANCZOS4)[16:16+H].astype(np.float32)
    return np.clip(u+.55*(u-cv2.GaussianBlur(u,(0,0),1.6)),0,255)
def mascara(am,cor):   # am = [(faixa steam, faixa vita)]
    s=[0,0,0]
    for f,u in am:
        d=np.abs(f.astype(np.float32)-u).max(-1);a=f.astype(int);br=(a[...,1]>195)&(a[...,2]>195)&((a[...,0]<120) if cor=='A' else (a[...,0]>195))
        e=(f.max(-1)<110)&(u.max(-1)>f.max(-1).astype(np.float32)+45);s=[x+y for x,y in zip(s,(d>34,br,e))]
    t=len(am);br=s[1]/t>.6;es=(s[2]/t>.5).astype(np.uint8);dd=s[0]/t>.45
    cont=es&cv2.dilate(br.astype(np.uint8),el(3));cn=(br&((cv2.dilate(cont,el(5))>0)|dd)).astype(np.uint8)
    cont=es&cv2.dilate(cn,el(3));base=cn|cont;m=base|(dd&(cv2.dilate(base,el(3))>0)).astype(np.uint8)
    nl,lb,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(m,el(3)))
    for k in range(1,nl):
        if st[k,4]<90:m[lb==k]=0
    return cv2.dilate(m,el(2)),(cn&m).astype(bool),(cont&m&(1-cn)).astype(bool)
ESTILO={41:('arial.ttf',62.9,1.0),4:('arial.ttf',69,1.06)}   # videos com outra letra: fonte, corpo, largura (engrossada ~1 px)
NUM=[0]
@functools.lru_cache(64)
def texto(it):   # it = ((cor, linhas),...)
    e=3;F1=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',61.6*e);c4=np.zeros((H*e,1920*e,4),np.uint8)
    for cor,ls in it:
        for k,l in enumerate(ls):
            rgb=(248,230,34) if cor=='A' else (234,233,234);y=937+66*(k+(cor=='A'));Fo=F1;fi=e-1;larg=1
            if NUM[0] in ESTILO:fn,tm,larg=ESTILO[NUM[0]];Fo=ImageFont.truetype('C:/Windows/Fonts/'+fn,tm*e);fi=-1
            if l=='9 meses atrás...':y=875;Fo=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',47*e);fi=0
            g=Image.new('L',(1920*e,H*e),0);ImageDraw.Draw(g).text((960*e,(y-Y0)*e),l,font=Fo,fill=255,anchor='ms')
            if larg!=1:g=g.transform(g.size,Image.AFFINE,(1/larg,0,960*e*(1-1/larg),0,1,0),Image.BICUBIC)
            g=np.asarray(g)
            if fi<0:g=cv2.dilate(g,el(2));fi=0
            c4[cv2.dilate(g,el(e))>127]=(0,0,0,255);c4[(cv2.erode(g,el(fi)) if fi else g)>127]=rgb+(255,)
    a=np.asarray(Image.fromarray(c4).convert('RGBa')).astype(np.float32);a=cv2.resize(a,(1920,H),interpolation=cv2.INTER_AREA)
    return a[...,2::-1],a[...,3:]/255
class Estado:   # tudo o que so depende das falas ativas
    def __init__(s,m,it):
        c,A=texto(it);mf=m.astype(np.float32)
        al=np.maximum(np.minimum(cv2.GaussianBlur(mf,(0,0),.8),1),cv2.erode(m,np.ones((3,3),np.uint8)))[...,None];M=1-(1-al)*(1-A)
        y,x=np.where((M[...,0]>0)|(m>0));s.r=R=(slice(max(0,y.min()-48)&~1,min(H,y.max()+49)),slice(max(0,x.min()-48)&~1,min(1920,x.max()+49)))
        s.vazio=not m[R].any();s.c=c[R];s.A=A[R];s.al=al[R];s.M=M[R];s.anel=(cv2.dilate(m,np.ones((21,21),np.uint8))>0)[R]&(m==0)[R];s.usa=s.M[...,0]>.02
        s.fora=cv2.dilate((M[...,0]>0).astype(np.uint8),np.ones((17,17),np.uint8))[R]==0
        a8=(M[...,0]*255+.5).astype(np.uint8);ac=cv2.resize(a8,(960,H//2),interpolation=cv2.INTER_AREA).tobytes();s.mas=a8.tobytes()+ac+ac
    def faz(s,f,u):   # f,u ja recortados -> pixel da tampa, imagem final
        f=f.astype(np.float32);w=(s.anel&(np.abs(f-u).max(-1)<40)).astype(np.float32);h,l=w.shape;q=(l//4,h//4)
        pq=lambda z:cv2.resize(cv2.GaussianBlur(cv2.resize(z,q,interpolation=cv2.INTER_AREA),(0,0),3.5),(l,h),interpolation=cv2.INTER_LINEAR)
        u=u+pq((f-u)*w[...,None])/(pq(w)+1e-3)[...,None];al,A=s.al,s.A
        fim=(f*(1-al)+u*al)*(1-A)+s.c;O=np.where(s.usa[...,None],(u*al*(1-A)+s.c)/np.maximum(s.M,.02),fim)
        O[s.fora]=128;return O.clip(0,255),fim.clip(0,255)
def quadros_tipo(n):
    f=D+f'anim_{n:03d}.usm';t=[]
    with open(f,'rb') as h:
        for a,s in chunks(f):h.seek(a);t.append(h.read(4)==b'\0\0\1\xb3')
    return [i for i,x in enumerate(t) if x]+[len(t)]
def demux1(n,o):
    f=D+f'anim_{n:03d}.usm'
    with open(f,'rb') as h,open(o,'wb') as g:
        for a,s in chunks(f):h.seek(a);g.write(h.read(s))
if __name__=='__main__':
    n=NUM[0]=int(sys.argv[1]);t0=time.time();S=segs(n);os.makedirs('video/tampa',exist_ok=True);P=f'video/tampa/{n:03d}';b0=P+'.bin';demux1(n,b0)
    I=quadros_tipo(n);B=[(a,b) for a,b in zip(I,I[1:]) if any(x<b and y>=a for x,y,_,_ in S)]
    nq=I[-1];at=[[k for k,s in enumerate(S) if s[0]<=i<=s[1]] for i in range(nq)]
    qs=set()   # amostras de cada fala
    am={k:[] for k in range(len(S))}
    for k,s in enumerate(S):
        L=np.unique(np.linspace(s[0],s[1],min(20,s[1]-s[0]+1)).round().astype(int));qs.update((int(i),k) for i in L)
    por={}
    for i,k in qs:por.setdefault(i,[]).append(k)
    fimq={k:s[1] for k,s in enumerate(S)};M={}
    A=cv2.VideoCapture(b0);J=cv2.VideoCapture(f'video/jp/{n:03d}.mp4');i=0
    while i<nq:
        if not(A.grab() and J.grab()):break
        if i in por:
            f=A.retrieve()[1][Y0:Y1].copy();u=sobe(J.retrieve()[1])
            for k in por[i]:am[k].append((f,u))
        for k in [k for k in am if am[k] and fimq[k]<=i]:M[k]=mascara(am.pop(k),S[k][2]);n==16 and k<2 and [z.__setitem__(slice(130,None) if k==0 else slice(0,130),0) for z in M[k]]
        i+=1
    A.release();J.release()
    # presenca da fala inglesa quadro a quadro: miolo branco e contorno preto onde o quadro limpo (Vita) nao tem
    V={k:{} for k in range(len(S))};alvo={};CX={}
    for k,s in enumerate(S):
        for i in range(max(0,s[0]-40),min(nq,s[1]+41)):alvo.setdefault(i,[]).append(k)
        y,x=np.where(M[k][1]|M[k][2]);CX[k]=(slice(y.min(),y.max()+1),slice(x.min(),x.max()+1)) if len(y) else None
        if CX[k] is None:print(n,'SEM MIOLO',s)
    A=cv2.VideoCapture(b0);J=cv2.VideoCapture(f'video/jp/{n:03d}.mp4');i=0
    while A.grab() and J.grab():
        if i in alvo:
            f=A.retrieve()[1][Y0:Y1];u=cv2.resize(J.retrieve()[1][2+Y0//2:2+Y0//2+H//2],(1920,H),interpolation=cv2.INTER_LINEAR)
            for k in alvo[i]:
                if CX[k] is None:continue
                q=CX[k];d=f[q].astype(np.int16)-u[q];am_=S[k][2]=='A'
                da=(d[...,1:].min(-1) if am_ else d.min(-1));cl=M[k][1][q]&(u[q][...,1:].min(-1)<185);es=M[k][2][q]&(u[q].max(-1)>75)
                V[k][i]=(int((da[cl]>22).sum())+int((d.max(-1)[es]<-22).sum()))/max(1,int(cl.sum())+int(es.sum()))
        i+=1
    A.release();J.release();N=[]
    for k,(x,y,c,ls) in enumerate(S):
        v=V[k]
        if not v:N.append((x,y,c,ls));continue
        ref=np.percentile([v[i] for i in range(x,y+1) if i in v],60);lim=max(.25,.5*ref);tem=lambda i:v.get(i,0)>lim
        fura=[i for i in range(x+1,y) if not tem(i)];a=b=max(range(x,y+1),key=lambda i:(v.get(i,0),-abs(i-(x+y)//2)))
        while tem(a-1):a-=1
        while tem(b+1):b+=1
        a,b=min(a,x),max(b,y)   # nunca encurtar o tempo medido antes
        an=[s[1] for j,s in enumerate(S) if j!=k and s[2]==c and s[1]<x];pr=[s[0] for j,s in enumerate(S) if j!=k and s[2]==c and s[0]>y]
        a=max(a,max(an,default=-9)-1);b=min(b,min(pr,default=9**9)+1)
        if (a,b)!=(x,y) or ref<.6:print(n,'limite',(x,y),'->',(a,b),'forca %.2f'%ref,'BURACO' if fura else '',ls[0][:30],flush=True)
        N.append((a,b,c,ls))
    # apagar=toda fala presente; escrever=so uma branca e uma amarela por quadro (a mais nova)
    S=N;apaga=[[k for k,s in enumerate(S) if s[0]<=i<=s[1]] for i in range(nq)];at=[]
    for w in apaga:
        z=[]
        for c in 'CBA':
            kk=[k for k in w if S[k][2]==c]
            if kk:z.append(max(kk,key=lambda k:S[k][0]))
        at.append(sorted(z))
    B=[(a,b) for a,b in zip(I,I[1:]) if any(x<b and y>=a for x,y,_,_ in S)]
    def sai(nome,x):return subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'1920x{H}','-r','24000/1001','-i','-','-an',*x.split(),nome],stdin=subprocess.PIPE)
    PC=sai(P+'_cor.mkv','-c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -threads 3');PM=sai(P+'_mas.mkv','-c:v libx264 -preset medium -qp 0 -g 600 -pix_fmt yuv420p -threads 1')
    dentro=set(i for a,b in B for i in range(a,b));vz=np.full((H*3//2,1920),128,np.uint8).tobytes();v0=np.zeros((H*3//2,1920),np.uint8).tobytes()
    A=cv2.VideoCapture(b0);J=cv2.VideoCapture(f'video/jp/{n:03d}.mp4');L=[];mm=None
    meio={(s[0]+s[1])//2:k for k,s in enumerate(S)};am2=[]
    for i in range(nq):
        A.grab();J.grab()
        if i not in dentro:continue
        if not at[i]:PC.stdin.write(vz);PM.stdin.write(v0);continue
        ch=(tuple(at[i]),tuple(apaga[i]))
        if mm is None or mm[0]!=ch:mm=(ch,Estado(np.maximum.reduce([M[k][0] for k in ch[1]]),tuple((S[k][2],S[k][3]) for k in ch[0])))
        E=mm[1];f=A.retrieve()[1][Y0:Y1];u=sobe(J.retrieve()[1]);O,fim=E.faz(f[E.r],u[E.r])
        X=np.full((H,1920,3),128,np.uint8);X[E.r]=(O+.5).astype(np.uint8)
        PM.stdin.write(E.mas);PC.stdin.write(cv2.cvtColor(X,cv2.COLOR_BGR2YUV_I420).tobytes())
        if i in meio:
            g=f.copy();g[E.r]=(fim+.5).clip(0,255).astype(np.uint8)
            r=np.vstack([f[96:],g[96:]]);r=cv2.resize(r[:,120:1800],(840,H-96),interpolation=cv2.INTER_AREA);cv2.putText(r,f'{n}:{i}',(3,14),0,.5,(0,255,0),1);am2.append(r)
    for p in(PC,PM):p.stdin.close();p.wait()
    A.release();os.remove(b0);open(P+'.txt','w').write('\n'.join(f'{a} {b}' for a,b in B))
    for z in range(0,len(am2),32):
        g=am2[z:z+32];g+=[am2[0]*0]*(len(g)%2);cv2.imwrite(f'{P}_v{z//32:02d}.jpg',np.vstack([np.hstack(g[q:q+2]) for q in range(0,len(g),2)]),[1,86])
    print(n,'blocos',len(B),'de',len(I)-1,'quadros',len(dentro),'MB',round(os.path.getsize(P+'_cor.mkv')/1e6,2),round(os.path.getsize(P+'_mas.mkv')/1e6,2),'s',round(time.time()-t0),flush=True)
