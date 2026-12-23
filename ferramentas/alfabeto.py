"""Alfabeto montado com as letras ORIGINAIS de uma textura (fidelidade de fonte).

Fluxo:
  1) extrai(rgba, texto, chave)  -> recorta cada letra de uma amostra original (endireita o itálico,
     separa por colunas vazias), devolve as máscaras de cobertura (0..1) normalizadas;
  2) Alfabeto.adiciona(...)       -> junta amostras de várias texturas na mesma escala
     (altura de maiúscula e grossura do traço iguais);
  3) letras que faltam são montadas a partir de pedaços de letras parecidas (funções no script do projeto);
  4) Alfabeto.render(texto, cap)  -> máscara do texto novo, na mesma inclinação do original.
O estilo (cor, contorno, sombra, brilho) é aplicado depois pela ferramenta de cada jogo.
"""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage

H0 = 160            # altura de maiúscula do alfabeto salvo
TOPO = 70           # margem acima da maiúscula (acentos)
BAIXO = 50          # margem abaixo da linha de base (cedilha, descendentes)

# ------------------------------------------------------------------ máscaras
def cobertura(A, chave):
    """A: HxWx4 uint8.  chave: alfa | cor=RRGGBB/tol | claro=limiar | escuro=limiar | expr (numpy: r,g,b,a)"""
    A = A.astype(np.float32); a = A[..., 3] / 255.0
    r, g, b = A[..., 0], A[..., 1], A[..., 2]
    if chave == 'alfa': return a
    k, _, v = chave.partition('=')
    if k == 'cor':
        c, _, t = v.partition('/'); t = float(t or 60)
        col = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
        d = np.abs(A[..., :3] - col).max(-1)
        return a * np.clip((t - d) / (t * 0.4), 0, 1)
    if k == 'claro':
        t = float(v); return a * np.clip((A[..., :3].min(-1) - t) / 40, 0, 1)
    if k == 'expr':
        return np.clip(eval(v, {'np': np}, dict(r=r, g=g, b=b, a=A[..., 3])).astype(np.float32), 0, 1)
    raise ValueError(chave)

def _desloca_k(m, k, yb):
    """versão simples e explícita: linha y é deslocada por dx = k*(yb-y) (k<0 endireita)"""
    h, w = m.shape
    dxs = [k * (yb - y) for y in range(h)]
    lo = int(np.floor(min(0, min(dxs)))); hi = int(np.ceil(max(0, max(dxs))))
    out = np.zeros((h, w + hi - lo + 2), np.float32)
    xs = np.arange(w, dtype=np.float32)
    for y in range(h):
        x = xs + dxs[y] - lo
        out[y] = np.interp(np.arange(out.shape[1]), x, m[y], left=0, right=0)
    return out, -lo

def endireitar(m, yb, kmax=0.45):
    best = (-1, 0)
    for k in np.arange(0, kmax + 1e-6, 0.01):
        d = _desloca_k(m, -k, yb)[0] if k else m
        p = (d > 0.5).sum(0).astype(np.float32)
        s = float((p ** 2).sum())
        if s > best[0]: best = (s, k)
    return best[1]

def traco(m):
    """grossura típica do traço: 2x a mediana da distância à borda sobre a "espinha" das letras
    (não depende de a palavra ter barras horizontais compridas)"""
    b = m > 0.5
    if b.sum() < 10: return 1.0
    dt = ndimage.distance_transform_edt(b)
    mx = ndimage.maximum_filter(dt, size=3)
    ridge = b & (dt >= mx) & (dt > 1)
    v = dt[ridge]
    return float(2 * np.median(v)) if len(v) else 1.0

# ------------------------------------------------------------------ extração
def extrai(rgba, texto, chave, k=None, cortes=None, juntar=None, minarea=6, depura=None, maiuscula=None, auto=True):
    """rgba: recorte HxWx4 só com a palavra.  Devolve dict com letras (máscaras endireitadas), métricas.
    cortes: lista de x (já endireitado) para separar letras grudadas.
    juntar: número de componentes por letra quando a separação por colunas não bate (raro)."""
    m = cobertura(np.asarray(rgba), chave)
    lab, n = ndimage.label(m > 0.35)
    if n:
        areas = ndimage.sum(np.ones_like(m), lab, range(1, n + 1))
        for i, ar in enumerate(areas):
            if ar < minarea: m[lab == i + 1] = 0
    ys = np.where((m > 0.5).any(1))[0]
    # topo/base da maiúscula: linhas onde a tinta é "cheia" (ignora pontos e acentos pequenos)
    perfil = (m > 0.5).sum(1)
    linhas = np.where(perfil > 0.25 * perfil.max())[0]
    ytop, ybase = int(linhas.min()), int(linhas.max()) + 1
    # tinta que não encosta na faixa das maiúsculas (enfeites, linha de cima/baixo) fica de fora
    lab, n = ndimage.label(m > 0.2)
    if n:
        faixa = np.zeros_like(m, bool); cap_ = ybase - ytop
        faixa[ytop + int(0.15 * cap_):ybase - int(0.15 * cap_)] = True
        dentro = set(np.unique(lab[faixa & (lab > 0)]))
        for i in range(1, n + 1):
            if i not in dentro: m[lab == i] = 0
    if k is None: k = endireitar(m, ybase)
    d, ox = _desloca_k(m, -k, ybase) if k else (m, 0)
    col = (d > 0.3).any(0)
    segs, s = [], None
    for x, c in enumerate(list(col) + [False]):
        if c and s is None: s = x
        if not c and s is not None: segs.append([s, x]); s = None
    # fragmentos estreitos e fracos (resto de contorno, pingos) não são letras
    segs = [sg for sg in segs if (sg[1] - sg[0]) >= 0.12 * (ybase - ytop) or d[:, sg[0]:sg[1]].sum() > 0.04 * (ybase - ytop) ** 2]
    if cortes:
        for cx in sorted(cortes):
            for sg in segs:
                if sg[0] < cx < sg[1]:
                    segs.insert(segs.index(sg) + 1, [cx, sg[1]]); sg[1] = cx; break
    letras = [c for c in texto if c != ' ']
    # letras grudadas: divide a coluna de tinta mais larga no ponto de menos tinta (miolo de 30–70%)
    colsum = (d > 0.5).sum(0)
    while auto and len(segs) < len(letras):
        i = max(range(len(segs)), key=lambda j: segs[j][1] - segs[j][0])
        a_, b_ = segs[i]; w_ = b_ - a_
        lo, hi = a_ + int(w_ * 0.3), a_ + int(w_ * 0.7)
        cx = lo + int(np.argmin(colsum[lo:hi]))
        segs[i:i + 1] = [[a_, cx], [cx, b_]]
    # sinais de duas marcas (aspas, dois-pontos lado a lado): junta pares estreitos e próximos que sobram
    cap0 = ybase - ytop
    while len(segs) > len(letras):
        cand = [i for i in range(len(segs) - 1) if segs[i][1] - segs[i][0] < 0.35 * cap0 and segs[i + 1][1] - segs[i + 1][0] < 0.35 * cap0
                and segs[i + 1][0] - segs[i][1] < 0.25 * cap0]
        if not cand: break
        i = min(cand, key=lambda j: segs[j + 1][0] - segs[j][1])
        segs[i:i + 2] = [[segs[i][0], segs[i + 1][1]]]
    if len(segs) != len(letras):
        if depura:
            Image.fromarray((np.clip(d, 0, 1) * 255).astype(np.uint8)).save(depura)
        raise ValueError(f'{texto!r}: {len(segs)} colunas de tinta para {len(letras)} letras ({[(a, b) for a, b in segs]})')
    if maiuscula is not None:
        # texto com minúsculas: a altura de maiúscula vem de uma letra maiúscula conhecida (índice)
        a_, b_ = segs[maiuscula]; ytop = int(np.where((d[:, a_:b_] > 0.5).any(1))[0].min())
    out = []
    for ch, (a, b) in zip(letras, segs):
        g = d[:, a:b].copy()
        # tira tinta de vizinhas que invadiu (componentes que não tocam o miolo da letra)
        out.append((ch, g))
    # vão entre letras vizinhas da mesma palavra (ignora os espaços)
    sep = [i for i in range(len(letras) - 1)]
    pal = []; n = 0
    for c in texto:
        if c == ' ': pal.append(n - 1)
        else: n += 1
    gaps = [segs[i + 1][0] - segs[i][1] for i in sep if i not in pal]
    capH = ybase - ytop
    return dict(letras=out, k=float(k), ytop=ytop, ybase=ybase, cap=capH,
                traco=traco(np.hstack([g for _, g in out])), gaps=gaps, texto=texto)

# ------------------------------------------------------------------ alfabeto
class Alfabeto:
    def __init__(self, nome):
        self.nome = nome; self.g = {}; self.k = None; self.trc = None; self.gap = None; self.fontes = {}
        self._ks = []; self._gaps = []

    def adiciona(self, amostra, origem='', so=None, substitui=False):
        """normaliza a amostra: maiúscula = H0 e traço = traço de referência (1ª amostra)"""
        s = H0 / amostra['cap']
        trc = amostra['traco'] * s
        if self.trc is None: self.trc = trc
        sx = self.trc / trc   # corrige amostras esticadas/comprimidas na horizontal
        for ch, g in amostra['letras']:
            if so and ch not in so: continue
            if ch in self.g and not substitui: continue
            gg = g[max(0, amostra['ytop'] - int(TOPO / s)):amostra['ybase'] + int(BAIXO / s)]
            # recoloca em grade fixa: TOPO acima da maiúscula
            top_in = amostra['ytop'] - max(0, amostra['ytop'] - int(TOPO / s))
            w = max(1, int(round(gg.shape[1] * s * sx))); h = max(1, int(round(gg.shape[0] * s)))
            im = np.asarray(Image.fromarray(gg, 'F').resize((w, h), Image.BICUBIC), np.float32)
            can = np.zeros((TOPO + H0 + BAIXO, w), np.float32)
            y0 = TOPO - int(round(top_in * s))
            ys0, ys1 = max(0, y0), min(can.shape[0], y0 + h)
            can[ys0:ys1] = im[ys0 - y0:ys1 - y0]
            self.g[ch] = afia(can); self.fontes[ch] = origem
        self._ks.append(amostra['k'])
        self._gaps += [gp * s * sx for gp in amostra['gaps']]
        self.k = float(np.median(self._ks)); self.gap = float(np.median(self._gaps)) if self._gaps else 0.1 * H0

    def nivela(self, topos='BDEFHIKLMNPRTXZ', bases='BDEFHIKLNRXZ'):
        """alinha as letras de cada amostra pela altura de maiúscula real (tinta das letras retas):
        com amostras pequenas, o arredondamento do topo/base deixa letras de amostras diferentes 1 px desniveladas"""
        grupos = {}
        for ch, o in self.fontes.items():
            if ch in self.g: grupos.setdefault(o, []).append(ch)
        for o, chs in grupos.items():
            t = [np.where((self.g[c] > 0.5).any(1))[0][0] for c in chs if c in topos and (self.g[c] > 0.5).any()]
            b = [np.where((self.g[c] > 0.5).any(1))[0][-1] + 1 for c in chs if c in bases and (self.g[c] > 0.5).any()]
            if not t or not b: continue
            t0, b0 = float(np.median(t)), float(np.median(b))
            if abs(t0 - TOPO) < 0.5 and abs(b0 - (TOPO + H0)) < 0.5: continue
            k = H0 / (b0 - t0)
            for c in chs:
                g = self.g[c]; ys = np.arange(g.shape[0], dtype=np.float32)
                src = t0 + (ys - TOPO) / k            # linha de origem de cada linha nova
                y0 = np.clip(np.floor(src).astype(int), 0, g.shape[0] - 1); y1 = np.clip(y0 + 1, 0, g.shape[0] - 1)
                f = (src - np.floor(src))[:, None]
                ng = g[y0] * (1 - f) + g[y1] * f
                ng[(src < 0) | (src > g.shape[0] - 1)] = 0
                self.g[c] = afia(ng.astype(np.float32), 0.8)

    def salva(self, pasta):
        os.makedirs(pasta, exist_ok=True)
        meta = dict(nome=self.nome, k=self.k, traco=self.trc, gap=self.gap, H0=H0, TOPO=TOPO, BAIXO=BAIXO,
                    espaco=getattr(self, 'espaco', 0.32 * H0), letras={}, fontes=self.fontes)
        for ch, g in self.g.items():
            fn = 'U%04X.png' % ord(ch); meta['letras'][ch] = fn
            Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).save(os.path.join(pasta, fn))
        json.dump(meta, open(os.path.join(pasta, 'alfabeto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    @classmethod
    def carrega(cls, pasta):
        meta = json.load(open(os.path.join(pasta, 'alfabeto.json'), encoding='utf-8'))
        a = cls(meta['nome']); a.k = meta['k']; a.trc = meta['traco']; a.gap = meta['gap']; a.espaco = meta['espaco']
        for ch, fn in meta['letras'].items():
            a.g[ch] = np.asarray(Image.open(os.path.join(pasta, fn)), np.float32) / 255.0
        a.fontes = meta.get('fontes', {})
        return a

    def falta(self, texto):
        return sorted({c for c in texto if c != ' ' and c not in self.g})

    def render(self, texto, cap, gap=None, sx=1.0, k=None, ss=1):
        """máscara (float 0..1) do texto com maiúscula = cap px. Devolve (máscara, y_topo_maiúscula, y_base).
        gap: vão entre letras em px do alfabeto (H0); sx: escala horizontal; k: inclinação (padrão: a original)."""
        gap = self.gap if gap is None else gap
        k = self.k if k is None else k
        esp = getattr(self, 'espaco', 0.32 * H0)
        falt = self.falta(texto)
        if falt: raise KeyError(f'alfabeto {self.nome}: faltam {falt}')
        W = 0; pos = []
        for i, ch in enumerate(texto):
            if ch == ' ': W += esp; continue
            pos.append((W, ch)); W += self.g[ch].shape[1] + gap
        W = int(W - gap) + 2
        Hc = TOPO + H0 + BAIXO
        can = np.zeros((Hc, W), np.float32)
        for x, ch in pos:
            g = self.g[ch]; x = int(round(x)); can[:, x:x + g.shape[1]] = np.maximum(can[:, x:x + g.shape[1]], g)
        ox = 0
        if k: can, ox = _desloca_k(can, k, TOPO + H0)
        s = cap * ss / H0
        # posição de cada letra na saída (meio da maiúscula, já inclinada): [(x0, x1), ...]
        mid = k * H0 / 2 if k else 0
        self.posicoes = [((x + ox + mid) * s * sx, (x + ox + mid + self.g[ch].shape[1]) * s * sx) for x, ch in pos]
        w = max(1, int(round(can.shape[1] * s * sx))); h = max(1, int(round(Hc * s)))
        m = np.asarray(Image.fromarray(can, 'F').resize((w, h), Image.LANCZOS), np.float32)
        return afia(np.clip(m, 0, 1), 0.5 if s < 1 else 0.6), TOPO * s, (TOPO + H0) * s

    def folha(self, caminho, texto=None):
        """prévia do alfabeto (preto sobre branco) com a origem de cada letra"""
        from PIL import ImageDraw
        chs = list(texto) if texto else sorted(self.g)
        Hc = TOPO + H0 + BAIXO
        tiles = []
        for ch in chs:
            g = self.g.get(ch)
            if g is None: continue
            t = np.ones((Hc + 30, g.shape[1] + 20), np.float32)
            t[:Hc, 10:10 + g.shape[1]] = 1 - g
            t[TOPO, :] = 0.7; t[TOPO + H0, :] = 0.7
            im = Image.fromarray((t * 255).astype(np.uint8)).convert('RGB')
            ImageDraw.Draw(im).text((4, Hc + 4), f'{ch} {self.fontes.get(ch, "")[:14]}', fill=(200, 0, 0))
            tiles.append(im)
        W = 1800; x = y = 0; rowh = Hc + 30; rows = [[]]
        for t in tiles:
            if x + t.width > W: rows.append([]); x = 0
            rows[-1].append(t); x += t.width
        out = Image.new('RGB', (W, rowh * len(rows)), 'white')
        for r, row in enumerate(rows):
            x = 0
            for t in row: out.paste(t, (x, r * rowh)); x += t.width
        out.save(caminho)

def afia(m, k=0.6):
    """bordas nítidas depois de redimensionar (sem perder o antisserrilhado)"""
    return np.clip((m - 0.5) * (1 / k) + 0.5, 0, 1).astype(np.float32) if k != 1 else m

# ------------------------------------------------------------------ peças para montar letras que faltam
def corta(g, x0=None, x1=None, y0=None, y1=None):
    """zera tudo fora do retângulo (coords no alfabeto: y em px da grade, x em px da letra)"""
    out = np.zeros_like(g); sl = (slice(y0, y1), slice(x0, x1)); out[sl] = g[sl]; return out

def apaga(g, x0=None, x1=None, y0=None, y1=None):
    out = g.copy(); out[slice(y0, y1), slice(x0, x1)] = 0; return out

def junta(*partes, larg=None):
    """une peças (mesma altura de grade) lado a lado ou sobrepostas: partes = (máscara, dx)"""
    W = larg or max(p.shape[1] + dx for p, dx in partes)
    out = np.zeros((partes[0][0].shape[0], W), np.float32)
    for p, dx in partes:
        w = min(p.shape[1], W - dx); out[:, dx:dx + w] = np.maximum(out[:, dx:dx + w], p[:, :w])
    return out

def apara(g):
    """corta colunas vazias dos lados"""
    c = np.where((g > 0.05).any(0))[0]
    return g[:, c.min():c.max() + 1] if len(c) else g

def espelha(g): return g[:, ::-1].copy()

# ------------------------------------------------------------------ acentos e letras montadas
def _desenho(shape, ss=4):
    from PIL import ImageDraw
    im = Image.new('L', (shape[1] * ss, shape[0] * ss), 0)
    return im, ImageDraw.Draw(im), ss

def _reduz(im, shape):
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX), np.float32) / 255.0

def tinta_x(g):
    c = np.where((g[TOPO:TOPO + H0] > 0.5).any(0))[0]
    return (int(c.min()), int(c.max()) + 1) if len(c) else (0, g.shape[1])

def acento(g, tipo, trc, esp=0.55, alt=0.22, larg=0.55, folga=0.07, cx=None, redondo=True, ced=1.0):
    """devolve a letra com o acento desenhado na grossura do traço da fonte.
    tipo: agudo | grave | circ | til | cedilha | trema"""
    from PIL import ImageDraw
    h, w = g.shape; x0, x1 = tinta_x(g)
    c = (x0 + x1) / 2 if cx is None else cx
    t = max(2.0, trc * esp); W = H0 * larg
    yb = TOPO - folga * H0; ya = yb - alt * H0
    im, d, s = _desenho(g.shape)
    S = lambda pts: [(x * s, y * s) for x, y in pts]
    jt = 'curve' if redondo else None
    if tipo in ('agudo', 'grave'):
        # cunha inclinada: base mais estreita, topo mais largo (forma usual dos acentos em fontes pesadas)
        sg = 1 if tipo == 'agudo' else -1
        tw = t * 1.25; dx = max(W * 0.24, tw * 0.9)
        pts = [(c - sg * dx - tw * 0.35, yb), (c - sg * dx + tw * 0.35, yb), (c + sg * dx + tw * 0.6, ya), (c + sg * dx - tw * 0.6, ya)]
        d.polygon(S(pts), fill=255)
    elif tipo == 'circ':
        d.line(S([(c - W * 0.5, yb - t * 0.4), (c, ya + t * 0.4), (c + W * 0.5, yb - t * 0.4)]), fill=255, width=int(t * s), joint=jt)
    elif tipo == 'til':
        t = t * 0.75; ya = yb - alt * 1.3 * H0
        n = 24; xs = np.linspace(c - W * 0.5, c + W * 0.5, n)
        ym = (ya + yb) / 2; amp = (yb - ya - t) / 2
        ys = ym - amp * np.sin((xs - xs[0]) / (xs[-1] - xs[0]) * 2 * np.pi)
        d.line(S(list(zip(xs, ys))), fill=255, width=int(t * s), joint='curve')
    elif tipo == 'cedilha':
        base = TOPO + H0; tt = t * 0.75; q = 0.07 * H0 * ced
        d.line(S([(c, base - 2), (c, base + q)]), fill=255, width=int(tt * s))
        r = 0.09 * H0 * ced
        d.arc([( c - r * 0.6) * s, (base + q - r * 0.2) * s, (c + r * 1.4) * s, (base + q + r * 1.8) * s], -90, 140, fill=255, width=int(tt * s))
    elif tipo == 'trema':
        for dx in (-W * 0.28, W * 0.28):
            d.ellipse(S([(c + dx - t * 0.6, ya + 0.2 * t), (c + dx + t * 0.6, yb)]), fill=255)
    a = _reduz(im, g.shape)
    return np.maximum(g, a)

ACENTOS = {'Á': ('A', 'agudo'), 'À': ('A', 'grave'), 'Â': ('A', 'circ'), 'Ã': ('A', 'til'), 'É': ('E', 'agudo'), 'Ê': ('E', 'circ'),
           'Í': ('I', 'agudo'), 'Ó': ('O', 'agudo'), 'Ô': ('O', 'circ'), 'Õ': ('O', 'til'), 'Ú': ('U', 'agudo'), 'Ü': ('U', 'trema'),
           'Ç': ('C', 'cedilha')}

def acentua(alf, chars, trc=None, **kw):
    """cria as letras acentuadas pedidas a partir das letras-base do próprio alfabeto"""
    trc = trc or alf.trc
    for ch in chars:
        if ch in alf.g or ch not in ACENTOS: continue
        b, t = ACENTOS[ch]
        if b not in alf.g: continue
        g = alf.g[b]
        if t == 'agudo' and b == 'I':   # I estreito: alarga a grade para caber o acento
            pad = int(H0 * 0.12); g = np.pad(g, ((0, 0), (pad, pad)))
        alf.g[ch] = acento(g, t, trc, **kw); alf.fontes[ch] = f'{b} + {t}'

def corridas(col):
    d = np.diff(np.r_[0, (col > 0.5).astype(np.int8), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def poligono(shape, pts, ss=4):
    from PIL import ImageDraw
    im = Image.new('L', (shape[1] * ss, shape[0] * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX), np.float32) / 255.0

def q_de_o(O, trc, k=0.9):
    """Q: o O com uma perna diagonal saindo embaixo à direita"""
    h, w = O.shape; t = trc * k; pad = int(w * 0.12)
    g = np.pad(O, ((0, 0), (0, pad))); W = g.shape[1]
    perna = poligono(g.shape, [(w * 0.55, TOPO + H0 * 0.72), (w * 0.55 + t, TOPO + H0 * 0.72 - t * 0.4), (W, TOPO + H0 * 1.04), (W - t, TOPO + H0 * 1.04 + t * 0.2)])
    return np.maximum(g, perna)

def x_diagonais(w, t):
    shape = (TOPO + H0 + BAIXO, int(w))
    d1 = poligono(shape, [(0, TOPO), (t, TOPO), (w, TOPO + H0), (w - t, TOPO + H0)])
    return np.maximum(d1, d1[:, ::-1])

def v_de_a(Ag, trc):
    """V: o A de cabeça para baixo, sem a barra e sem o vão de dentro preenchido"""
    inv = np.zeros_like(Ag); inv[TOPO:TOPO + H0] = Ag[TOPO:TOPO + H0][::-1]
    for y in range(inv.shape[0]):
        r_ = corridas(inv[y])
        if len(r_) >= 2: inv[y, r_[0][1]:r_[-1][0]] = 0
        elif len(r_) == 1 and y < TOPO + H0 * 0.55 and (r_[0][1] - r_[0][0]) > 0.62 * Ag.shape[1]:
            inv[y, r_[0][0] + int(trc):r_[0][1] - int(trc)] = 0
    lab, n = ndimage.label(inv > 0.2)
    if n > 1:   # sobras da barra/vão: fica só a peça principal
        ar = ndimage.sum(np.ones_like(inv), lab, range(1, n + 1)); inv[(lab > 0) & (lab != 1 + int(np.argmax(ar)))] = 0
    return inv

def p_de_r(Rg, trc):
    """P: o R sem a perna (apaga o que fica à direita da haste abaixo da barriga)"""
    g = Rg.copy(); col = int(trc) + 6
    r_ = corridas(g[:, col])
    if len(r_) < 2: return g
    fim = r_[1][1]
    g[fim + 1:, col - 2:] = 0
    return g

def z_de_barras(E, T, trc, w, kd=1.1):
    """Z: barra de cima do T, barra de baixo do E e diagonal na grossura do traço"""
    shape = E.shape; g = np.zeros((shape[0], int(w)), np.float32)
    rt = corridas(T[:, 3])[0]; rb = corridas(E[:, E.shape[1] - 4])[-1]
    g[rt[0]:rt[1], :] = 1; g[rb[0]:rb[1], :] = 1
    t = trc * kd
    return np.maximum(g, poligono(g.shape, [(w - t, rt[1] - 1), (w, rt[1] - 1), (t, rb[0] + 1), (0, rb[0] + 1)]))
