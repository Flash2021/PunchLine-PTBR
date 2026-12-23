"""Fonte FN7C da MAGES (Punch Line): le, acrescenta letras acentuadas do PT-BR e regrava.
Formato (lido do jogo):
  cabecalho 64 bytes: magic FN7C, ..., [3]=tam. secao 1, [8]=offset secao 2, [9]=tam. secao 2,
    bytes 16..18 = ?, altura da celula, linha de base.
  cada secao: 1 byte tipo (0x19) + tamanho final 24 bits + LZ (l7c.L7C.dec).
  secao 1 = tabela: 256 u32 (por byte alto do Unicode; valor-0x40 = offset do bloco) + blocos de 256 x 8 bytes:
    u24 (x 11 bits | y << 11), avanco, recuo esquerdo, topo, largura, base.  (altura no atlas = base - topo)
  secao 2 = textura GLTP: cabecalho 128 bytes + 8 bits por pixel, linhas de baixo para cima.
As letras novas saem das letras ORIGINAIS: base e agudo/circunflexo/grave da propria fonte;
til e cedilha da versao 'ruby' (mesmo desenho, menor), ampliados.
Uso: fonte.py <pasta com as .f7c originais> <pasta de saida>"""
import os, sys, struct
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from l7c import L7C

class Fonte:
    def __init__(self, caminho):
        d = open(caminho, 'rb').read(); self.cab = bytearray(d[:64]); h = struct.unpack('<16I', d[:64])
        secs = []
        for a, sz in ((0x40, h[3]), (h[8], h[9])):
            s = d[a:a + sz]; tam = s[1] | s[2] << 8 | s[3] << 16
            o = bytes(L7C.dec(s[4:])); assert len(o) == tam; secs.append((s[0], o))
        (self.t1, tab), (self.t2, tex) = secs
        self.l1 = list(struct.unpack_from('<256I', tab, 0)); self.tab = bytearray(tab)
        self.texcab = tex[:128]; W, H = struct.unpack_from('<2H', tex, 48)
        self.img = np.frombuffer(tex[128:128 + W * H], np.uint8).reshape(H, W)[::-1].copy()   # de pe
        self.celula, self.base = d[17], d[18]

    def rec(self, cp):
        v = self.l1[cp >> 8]
        if not v: return None
        a = v - 0x40 + (cp & 255) * 8; r = self.tab[a:a + 8]
        if r[:3] == b'\0\0\0' and r[3] == 0: return None
        q = int.from_bytes(r[:3], 'little')
        return dict(x=q & 0x7FF, y=q >> 11, adv=r[3], xoff=r[4], top=r[5], w=r[6], bot=r[7])

    def poe_rec(self, cp, g):
        v = self.l1[cp >> 8]; assert v, 'bloco Unicode inexistente'
        a = v - 0x40 + (cp & 255) * 8
        self.tab[a:a + 8] = (g['x'] | g['y'] << 11).to_bytes(3, 'little') + bytes([g['adv'], g['xoff'], g['top'], g['w'], g['bot']])

    def glifo(self, ch):
        """bitmap na coordenada da celula: (array float, x0, y0)"""
        g = self.rec(ord(ch)); h = g['bot'] - g['top']
        return self.img[g['y']:g['y'] + h, g['x']:g['x'] + g['w']].astype(float), g

    def faixas(self):
        """faixas da textura: lista [y, x onde comeca o espaco livre, altura disponivel] (ignora a entrada vazia em y=0)"""
        fim = {}
        for hi, v in enumerate(self.l1):
            if not v: continue
            for lo in range(256):
                g = self.rec(hi << 8 | lo)
                if g and g['w'] and g['y']: fim[g['y']] = max(fim.get(g['y'], 0), g['x'] + g['w'])
        ys = sorted(fim); return [[y, fim[y] + 1, (ys[k + 1] if k + 1 < len(ys) else self.img.shape[0]) - y] for k, y in enumerate(ys)]

    def salva(self, caminho):
        tab = bytes(self.tab)
        H, W = self.img.shape; tex = self.texcab + self.img[::-1].tobytes()
        def sec(tipo, o):            # LZ valido so com literais estendidos (o jogo le normalmente)
            out = bytearray([tipo]) + len(o).to_bytes(3, 'little'); i = 0
            while i < len(o):
                n = min(len(o) - i, 0x7FFF + 0xBF)
                if n < 0x40: out.append(n)
                elif n < 0xC0: out += bytes([0, n + 0x40])
                else: m = n - 0xBF; out += bytes([0, m >> 8, m & 255])
                out += o[i:i + n]; i += n
            out += b'\0\0\0'; out += bytes(-len(out) % 0x40); return bytes(out)   # como o original: secao em multiplo de 0x40
        s1, s2 = sec(self.t1, tab), sec(self.t2, tex)
        cab = bytearray(self.cab); off2 = 0x40 + len(s1)                 # secao 2 colada na 1 (o jogo le assim)
        struct.pack_into('<I', cab, 12, len(s1)); struct.pack_into('<I', cab, 32, off2); struct.pack_into('<I', cab, 36, len(s2))
        d = bytes(cab) + s1 + bytes(off2 - 0x40 - len(s1)) + s2
        open(caminho, 'wb').write(d)
        f = Fonte(caminho); assert f.tab == self.tab and (f.img == self.img).all(), 'releitura diferente'

def canvas(arr, x0, y0, W=80, H=70):
    c = np.zeros((H, W)); c[y0:y0 + arr.shape[0], x0:x0 + arr.shape[1]] = np.maximum(c[y0:y0 + arr.shape[0], x0:x0 + arr.shape[1]], arr); return c

def cel(f, ch, dx=10):
    a, g = f.glifo(ch); a = a[:, :-2]          # o jogo nao desenha as 2 ultimas colunas (nelas pode haver a letra vizinha)
    return canvas(a, g['xoff'] + dx, g['top']), g

def bbox(c, lim=8):
    ys, xs = np.nonzero(c > lim); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def escala(a, s):
    h, w = a.shape; im = Image.fromarray(a.astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    return np.asarray(im, float)

def centro_x(c):
    p = c.sum(0); return (p * np.arange(len(p))).sum() / p.sum()

def marcas(f, r):
    """marcas diacriticas: dict nome -> (bitmap, deslocamento x em relacao ao centro da base, folga ate a base)"""
    xh = f.rec(ord('a'))['top']; M = {}
    for nome, com, sem in (('agudo', 'é', 'e'), ('circ', 'â', 'a')):
        c, _ = cel(f, com); b, _ = cel(f, sem)
        m = c.copy(); m[xh:] = 0; x0, y0, x1, y1 = bbox(m)
        M[nome] = (m[y0:y1, x0:x1], (x0 + x1) / 2 - centro_x(b), xh - y1)
    a, dx, gap = M['agudo']; M['grave'] = (a[:, ::-1], -dx, gap)
    # til e cedilha da ruby, ampliados pela razao da altura-x
    s = (f.base - xh) / (r.base - r.rec(ord('a'))['top'])
    c, _ = cel(r, 'õ'); b, _ = cel(r, 'o'); rxh = r.rec(ord('a'))['top']
    m = c.copy(); m[rxh:] = 0; x0, y0, x1, y1 = bbox(m); t = escala(m[y0:y1, x0:x1], s)
    M['til'] = (t, ((x0 + x1) / 2 - centro_x(b)) * s, M['agudo'][2])
    c, _ = cel(r, 'ç'); b, gb = cel(r, 'c')
    m = c.copy(); m[:gb['bot']] = 0; x0, y0, x1, y1 = bbox(m)
    M['ced'] = (escala(m[y0:y1, x0:x1], s), ((x0 + x1) / 2 - centro_x(b)) * s, (y0 - gb['bot']) * s)
    # maiusculas: quanto a marca baixa/achata, medido na ruby (Á vs A, á vs a)
    def alt_marca(fx, com, sem, topo):
        c, _ = cel(fx, com); m = c.copy(); m[topo:] = 0; x0, y0, x1, y1 = bbox(m); return y1 - y0, topo - y1
    rA = r.rec(ord('A'))['top']; hm, gm = alt_marca(r, 'Á', 'A', rA); hl, gl = alt_marca(r, 'á', 'a', rxh)
    M['_maiusc'] = (hm / hl, gm * s)
    return M

ALVOS = {'á': ('a', 'agudo'), 'à': ('a', 'grave'), 'ã': ('a', 'til'), 'ê': ('e', 'circ'), 'í': ('ı', 'agudo'),
         'ó': ('o', 'agudo'), 'ô': ('o', 'circ'), 'õ': ('o', 'til'), 'ú': ('u', 'agudo'), 'ç': ('c', 'ced'),
         'Á': ('A', 'agudo'), 'À': ('A', 'grave'), 'Â': ('A', 'circ'), 'Ã': ('A', 'til'), 'É': ('E', 'agudo'),
         'Ê': ('E', 'circ'), 'Í': ('I', 'agudo'), 'Ó': ('O', 'agudo'), 'Ô': ('O', 'circ'), 'Õ': ('O', 'til'),
         'Ú': ('U', 'agudo'), 'Ç': ('C', 'ced')}

def compoe(f, r):
    M = marcas(f, r); fv, gapM = M['_maiusc']; xh = f.rec(ord('a'))['top']; novos = {}
    for alvo, (base, marca) in ALVOS.items():
        if f.rec(ord(alvo)): continue
        if base == 'ı':
            b, g = cel(f, 'i'); b[:xh] = 0
        else: b, g = cel(f, base)
        mapa, dx, gap = M[marca]; c = b.copy(); bx0, by0, bx1, by1 = bbox(b)
        if marca == 'ced':
            y = by1 - 1 + round(gap) if gap > 0 else by1 - 1
        else:
            if alvo.isupper():
                mapa = escala(mapa, 1)[:, :]; h = max(1, round(mapa.shape[0] * fv))
                mapa = np.asarray(Image.fromarray(mapa.astype(np.uint8)).resize((mapa.shape[1], h), Image.LANCZOS), float)
                gap = gapM
            y = by0 - round(gap) - mapa.shape[0]
        x = round(centro_x(b) + dx - mapa.shape[1] / 2)
        c[y:y + mapa.shape[0], x:x + mapa.shape[1]] = np.maximum(c[y:y + mapa.shape[0], x:x + mapa.shape[1]], mapa)
        x0, y0, x1, y1 = bbox(c, 0); x1 += 2      # 2 colunas vazias a direita, como as letras originais (o jogo nao desenha as 2 ultimas)
        novos[alvo] = (np.clip(c[y0:y1, x0:x1], 0, 255).astype(np.uint8), dict(adv=g['adv'], xoff=x0 - 10, top=y0, w=x1 - x0, bot=y1))
    return novos

def cresce(f, mais=64):
    """aumenta a textura em 'mais' linhas embaixo; atualiza a altura no cabecalho GLTP e no FN7C"""
    H, W = f.img.shape; f.img = np.vstack([f.img, np.zeros((mais, W), np.uint8)])
    tc = bytearray(f.texcab); assert struct.unpack_from('<H', tc, 50)[0] == H; struct.pack_into('<H', tc, 50, H + mais); f.texcab = bytes(tc)
    assert struct.unpack_from('<H', f.cab, 46)[0] == H; struct.pack_into('<H', f.cab, 46, H + mais)

def instala(f, novos):
    """coloca cada letra nova no fim de alguma faixa (as mais largas primeiro), sem aumentar a textura"""
    F = f.faixas(); W = f.img.shape[1]
    for ch, (a, g) in sorted(novos.items(), key=lambda kv: -kv[1][0].shape[1]):
        h, w = a.shape
        ok = [fx for fx in F if fx[1] + w <= W and h <= fx[2]]
        if not ok: raise SystemExit('sem espaco na textura para ' + ch)
        fx = max(ok, key=lambda fx: fx[0]) if len(ok) > 1 and w > 12 else min(ok, key=lambda fx: W - fx[1])
        y, x = fx[0], fx[1]
        f.img[y:y + h, x:x + w] = a; g.update(x=x, y=y); f.poe_rec(ord(ch), g); fx[1] = x + w        # sem espaco extra: as 2 colunas vazias da folga ja separam
    return {fx[0]: W - fx[1] for fx in F}

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ent, sai = sys.argv[1], sys.argv[2]; os.makedirs(sai, exist_ok=True)
    for n in ('NewCezanneProN_DB', 'NewCezanneProN_B'):
        f = Fonte(os.path.join(ent, n + '.f7c')); r = Fonte(os.path.join(ent, n + 'ruby.f7c'))
        novos = compoe(f, r); fim = instala(f, novos)
        f.salva(os.path.join(sai, n + '.f7c'))
        print(n, len(novos), 'letras novas:', ''.join(novos), '| sobra por faixa:', fim)
