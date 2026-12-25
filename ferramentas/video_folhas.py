import cv2,glob,sys,numpy as np
T=[]
for f in sorted(glob.glob('video/tampa/*_v*.jpg')):
    if any(f.replace('\\','/').split('/')[-1].startswith(x) for x in sys.argv[1:]):continue
    a=cv2.imread(f)
    for y in range(0,a.shape[0],208):
        for x in(0,840):
            c=a[y:y+208,x:x+840]
            if c.max()>40 or c[:14,:80,1].max()>200:T.append(cv2.resize(c,(420,104),interpolation=cv2.INTER_AREA))
print(len(T))
for k in range(0,len(T),88):
    g=T[k:k+88];g+=[g[0]*0]*(-len(g)%4);cv2.imwrite(f'video/ler/T{k//88:02d}.jpg',np.vstack([np.hstack(g[i:i+4]) for i in range(0,len(g),4)]),[1,88])
