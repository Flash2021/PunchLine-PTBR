"""video_enc.py <num> <mkv sem perda> <prefixo> <q,q,...>: grava em MPEG-1 com os blocos (GOP) nos mesmos pontos do original."""
import sys,glob,subprocess
sys.path.insert(0,'ferramentas');from usm_troca import chunks,D
n=int(sys.argv[1]);f=D+f'anim_{n:03d}.usm';C=chunks(f);h=open(f,'rb');I=[]
for i,(a,t) in enumerate(C):
    h.seek(a);d=h.read(min(t,400));k=d.find(b'\0\0\1\0')
    if (d[k+5]>>3)&7==1:I.append(i)
print('blocos',len(I),sorted(set(y-x for x,y in zip(I,I[1:]))))
ff=glob.glob('instalador/motor/ffmpeg*.exe')[0]
ZZ=[0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63]
def tabelas(b):   # le as duas tabelas do cabecalho b3 (ordem zigue-zague -> natural)
    v=int.from_bytes(b[:140],'big');n=140*8;r=[];p=94
    for _ in range(2):
        f=(v>>(n-p-1))&1;p+=1
        if not f:r.append(None);continue
        m=[0]*64
        for z in ZZ:m[z]=(v>>(n-p-8))&255;p+=8
        r.append(m)
    return r
h.seek(C[0][0]);TI,TP=tabelas(h.read(140));print('tabela intra',TI[:8],'inter',TP[:8])
tab=['-intra_matrix',','.join(map(str,TI)),'-inter_matrix',','.join(map(str,TP))]
tk=','.join(f'{max(0,(i-.4)*1001/24000):.5f}' for i in I)
c=[ff,'-v','error','-y','-i',sys.argv[2]]
for q in sys.argv[4].split(','):c+=f'-map 0:v -c:v mpeg1video -g 300 -bf 2 -flags +cgop -sc_threshold 1000000000 -force_key_frames {tk} -an -f mpeg1video -qscale:v {q}'.split()+tab+[f'{sys.argv[3]}{q}.m1v']
subprocess.run(c,check=True)
