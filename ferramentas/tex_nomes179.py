"""pcl2dimage179: nomes na ordem japonesa (Iji Meiko / Hikiotani Ito), trocando de lugar as próprias palavras da imagem."""
import sys,numpy as np;sys.path.insert(0,'ferramentas')
from PIL import Image
import txp
S='extraido/steam/_data/image/pcl2dimage179.txp';D='saida/_data/image/pcl2dimage179.txp'
_,o=txp.abre(S);t=txp.texturas(o)[0];A=np.asarray(txp.imagem(o,t).convert('RGBA')).copy();O=A.copy()
import cv2
L=(O[...,:3].min(-1)>60).astype(np.uint8);L[:, 400:]=0;L[340:]=0
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
M=cv2.dilate(L,el(5));F=cv2.inpaint(O[:360,:420,:3].copy(),cv2.dilate(L,el(7))[:360,:420],5,cv2.INPAINT_TELEA)
A[:360,:420,:3]=F
for y0,y1,m in((85,165,253),(255,325,176)):   # m = coluna que separa as palavras
    X=[np.where(L[y0:y1,a:b].any(0))[0] for a,b in((0,m),(m,400))];e0,e1=X[0][0],X[0][-1]+1;d0,d1=m+X[1][0],m+X[1][-1]+1;vao=d0-e1
    for a,b,x in((d0,d1,e0),(e0,e1,e0+d1-d0+vao)):
        k=M[y0:y1,a-6:b+6].astype(bool)
        c=np.zeros_like(M[y0:y1]);c[:,a-6:b+6]=1
        A[y0:y1,x-6:x+b-a+6,:3][k]=O[y0:y1,a-6:b+6,:3][k]
txp.troca(S,D,{t['nome']:Image.fromarray(A)})
_,o=txp.abre(D);Image.fromarray(np.asarray(txp.imagem(o,txp.texturas(o)[0]).convert('RGB'))[80:330,90:410]).resize((1280,1000)).save('saida_teste/pv/z179.png')
