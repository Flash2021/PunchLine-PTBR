"""usm_troca.py <num> <saida.usm> <enc1.m1v> [enc2...]: regrava no .usm só os blocos (GOP fechado) que têm legenda.
Os enc vão do melhor para o mais comprimido; por bloco usa o primeiro em que todo quadro cabe no lugar do original (completa com zeros)."""
import sys,struct,os
sys.path.insert(0,'ferramentas');from usm_quadros import D
def quadros(d):
    """separa o fluxo em quadros; cabecalhos (b3/b8) ficam com o quadro seguinte. devolve [(bytes,tipo)]"""
    r=[];ini=0;p=0;viu=False
    while 1:
        p=d.find(b'\0\0\1',p)
        if p<0:break
        c=d[p+3]
        if c in(0xb3,0xb8,0,0xb7) and viu:r.append(d[ini:p]);ini=p;viu=False
        if c==0:viu=True
        p+=4
    if viu:r.append(d[ini:])
    out=[]
    for q in r:k=q.find(b'\0\0\1\0');out.append((q,(q[k+5]>>3)&7))
    return out
def chunks(f):
    n=os.path.getsize(f);r=[]
    with open(f,'rb') as h:
        p=0
        while p+32<=n:
            h.seek(p);b=h.read(32);m,s=struct.unpack('>4sI',b[:8])
            if m==b'@SFV' and b[15]&3==0:r.append((p+8+b[9],s-b[9]-struct.unpack('>H',b[10:12])[0]))
            p+=8+s
    return r
if __name__=='__main__':
    n=int(sys.argv[1]);f=D+f'anim_{n:03d}.usm';d=bytearray(open(f,'rb').read());C=chunks(f)
    O=[bytes(d[a:a+t]) for a,t in C];tip=[(q[q.find(b'\0\0\1\0')+5]>>3)&7 for q in O]
    E=[quadros(open(x,'rb').read()) for x in sys.argv[3:]]
    for e in E:print('quadros',len(e),'orig',len(O),'tipos iguais',[t for _,t in e]==tip)
    seg=[tuple(map(int,l.split('\t')[:2])) for l in open(f'traducao/videos/{n:03d}.tsv',encoding='utf-8') if l.strip()]
    ini=[i for i,t in enumerate(tip) if t==1]+[len(tip)];us={};tot=0
    R=[]   # todos os pedacos do arquivo: (inicio, fim, indice do quadro ou None)
    p=0;v={a:i for i,(a,_) in enumerate(C)}
    while p+32<=len(d):
        s=struct.unpack('>I',d[p+4:p+8])[0];R.append((p,p+8+s,v.get(p+8+d[p+9]) if d[p:p+4]==b'@SFV' else None));p+=8+s
    onde={r[2]:k for k,r in enumerate(R) if r[2] is not None};novo={}
    AL=lambda x:-x%32
    for a,b in zip(ini,ini[1:]):
        if not any(x<b and y>=a for x,y in seg):continue
        esp=sum(R[onde[i]][1]-R[onde[i]][0] for i in range(a,b))
        for k,e in enumerate(E):
            qs=[]
            for i in range(a,b):
                q=e[i][0]
                if q[3]==0xb3:u=O[i];cab=u[:u.find(b'\0\0\1\xb8')];X=b'IDCPREC\0'+b'0000000800000003';assert cab.count(X)==1,cab;cab=cab.replace(X,b'IDCPREC\0'+b'0000000800000000');q=cab+q[q.find(b'\0\0\1\xb8'):]   # mesmo cabecalho e tabelas do original
                qs.append(q)
            cs=[32+len(q)+AL(len(q)) for q in qs]
            if sum(cs)<=esp:break
        else:sys.exit(f'bloco {a}-{b} nao coube')
        nome=sys.argv[3+k];us[nome]=us.get(nome,0)+1;tot+=sum(map(len,qs));folga=esp-sum(cs)
        for j,i in enumerate(range(a,b)):   # a folga vira zeros no fim do ultimo quadro: o bloco ocupa o mesmo espaco
            q=qs[j]+(b'\0'*folga if i==b-1 else b'');pad=AL(len(q));o=R[onde[i]][0];c=bytearray(d[o:o+32])
            assert c[9]==24;c[4:8]=struct.pack('>I',24+len(q)+pad);c[10:12]=struct.pack('>H',pad);novo[onde[i]]=bytes(c)+q+b'\0'*pad
    s=b''.join(novo.get(k) or bytes(d[x:y]) for k,(x,y,_) in enumerate(R))+bytes(d[R[-1][1]:])
    assert len(s)==len(d)
    for a in ini[:-1]:   # os quadros-chave continuam nos mesmos enderecos (tabela de busca do arquivo segue valendo)
        o=R[onde[a]][0];assert s[o:o+4]==b'@SFV'
    open(sys.argv[2],'wb').write(s);print('blocos trocados',us,'de',len(ini)-1,'| MB novos',round(tot/1e6,1),'de',round(len(d)/1e6,1))
