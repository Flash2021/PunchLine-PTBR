"""Extrai do data.l7c da Steam os arquivos originais que as ferramentas leem, conferindo o SHA-1 de cada um
(lista em ferramentas/extraido.sha1): extraido/steam/_data/... (mesmos caminhos do pacote) e extraido/anm/<nome> (animações da interface).
Funciona com o jogo sem a tradução ou já traduzido: nesse caso lê o cabeçalho original guardado em data.l7c.ptbr_original
(os dados originais continuam no pacote; a tradução só acrescenta no fim).
Uso: python ferramentas/copia_originais.py "<pasta do jogo>"   (ex.: "C:/Program Files (x86)/Steam/steamapps/common/PunchLine")"""
import os, sys, hashlib, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from l7c import L7C
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2: sys.exit(__doc__)
pac = os.path.join(sys.argv[1], 'app', 'data.l7c'); cab = pac + '.ptbr_original'
class Arq(io.FileIO):
    """o pacote, mas com os 64 primeiros bytes do cabeçalho original (se a tradução estiver instalada)"""
    def __init__(s, p, c): super().__init__(p, 'rb'); s.c = c
    def read(s, n=-1):
        if s.c and s.tell() == 0 and n == 64: super().seek(64); return s.c
        return super().read(n)
c = open(cab, 'rb').read()[:64] if os.path.exists(cab) else None
L7C.__init__.__globals__['open'] = lambda p, m='rb': Arq(p, c)
a = L7C(pac)
porNome = {}
for k in a.paths: porNome.setdefault(k.rsplit('/', 1)[-1], []).append(k)
ok = ruim = 0
for l in open(os.path.join(P, 'ferramentas', 'extraido.sha1'), encoding='utf-8'):
    h, r = l.split(None, 1); r = r.strip()
    if r.startswith('steam/'): k = r[len('steam/'):]
    else:
        m = porNome.get(r.rsplit('/', 1)[-1], [])
        if len(m) != 1: print('não achei no pacote:', r); ruim += 1; continue
        k = m[0]
    try: d = a.le(k)
    except Exception as e: print('não achei no pacote:', r, e); ruim += 1; continue
    if hashlib.sha1(d).hexdigest() != h: print('DIFERENTE do original (a Steam atualizou o jogo?):', r); ruim += 1; continue
    o = os.path.join(P, 'extraido', *r.split('/')); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'wb').write(d); ok += 1
print('extraídos', ok, 'de', ok + ruim)
sys.exit(1 if ruim else 0)
