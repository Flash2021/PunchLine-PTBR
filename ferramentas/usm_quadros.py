"""usm_quadros.py <num> <passo s> [max MB]: folha com quadros do video anim_NNN (le so o canal de video)."""
import struct,sys,cv2,os,numpy as np
D=r"C:/Program Files (x86)/Steam/steamapps/common/PunchLine/app/_data/movie/"
def demux(num,out,mx=1e12):
    f=D+f"anim_{num:03d}.usm";n=os.path.getsize(f)
    with open(f,'rb') as h,open(out,'wb') as o:
        p=0
        while p+32<=n and p<mx:
            h.seek(p);b=h.read(32);m,s=struct.unpack('>4sI',b[:8])
            if m==b'@SFV' and b[15]&3==0:
                off=b[9];pad=struct.unpack('>H',b[10:12])[0];h.seek(p+8+off);o.write(h.read(s-off-pad))
            p+=8+s
if __name__=='__main__':
    num=int(sys.argv[1]);st=float(sys.argv[2]);mx=float(sys.argv[3])*1e6 if len(sys.argv)>3 else 1e12
    t=f"saida_teste/video/v{num:03d}.bin";demux(num,t,mx)
    print(num,open(t,'rb').read(16).hex())
    c=cv2.VideoCapture(t);fps=c.get(5) or 30;print(c.isOpened(),fps,c.get(3),c.get(4));k=max(1,round(st*24));q=[];i=0
    while c.grab():
        if i%k==0:
            r,a=c.retrieve()
            if r:q.append(cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA))
        i+=1
    c.release();os.remove(t);print('quadros',i,len(q))
    for z in range(0,len(q),24):
        g=q[z:z+24]+[np.zeros((270,480,3),np.uint8)]*(24-len(q[z:z+24]))
        cv2.imwrite(f"saida_teste/video/f{num:03d}_{z//24}.jpg",np.vstack([np.hstack(g[r*4:r*4+4]) for r in range(6)]),[1,85])
