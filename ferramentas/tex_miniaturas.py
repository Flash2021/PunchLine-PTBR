"""Miniaturas de ui_chapter.txp (rodar DEPOIS de tex_ui_resto/tex_cartoes/tex_letras):
chapter_001 = cartoes dos episodios (legenda vem do cartao grande ja traduzido, so nos pixels que mudaram);
chapter_002 = cenas de travessura ("Trick Start!"/"Trick Chain Start!" -> letras PT na mesma disposicao da tela)."""
import os,sys,io,contextlib,numpy as np,cv2
from PIL import Image
from scipy import ndimage
F=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(F);sys.path.insert(0,F)
import txp,tex_letras as TL
A2='_data/ui/ui_chapter.txp'
def tex(base,arq,i=0,nome=None):
    _,o=txp.abre(os.path.join(R,base,arq));T=txp.texturas(o);t=T[i] if nome is None else [t for t in T if t['nome']==nome][0]
    return np.asarray(txp.imagem(o,t).convert('RGBA')).copy()
def red(a,w,h):return cv2.resize(a.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
def cartoes(im,orig):
    o3=orig[...,:3].astype(np.float32);feitos=0
    for n in [k for k in range(109,130) if k!=125]:
        i=n-109;c,l=i//8,i%8;X,Y=c*464,l*272;cel=o3[Y:Y+272,X:X+464]
        en=tex('extraido/steam',f'_data/image/pcl2dimage{n}.txp')[...,:3];pt=tex('saida',f'_data/image/pcl2dimage{n}.txp')[...,:3];m=None
        for w in range(444,465,1):
            h=round(w*9/16)
            if h>272:continue
            r=cv2.matchTemplate(cel,red(en,w,h),cv2.TM_SQDIFF)/(w*h*3);_,_,(x,y),_=cv2.minMaxLoc(r);v=float(r[y,x])
            if m is None or v<m[0]:m=(v,w,h,x,y)
        v,w,h,x,y=m;d=(np.abs(en.astype(int)-pt).max(-1)>3).astype(np.float32);d=red(ndimage.binary_dilation(d>0,iterations=2),w,h)>0
        p=red(pt,w,h);alvo=im[Y+y:Y+y+h,X+x:X+x+w];alvo[d,:3]=np.clip(p[d]+.5,0,255);feitos+=1
        print('cartao',n,'erro %.1f'%v,(w,h,x,y),'pixels',int(d.sum()))
    return feitos
def camada(ks,pega,E,S0):
    """pinta as pecas (RGBA, caixa na tela centrada em 0) numa tela 1920x1080*E"""
    t=np.zeros((int(1080*E),int(1920*E),4),np.float32)
    for k in ks:
        q=pega(k)
        if q is None:continue
        a,(x0,x1,y0,y1)=q;M=np.float32([[ (x1-x0)*E/a.shape[1],0,(x0+960)*E],[0,(y1-y0)*E/a.shape[0],(y0+540)*E]])
        f=a.astype(np.float32)/255;f[...,:3]*=f[...,3:];g=cv2.warpAffine(f,M,(t.shape[1],t.shape[0]),flags=cv2.INTER_AREA if E<1 else cv2.INTER_LINEAR)
        t=t*(1-g[...,3:])+g
    return t
def travessuras(im,orig):
    with contextlib.redirect_stdout(io.StringIO()):D=TL.main()['ui_ita_start']
    S,img,nv=D['S'],D['img'],D['novos'];feitos=0;o3=orig[...,:3].astype(np.float32);usados=[]
    for an in(0,1):
        ks=[k for p in D['pal'] for k in p if S[k]['anim']==an]
        en=camada(ks,lambda k:(img[S[k]['uv'][1]:S[k]['uv'][3],S[k]['uv'][0]:S[k]['uv'][2]],S[k]['box']),1,S);pt=camada(ks,lambda k:nv.get(k),1,S)
        ys,xs=np.where(en[...,3]>.5);print('anim',an,'tela EN',xs.min(),xs.max(),ys.min(),ys.max());yy,xx=np.where(pt[...,3]>.5);print('        tela PT',xx.min(),xx.max(),yy.min(),yy.max())
        best=None
        for w in np.arange(312,325,1):
            h=round(w*9/16);e=red(en,w,h);b=e[...,:3]*255+255*(1-e[...,3:]);yy,xx=np.where(e[...,3]>.3);bx=(xx.min()-1,xx.max()+2,yy.min()-1,yy.max()+2)
            r=cv2.matchTemplate(o3[:, :1376],b[bx[2]:bx[3],bx[0]:bx[1]],cv2.TM_CCOEFF_NORMED);v=r.max()
            if best is None or v>best[0]:best=(v,w,h,bx,r)
        v,w,h,bx,r=best;print('  encaixe %.3f largura %d'%(v,w));pts=[];r=r.copy()
        while True:
            _,mx,_,(x,y)=cv2.minMaxLoc(r)
            if mx<.8:break
            pts.append((x,y,round(float(mx),3)));r[max(0,y-40):y+40,max(0,x-60):x+60]=-1
        e=red(en,w,h);p=red(pt,w,h)
        for x,y,mx in pts:
            X,Y=x-bx[0],y-bx[2];al=im[Y:Y+h,X:X+w];f=al[...,:3].astype(np.float32)
            f[ndimage.binary_dilation(e[...,3]>.01,iterations=1)]=255          # as letras ficam sobre a nuvem branca
            f=f*(1-p[...,3:])+p[...,:3]*255;al[...,:3]=np.clip(f+.5,0,255);feitos+=1
        print('  cenas',len(pts),pts)
    return feitos
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');T={}
    for nome,fn in(('chapter_001.tga',cartoes),('chapter_002.tga',travessuras)):
        o=tex('extraido/steam',A2,nome=nome);im=tex('saida' if '--de-saida' in sys.argv else 'saida',A2,nome=nome);print(nome,fn(im,o));T[nome]=Image.fromarray(im);T[nome].convert('RGB').save(f'video/m_{nome[:-4]}.png')
    if '--grava' in sys.argv:
        s=os.path.join(R,'saida',A2);txp.troca(s,s+'.novo',T);os.replace(s+'.novo',s);print('gravado')
