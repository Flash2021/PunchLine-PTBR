"""usm_ver.py: lista os canais de cada video .usm (@SFV video, @SFA audio, @SBT legenda)."""
import struct,glob,os,collections,sys
for f in sorted(glob.glob(r"C:/Program Files (x86)/Steam/steamapps/common/PunchLine/app/_data/movie/*.usm")):
    c=collections.Counter(); sub=[]; n=os.path.getsize(f); names=[]
    with open(f,'rb') as h:
        p=0
        while p+32<=n:
            h.seek(p); b=h.read(32); m,s=struct.unpack('>4sI',b[:8])
            if not (m.isalnum() or m[:1]==b'@'): c['?']+=1;break
            off=struct.unpack('>H',b[8:10])[0]; ch=b[12]; t=b[15]&3
            c[(m.decode('latin1'),ch,t)]+=1
            if m==b'@SBT' and t==0: sub.append((p,s))
            if m==b'CRID': names=[x.decode('latin1') for x in h.read(s-24).split(b'\0') if len(x)>4]
            p+=8+s
        t=''
        if sub:
            h.seek(sub[0][0]+8); t=h.read(sub[0][1])[24:140]
    print(os.path.basename(f),{k:v for k,v in c.items() if k=='?' or k[2]==0}, len(sub), t, names[-6:] if f.endswith('003.usm') else '')
