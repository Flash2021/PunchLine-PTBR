"""video_confere.py <n> <usm novo> [quadros,...]: blocos iguais ao original = mesmos bytes; blocos novos = PSNR do topo (fora da legenda).
O ffmpeg trava em 'precisao 3' ao ver TMPGEXS (o jogo le o campo IDCPREC); por isso os blocos novos sao lidos a parte, sem o b2."""
import sys,os,cv2,numpy as np;sys.path.insert(0,'ferramentas')
from usm_troca import quadros
import usm_quadros as U
n=int(sys.argv[1]);am=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [];V=f'saida_teste/video/k{n:03d}_'
def demux(f,o):
    a,b=os.path.split(f);s=U.D;U.D=a+'/';U.demux(n,o);U.D=s
demux(U.D+f'anim_{n:03d}.usm',V+'o');demux(sys.argv[2],V+'n')
O=[b for b,_ in quadros(open(V+'o','rb').read())];N=[b for b,_ in quadros(open(V+'n','rb').read())]
assert len(O)==len(N);ini=[i for i,b in enumerate(O) if b[:4]==b'\0\0\1\xb3']+[len(O)];mud=[]
with open(V+'t','wb') as h:
    for a,b in zip(ini,ini[1:]):
        if all(x.rstrip(b'\0')==y.rstrip(b'\0') for x,y in zip(O[a:b],N[a:b])):continue
        mud+=range(a,b);q=N[a];p=q.find(b'\0\0\1\xb2');g=q.find(b'\0\0\1\xb8');h.write((q[:p] if p>0 else q[:g])+q[g:]+b''.join(N[a+1:b]))
import subprocess,glob
FF=glob.glob('instalador/motor/ffmpeg*.exe')[0]
e=subprocess.run([FF,'-v','warning','-threads','1','-f','mpegvideo','-i',V+'t','-f','null','-'],capture_output=True,text=True).stderr
print(n,'avisos do decodificador',len(e.splitlines()),e[:160].replace('\n',' '))
A=cv2.VideoCapture(V+'t');B=cv2.VideoCapture(V+'o');MK=cv2.VideoCapture(f'video/tampa/{n:03d}_mas.mkv');ms=set(mud);K9=np.ones((9,9),np.uint8);ps=[];fx=[];mc=[];L=[];i=0
while 1:
    s=B.grab()
    if not s:break
    if i in ms:
        r,a=A.read();_,b=B.retrieve();assert r,i;_,m=MK.read()
        d=cv2.absdiff(a,b);d[760:1064][cv2.dilate(m[...,1],K9)>20]=0
        ps.append(-10*np.log10(cv2.norm(d,cv2.NORM_L2SQR)/d.size/65025+1e-9))
        bl=cv2.resize(d,(240,135),interpolation=cv2.INTER_AREA).max(-1);k=np.unravel_index(bl.argmax(),bl.shape);mc.append((float(bl[k]),i,int(k[1]*8),int(k[0]*8)))
        if i in am:L.append(np.hstack([b[640:1080,300:1620],a[640:1080,300:1620]]))
    i+=1
print(n,'quadros',i,'trocados',len(mud),'sobra',A.grab(),'| PSNR quadro inteiro fora das letras min/5%/med',*[round(float(x),1) for x in(min(ps),np.percentile(ps,5),np.median(ps))],'| maiores manchas (dif,quadro,x,y)',[(round(z[0]),*z[1:]) for z in sorted(mc)[::-1][:4]],'quadros com mancha>25:',sum(z[0]>25 for z in mc))
if L:cv2.imwrite(f'saida_teste/video/final_{n:03d}.jpg',np.vstack(L))
A.release();B.release();MK.release();[os.remove(V+x) for x in 'ont']
