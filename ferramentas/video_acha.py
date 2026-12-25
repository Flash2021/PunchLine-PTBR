"""video_acha.py <n>: acha cada legenda queimada comparando Steam x Vita, linha 1 e linha 2 em separado.
grava video/leg/NNN.tsv (linha, ini, fim, x0, x1, pixels, amarelo) e folhas FNNN_k.jpg para ler."""
import sys,cv2,numpy as np,os,time
cv2.setNumThreads(1);sys.path.insert(0,'ferramentas')
from usm_quadros import demux
n=int(sys.argv[1]);t0=time.time();b0=f'video/leg/en{n:03d}.bin';demux(n,b0)
A=cv2.VideoCapture(b0);B=cv2.VideoCapture(f'video/jp/{n:03d}.mp4');K=np.ones((5,5),np.uint8)
Y=840;FA=[(0,58),(60,112)]   # linhas em meia resolucao a partir de y=840/2=420
seg=[[],[]];cur=[None,None];i=0;falta=0;des=[]
def fecha(z):
    c=cur[z];cur[z]=None
    if c and c['f']-c['i']>=3:seg[z].append(c)
while 1:
    r,a=A.read()
    if not r:break
    s,b=B.read()
    if not s:falta+=1;i+=1;fecha(0);fecha(1);continue
    h=cv2.resize(a[Y:1064],(960,112),interpolation=cv2.INTER_AREA).astype(np.int16);j=b[422:534].astype(np.int16)
    if i%48==0:des.append(float(np.abs(cv2.resize(a[:760],(480,190),interpolation=cv2.INTER_AREA).astype(int)-cv2.resize(b[2:382],(480,190),interpolation=cv2.INTER_AREA)).mean()))
    d=np.abs(h-j).max(-1);g=h[...,1];v=h[...,2];z=h[...,0];cl=(g>175)&(v>175)&((z>175)|(z<120))
    es=(h.max(-1)<120)&(j.max(-1)>h.max(-1)+55);C=(cl&(d>55))|(es&(cv2.dilate(cl.astype(np.uint8),K)>0))
    for q,(y0,y1) in enumerate(FA):
        c=C[y0:y1];k=int(c.sum());u=cur[q]
        if k<45:
            if u and i-u['f']>1:fecha(q)
            continue
        if u:
            ref=u['m']/u['k']>.5;t=int((c&ref).sum())
            if not(t>.55*max(1,ref.sum()) and t>.35*k):
                fecha(q);u=None
        if not u:u=cur[q]=dict(i=i,f=i,m=np.zeros((y1-y0,960),np.float32),k=0,im=[],am=0)
        u['m']+=c;u['k']+=1;u['f']=i;u['am']+=int((cl[y0:y1]&(z[y0:y1]<120)&(d[y0:y1]>55)).sum()>k*.25)
        if u['k'] in(1,5,14,40):u['im']=h.astype(np.uint8)
    i+=1
fecha(0);fecha(1);T=[];o=open(f'video/leg/{n:03d}.tsv','w',encoding='utf-8')
for q in(0,1):
    J=[]
    for s in seg[q]:
        s['r']=s['m']/s['k']>.5
        if J and s['i']-J[-1]['f']<=4:
            p=J[-1];x=(p['r']&s['r']).sum()
            if x>50 and x>.6*min(p['r'].sum(),s['r'].sum()):p['f']=s['f'];p['r']|=s['r'];p['k']+=s['k'];p['am']+=s['am'];continue
        J.append(s)
    seg[q]=J
for s in sorted([dict(s,q=q) for q in(0,1) for s in seg[q]],key=lambda s:(s['i'],s['q'])):
    y,x=np.where(s['r'])
    if len(y)<45:continue
    o.write('\t'.join(map(str,[s['q']+1,s['i'],s['f'],int(x.min()),int(x.max()),len(y),int(s['am']>s['k']/2)]))+'\n')
    t=s['im'][:58] if s['q']==0 else s['im'][54:112];t=t.copy();cv2.putText(t,f"{s['q']+1}:{s['i']}-{s['f']}",(2,13),0,.45,(0,255,0),1);T.append(t)
o.close();W=52
for k in range(0,len(T),W):
    g=T[k:k+W];g+=[np.zeros((58,960,3),np.uint8)]*(len(g)%2);cv2.imwrite(f'video/leg/F{n:03d}_{k//W}.jpg',np.vstack([np.hstack(g[q:q+2]) for q in range(0,len(g),2)]),[1,88])
A.release();os.remove(b0);print(n,'quadros',i,'sem par',falta,'legendas',len(T),'dif med/max',round(float(np.median(des)),1),round(max(des),1),'s',round(time.time()-t0),flush=True)
