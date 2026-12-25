"""video_resto.py <n> <usm novo>: em TODOS os quadros, mede letra branca/amarela de contorno preto que a Vita nao tem (ingles) e ve se continua igual no video novo."""
import sys,os,cv2,numpy as np;sys.path.insert(0,'ferramentas');cv2.setNumThreads(2)
from usm_troca import quadros
import usm_quadros as U
n=int(sys.argv[1]);V=f'saida_teste/video/r{n:03d}_'
def demux(f,o):
    a,b=os.path.split(f);s=U.D;U.D=a+'/';U.demux(n,o);U.D=s
demux(U.D+f'anim_{n:03d}.usm',V+'o');demux(sys.argv[2],V+'n')
O=[b for b,_ in quadros(open(V+'o','rb').read())];N=[b for b,_ in quadros(open(V+'n','rb').read())];ini=[i for i,b in enumerate(O) if b[:4]==b'\0\0\1\xb3']+[len(O)];ms=set()
with open(V+'t','wb') as h:
    for a,b in zip(ini,ini[1:]):
        if all(x.rstrip(b'\0')==y.rstrip(b'\0') for x,y in zip(O[a:b],N[a:b])):continue
        ms.update(range(a,b));q=N[a];p=q.find(b'\0\0\1\xb2');g=q.find(b'\0\0\1\xb8');h.write((q[:p] if p>0 else q[:g])+q[g:]+b''.join(N[a+1:b]))
del O,N
A=cv2.VideoCapture(V+'t');B=cv2.VideoCapture(V+'o');J=cv2.VideoCapture(f'video/jp/{n:03d}.mp4');i=0;R=[];K=np.ones((5,5),np.uint8)
z=lambda f:cv2.resize(f[760:1064],(960,152),interpolation=cv2.INTER_AREA).astype(np.int16)
while B.grab() and J.grab():
    b=z(B.retrieve()[1]);a=z(A.read()[1]) if i in ms else b;u=J.retrieve()[1][382:534].astype(np.int16)
    d=b-u;w=(d[...,1:].min(-1)>45)&(b[...,1:].min(-1)>185);k=(d.max(-1)<-35)&(b.max(-1)<90)
    e=(w&(cv2.dilate(k.astype(np.uint8),K)>0))|(k&(cv2.dilate(w.astype(np.uint8),K)>0));ne=int(e.sum())
    if ne>60:
        s=int((e&(np.abs(a-b).max(-1)<14)).sum());R.append((i,ne,s/ne,i in ms))
    i+=1
A.release();B.release();J.release();[os.remove(V+x) for x in 'ont']
ruim=[r for r in R if r[2]>.62];g=[]
for r in ruim:
    if g and r[0]-g[-1][1]<=3:g[-1][1]=r[0];g[-1][2]=max(g[-1][2],r[1])
    else:g.append([r[0],r[0],r[1],r[3]])
print(n,'quadros',i,'com letra inglesa',len(R),'| suspeitos (ini,fim,pixels,bloco novo):',g,flush=True)
