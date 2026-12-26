"""fundo_limpo.py <img.txp ...|todas> [--grava]: onde o ingles foi apagado (fora das letras PT) poe a arte limpa da versao japonesa
(960x544, paleta), com a cor acertada pela imagem da Steam. Le saida_teste/base (copia de saida antes do conserto)."""
import os,sys,struct,cv2,numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0,'ferramentas');import txp;from l7c import L7C
cv2.setNumThreads(2)
def vita(n):
    o=open('originais_vita/_data/image/'+n,'rb').read()   # arte da versão PS Vita (data_release.l7c), guardada no repositório
    if o[0]==0x18:o=o[4:]
    elif o[:4]!=b'VTXP':
        os.makedirs('saida_teste/vita',exist_ok=True);f=f'saida_teste/vita/{n}';open(f,'wb').write(o);o=bytes(txp.abre(f)[1])
    hv=(len(o)-1152)//960;assert hv in(544,1088),('outro formato',n,len(o));d=np.frombuffer(o[128:128+1024+960*hv],np.uint8)
    return d[:1024].reshape(256,4)[:,:3][d[1024:].reshape(hv,960)].astype(np.float32)
def faz(n):
    try:
        _,oa=txp.abre('extraido/steam/_data/image/'+n);t=txp.texturas(oa)[0];_,ob=txp.abre('saida_teste/base/'+n)
        A=np.asarray(txp.imagem(oa,t).convert('RGB')).astype(np.float32);Bi=np.asarray(txp.imagem(ob,t).convert('RGBA')).copy();B=Bi[...,:3].astype(np.float32);H,W=A.shape[:2]
        v=vita(n);mud=np.abs(A-B).max(-1)>3;longe=~ndimage.binary_dilation(mud,iterations=12);best=None
        for h in(1080,1088):
            for dy in(0,-4,-8):
                M=np.float32([[W/960,0,W/1920],[0,h*H/1080/v.shape[0],dy*H/1080+.5]]);u=cv2.warpAffine(v,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
                X=u[longe][::37];Y=A[longe][::37];c=[np.polyfit(X[:,k],Y[:,k],1) for k in range(3)];w=np.stack([u[...,k]*c[k][0]+c[k][1] for k in range(3)],-1);e=float(np.median(np.abs(w-A).max(-1)[longe]))
                if best is None or e<best[0]:best=(e,w,h,dy,[round(float(x[0]),2) for x in c])
        e,u,h,dy,g=best
        # letras PT: brancas novas + contorno preto que as cerca
        ys,xs=np.where(mud);y0,y1,x0,x1=max(0,ys.min()-30),min(H,ys.max()+30),max(0,xs.min()-30),min(W,xs.max()+30)
        claro=(B.min(-1)>150)&(np.abs(B-u).max(-1)>40)&mud
        lab,k=ndimage.label(B.min(-1)>110);ids=np.unique(lab[(B.min(-1)>215)&(np.abs(B-u).max(-1)>40)&ndimage.binary_dilation(mud,iterations=2)]);ids=ids[ids>0];tam=ndimage.sum(np.ones_like(lab),lab,ids);br=np.isin(lab,ids[tam<9000])
        pr=(B.max(-1)<60);hs=[o[0].stop-o[0].start for o in ndimage.find_objects(ndimage.label(br)[0])];alt=np.median([x for x in hs if x>8]) if hs else 30
        r=max(3,int(round(alt*.2)));de=ndimage.distance_transform_edt(~br);cl=u.max(-1)>75;fr=[float((B.max(-1)<45)[(de>k-.5)&(de<=k+.5)&cl].mean()) for k in range(1,12)]
        R0=max([k+1 for k,f in enumerate(fr) if f>.6] or [r]);cont=de<=R0+1.0;aa=(de>R0-.5)&(de<=R0+2.2)
        pt=br|cont
        # ingles: diferente da arte limpa na faixa mexida (branco ou preto de contorno), ou pixel que eu tinha mexido
        dif=np.abs(A-u).max(-1);en=np.zeros((H,W),bool);en[y0:y1,x0:x1]=True
        wA=(A.min(-1)>120)&(dif>45)&en;eng=ndimage.binary_dilation(wA&ndimage.binary_dilation(A.max(-1)<50,iterations=5),iterations=r+2)
        troca=(ndimage.binary_dilation(mud,iterations=1)|eng)&en&~pt
        ok=longe&~eng;p=cv2.GaussianBlur(ok.astype(np.float32),(0,0),14)+1e-3;u2=u+cv2.GaussianBlur((A-u)*ok[...,None],(0,0),14)/p[...,None]*np.clip(p*4,0,1)[...,None]
        s=cv2.GaussianBlur(troca.astype(np.float32),(0,0),.8);s=np.where(pt,0,np.maximum(s,troca))[...,None]
        cob=np.clip(R0+.9-de,0,1)[...,None];anel=((de>R0-.3)&(de<=R0+1.0)&ndimage.binary_dilation(mud,iterations=1))[...,None]
        B=np.where(anel,u2*(1-cob),B);R=np.clip(B*(1-s)+u2*s+.5,0,255).astype(np.uint8);Bi[...,:3]=R
        print(n,'dif mediana %.1f'%e,(h,dy),'ganho',g,'altura',alt,'contorno',R0,[round(f,2) for f in fr[:9]],'trocados',int(troca.sum()),flush=True)
        if '--grava' in sys.argv:txp.troca('extraido/steam/_data/image/'+n,'saida/_data/image/'+n,{t['nome']:Image.fromarray(Bi)})
        q=[x[y0:y1,x0:x1,::-1].astype(np.uint8) for x in(B,R)];q=np.vstack(q) if (x1-x0)>2.2*(y1-y0) else np.hstack(q);s=min(1900/q.shape[1],1);cv2.imwrite(f'video/fl_{n[:-4]}.png',cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
    except Exception as x:print('ERRO',n,repr(x),flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as p:list(p.map(faz,[a for a in sys.argv[1:] if a[0]!='-']))
