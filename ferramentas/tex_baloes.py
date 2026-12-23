"""Balões roxos dos tutoriais (pcl2dimage222-229). Alfabeto montado das letras dos próprios balões (cor 88,53,237);
letras que não existem nas amostras saem de outras letras da mesma fonte (d = p girado; A/M = U girado; E = F + barra
do L; v/x = parte de cima do Y)."""
import os, sys, pickle
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G
COR = (88, 53, 237); MODO = 'cor=5835ed'
ZONAS = {   # img: [(zona do balão, [linhas EN], [linhas PT])]
 '222': [((30, 180, 480, 450), ['Soul Fragment', 'Gauge'], ['Medidor de', 'Sustalma'])],
 '223': [((30, 60, 620, 360), ['Times You Can Use', 'Spirit Power'], ['Usos do poder', 'espiritual'])],
 '224': [((1080, 40, 1340, 200), ['Target'], ['Alvo']), ((0, 470, 560, 700), ['Goal of this Part'], ['Missão desta parte']),
         ((1180, 560, 1520, 700), ['Cursor'], ['Cursor'])],
 '227': [((1470, 40, 1910, 240), ['Boom! Gauge'], ['Medidor de', 'Excitação'])],
 '228': [((1480, 360, 1910, 570), ['Time Left'], ['Tempo restante'])],
}
def carrega(n): return np.array(Image.open(os.path.join(R, f'extraido/png/image/pcl2dimage{n}__pcl2dimage{n}.png')).convert('RGBA'))

def roxo(A): A = A.astype(int); return (np.abs(A[..., 0] - COR[0]) < 45) & (np.abs(A[..., 1] - COR[1]) < 45) & (np.abs(A[..., 2] - COR[2]) < 45)

def linhas(A, zona, k):
    """caixas das k linhas de texto: componentes roxas pequenas (o contorno do balão é uma componente enorme)"""
    x0, y0, x1, y1 = zona; m = roxo(A[y0:y1, x0:x1]); lab, n = ndimage.label(m)
    obs = [o for o in ndimage.find_objects(lab) if o and (o[0].stop - o[0].start) < 90 and (o[1].stop - o[1].start) < 90
           and (lab[o] > 0).sum() > 15]
    # o contorno do balão também pode gerar pedaços pequenos: fica só o que está cercado de branco
    W = A[y0:y1, x0:x1, :3].astype(int).min(-1) > 235; Wf = ndimage.binary_fill_holes(W | m)
    obs = [o for o in obs if Wf[o].mean() > 0.97 and W[max(0, o[0].start - 4):o[0].stop + 4, max(0, o[1].start - 4):o[1].stop + 4].mean() > 0.35]
    cy = np.array([(o[0].start + o[0].stop) / 2 for o in obs]); hs = np.array([o[0].stop - o[0].start for o in obs])
    # agrupa por linha (k-means 1D simples)
    c = np.quantile(cy, np.linspace(0.1, 0.9, k)) if k > 1 else np.array([np.median(cy)])
    for _ in range(10):
        g = np.abs(cy[:, None] - c[None]).argmin(1); c = np.array([cy[g == i].mean() for i in range(k)])
    out = []
    for i in range(k):
        os_ = [o for o, gi in zip(obs, g) if gi == i]
        hm = np.median([o[0].stop - o[0].start for o in os_])
        nuc = [o for o in os_ if (o[0].stop - o[0].start) >= 0.6 * hm]
        t0 = np.median([o[0].start for o in nuc]); t1 = np.median([o[0].stop for o in nuc])
        os_ = [o for o in os_ if o[0].start >= t0 - 0.9 * hm and o[0].stop <= t1 + 0.6 * hm]
        out.append((x0 + min(o[1].start for o in os_) - 2, y0 + min(o[0].start for o in os_) - 2,
                    x0 + max(o[1].stop for o in os_) + 2, y0 + max(o[0].stop for o in os_) + 2))
    return sorted(out, key=lambda b: b[1])

def _gira(g): return g[::-1, ::-1].copy()

def monta(b):
    cap = b.metricas()['cap']; it = lambda ch: b.g[ch][0]
    p = it('p'); g = _gira(p['g']); h = g.shape[0]                     # d = p girado 180°: desce -> sobe
    G._novo(b, 'd', g, h - (h - p['sobe']), 'p girado')
    U = it('U'); gu = _gira(U['g']); hU = gu.shape[0]
    # M = U girado + haste do meio (do l); A = U girado + barra (do e)
    l = it('l')['g']; ws = max(2, int(round((l > 0.5).sum(1).max())))
    M = gu.copy(); cx = M.shape[1] // 2; M[:, cx - ws // 2:cx - ws // 2 + ws] = np.maximum(M[:, cx - ws // 2:cx - ws // 2 + ws], 1.0)
    big = np.zeros((hU, int(M.shape[1] * 1.35))); big[:, :M.shape[1]] = gu                     # M mais largo: 2 arcos
    mm = it('m')['g']; Mg = np.asarray(Image.fromarray(mm.astype(np.float32), 'F').resize((int(mm.shape[1] * 1.12), hU), Image.LANCZOS)).clip(0, 1)
    G._novo(b, 'M', Mg, hU, 'm na altura da maiúscula')
    o_ = it('o')['g']; L_ = it('l'); lg = L_['g']                     # d = o + haste do l à direita
    dg = np.zeros((lg.shape[0], o_.shape[1])); dg[-o_.shape[0]:, :] = o_
    dg[:, -lg.shape[1]:] = np.maximum(dg[:, -lg.shape[1]:], lg)
    G._novo(b, 'd', dg, L_['sobe'], 'o + l')
    A = gu.copy(); yb = int(hU * 0.55); A[yb:yb + ws, :] = np.maximum(A[yb:yb + ws, :], ((gu > 0.5).any(0))[None].astype(float))
    G._novo(b, 'A', A, hU, 'U girado + barra')
    Fg = it('F'); fg = Fg['g'].copy(); Lg = it('L')['g']
    E = np.zeros((max(fg.shape[0], Lg.shape[0]), max(fg.shape[1], Lg.shape[1]))); E[:fg.shape[0], :fg.shape[1]] = fg
    E[-ws - 1:, :Lg.shape[1]] = np.maximum(E[-ws - 1:, :Lg.shape[1]], Lg[-ws - 1:]); G._novo(b, 'E', E, Fg['sobe'], 'F + barra do L')
    Y = it('Y')['g']; xh = it('u')['g'].shape[0]
    rows = (Y > 0.5).sum(1); jun = int(np.argmin(np.where(np.arange(len(rows)) > len(rows) * 0.3, rows, 999)))
    v = Y[:max(jun, int(len(rows) * 0.55))]; v = np.asarray(Image.fromarray(v.astype(np.float32), 'F').resize((max(1, int(v.shape[1] * 0.8)), xh), Image.LANCZOS)).clip(0, 1)
    G._novo(b, 'v', v, xh, 'topo do Y')
    xg = np.concatenate([v[:xh // 2 + 1], v[::-1][xh // 2 + 1 - (xh % 2 == 0):]], 0)[:xh]
    G._novo(b, 'x', xg, xh, 'V + V invertido')
    C = it('C')['g']; k = xh / C.shape[0]                       # c = C na altura do x (mesmo desenho)
    c = np.asarray(Image.fromarray(C.astype(np.float32), 'F').resize((max(1, int(C.shape[1] * k * 1.08)), xh), Image.LANCZOS)).clip(0, 1)
    G._novo(b, 'c', c, xh, 'C na altura do x')
    G.monta_acento(b, 'ã', 'a', 'til'); G.monta_acento(b, 'ç', 'c', 'cedilha')

def _m_largo(gu, ws):
    """dois U girados lado a lado com a haste compartilhada (M arredondado da fonte)"""
    h, w = gu.shape; meio = gu[:, :w // 2 + ws // 2 + 1]; dir_ = gu[:, w // 2 - ws // 2:]
    M = np.zeros((h, meio.shape[1] + dir_.shape[1] - ws)); M[:, :meio.shape[1]] = meio
    o = meio.shape[1] - ws; M[:, o:o + dir_.shape[1]] = np.maximum(M[:, o:o + dir_.shape[1]], dir_)
    return np.asarray(Image.fromarray(M.astype(np.float32), 'F').resize((int(w * 1.25), h), Image.LANCZOS)).clip(0, 1)

def banco():
    b = G.Banco('baloes')
    for n, zs in ZONAS.items():
        A = carrega(n)
        for zona, en, pt in zs:
            if '!' in ''.join(en): continue           # o pingo do ! fica na base (o banco não junta)
            for bx, t in zip(linhas(A, zona, len(en)), en): b.amostra(A, bx, t, MODO, origem=n)
    monta(b); return b

def escreve(im, orig, zona, en, pt, b):
    bxs = linhas(orig, zona, len(en)); caps = []
    for bx in bxs:
        m = roxo(orig[bx[1]:bx[3], bx[0]:bx[2]]); G.inpinta(im, bx, ndimage.binary_dilation(m, iterations=2), raio=3)
        # topo da primeira letra (maiúscula) até a base
        lab, _ = ndimage.label(m); o = sorted([o for o in ndimage.find_objects(lab) if o], key=lambda o: o[1].start)[0]
        caps.append((o[0].stop - o[0].start, bx[1] + o[0].stop))
    cap0 = int(np.median([c for c, _ in caps])); esq = len(bxs) > 1 and abs(bxs[0][0] - bxs[1][0]) < 8
    if len(pt) == len(bxs): pos = [(c[1], bx) for c, bx in zip(caps, bxs)]; cap = cap0
    else:   # 1 linha -> 2: as duas em volta do centro antigo, menores
        cap = int(round(cap0 * 0.78)); cy = (bxs[0][1] + bxs[0][3]) / 2; passo = cap * 1.38
        pos = [(int(round(cy + (i - (len(pt) - 1) / 2) * passo + cap / 2)), bxs[0]) for i in range(len(pt))]
    for (base, bx), t in zip(pos, pt):
        M, s = b.render(t, cap=cap)
        cx = (bx[0] + bx[2]) / 2; y = int(base - cap * 0.5)
        W = im[y, :, :3].astype(int).min(-1) > 235            # já sem o texto antigo
        xs = np.where(W[zona[0]:zona[2]])[0] + zona[0]
        e = xs[xs < cx]; d = xs[xs > cx]
        ini = (e[np.where(np.diff(e) > 1)[0][-1] + 1] if (np.diff(e) > 1).any() else e.min()) if len(e) else bx[0]
        fim = (d[np.where(np.diff(d) > 1)[0][0]] if (np.diff(d) > 1).any() else d.max()) if len(d) else bx[2]
        lim = (fim - ini) - 56
        if M.shape[1] > lim: M, s = b.render(t, cap=cap, sx=lim / M.shape[1]); print(f'   {t!r} comprimido {lim / M.shape[1]:.2f}')
        x = bxs[0][0] if esq else int(round(cx - M.shape[1] / 2))
        if esq and x + M.shape[1] > fim - 12: x = int(fim - 12 - M.shape[1])
        G.pinta(im, M, s, x, base, COR)

def aplica(n, im, orig, b, log=print):
    for zona, en, pt in ZONAS.get(n, []): escreve(im, orig, zona, en, pt, b)
