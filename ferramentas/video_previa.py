"""video_previa.py <pasta com anim_NNN.usm novos> <pasta com os originais> <pasta saida> NNN:ini:fim ... : gera .mp4 curtos (3 s antes e depois)
de cada fala, do jeito que o jogo mostra. O ffmpeg erra a precisão dos blocos novos quando vê o campo b2/TMPGEXS dos originais (e guarda isso
de um bloco para o outro); por isso lê duas vezes: o vídeo novo sem nenhum b2 (certo nos blocos novos) e o original intacto (certo nos outros),
e junta quadro a quadro. Som: japonês (video/som/NNN.wav)."""
import sys,os,subprocess,cv2;sys.path.insert(0,'ferramentas')
from usm_troca import quadros
import usm_quadros as U
FF=os.path.abspath('instalador/motor/ffmpeg.exe');ent,org,sai=sys.argv[1:4];os.makedirs(sai,exist_ok=True);FPS=24000/1001
def dem(d,n,t):
    s=U.D;U.D=d.rstrip('/\\')+'/';U.demux(n,t);U.D=s;Q=[b for b,_ in quadros(open(t,'rb').read())];os.remove(t);return Q
def sem_b2(q):
    if q[:4]==b'\0\0\1\xb3':
        p=q.find(b'\0\0\1\xb2');g=q.find(b'\0\0\1\xb8')
        if 0<p<g:return q[:p]+q[g:]
    return q
cache={}
for a in sys.argv[4:]:
    n,i0,i1=map(int,a.split(':'))
    if n not in cache:
        Q=dem(ent,n,'pv.raw');O=dem(org,n,'pv.raw');assert len(Q)==len(O)
        ini=[i for i,b in enumerate(Q) if b[:4]==b'\0\0\1\xb3']+[len(Q)];novo=[False]*len(Q)
        for x,y in zip(ini,ini[1:]):
            if not all(p.rstrip(b'\0')==q.rstrip(b'\0') for p,q in zip(O[x:y],Q[x:y])):novo[x:y]=[True]*(y-x)
        tn=os.path.join(sai,f'_{n:03d}_n.m1v');to=os.path.join(sai,f'_{n:03d}_o.m1v')
        open(tn,'wb').write(b''.join(sem_b2(q) for q in Q));open(to,'wb').write(b''.join(O))
        cache[n]=(tn,to,novo)
    tn,to,novo=cache[n];f0=max(0,i0-int(3*FPS));f1=min(len(novo),i1+int(3*FPS))
    A=cv2.VideoCapture(tn);B=cv2.VideoCapture(to);av=os.path.join(sai,'_tmp.avi');w=None
    for i in range(f1):
        a,x=A.read();b,y=B.read()
        if not(a and b):break
        if i<f0:continue
        im=x if novo[i] else y;im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)
        if w is None:w=cv2.VideoWriter(av,cv2.VideoWriter_fourcc(*'MJPG'),FPS,(1280,720))
        w.write(im)
    w.release();A.release();B.release();t=int(i0/FPS);o=os.path.join(sai,f'video{n:03d}_{t//60}m{t%60:02d}s.mp4')
    subprocess.run([FF,'-v','error','-y','-i',av,'-ss',f'{f0/FPS:.3f}','-i',f'video/som/{n:03d}.wav','-map','0:v','-map','1:a','-shortest',
                    '-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',o],check=True);os.remove(av);print(o)
for tn,to,_ in cache.values():os.remove(tn);os.remove(to)
