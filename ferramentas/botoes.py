"""Fonte dos botões (advmenu): letras brancas→rosa com contorno, estilo = função de (linha, distância à borda).
Formas das letras: tiradas dos botões rosa (diferença para o botão vazio). Estilo de cada cor (rosa/laranja/cinza):
tabela média cor[y, d] medida nas letras originais daquela cor."""
import numpy as np
from scipy import ndimage
from PIL import Image

EN = ['BACK', 'TITLE', 'CONFIG', 'BACK LOG', 'QUICK LOAD', 'QUICK SAVE', 'LOAD', 'SAVE']
CW, CH = 720, 144
SS = 3

def celula(A, r, v): return A[CH * r:CH * r + CH, CW * v:CW * v + CW]

def fundo(A, v, mascara_texto):
    """botão vazio da cor v: rosa = célula vazia; outras = célula LOAD com o meio preenchido pela coluna livre"""
    if v == 0: return A[1152:1296, 0:720].copy()
    c = celula(A, 6, v).copy(); m = mascara_texto[6]
    livres = [x for x in range(100, 620) if not m[:, x].any()]
    col = c[:, livres[0]].copy()
    xs = np.where(m.any(0))[0]
    c[:, xs.min() - 8:xs.max() + 9] = col[:, None]
    return c

def mascaras(A):
    vazio = A[1152:1296, 0:720].astype(np.int32); out = []
    for r in range(len(EN)):
        d = np.abs(celula(A, r, 0).astype(np.int32)[..., :3] - vazio[..., :3]).max(-1)
        out.append(d)
    return out

def silhueta(A, r):
    """silhueta (contorno + miolo, sem os buracos) das letras do botão rosa r, e os miolos rotulados"""
    c = celula(A, r, 0).astype(np.int32); vazio = A[1152:1296, 0:720].astype(np.int32)
    d = np.abs(c[..., :3] - vazio[..., :3]).max(-1)
    O = (c[..., 1] < 120) & (c[..., 0] > 200) & (d > 30)
    # o contorno do próprio botão (borda de fora) também é magenta: tira o que encosta na borda da pílula
    lab, n = ndimage.label(~O)
    sil = O.copy()
    fora = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    for i, o in enumerate(ndimage.find_objects(lab)):
        k = i + 1
        if o is None or k in fora: continue
        reg = lab[o] == k
        if (c[..., 1] - vazio[..., 1])[o][reg].mean() > 8 and reg.sum() > 20: sil[o] |= reg
    # só as componentes do texto (tira as linhas da pílula, que ficam nas bordas)
    lab, n = ndimage.label(sil); keep = np.zeros_like(sil)
    for i, o in enumerate(ndimage.find_objects(lab)):
        if o is None: continue
        if 20 < o[0].stop - o[0].start < 110 and o[0].start > 8 and o[0].stop < CH - 8: keep |= lab == i + 1
    miolo = keep & ~ndimage.binary_dilation(O, iterations=1) & (d > 10)
    return keep, miolo

def letras(A):
    """{letra: [dict(m=silhueta binária, x0, y0, de)]}; letras grudadas pelo contorno separadas pelo miolo"""
    G = {}
    for r, en in enumerate(EN):
        sil, miolo = silhueta(A, r)
        lab, n = ndimage.label(miolo)
        objs = [(o, i + 1) for i, o in enumerate(ndimage.find_objects(lab)) if o is not None and (o[0].stop - o[0].start) > 15]
        objs.sort(key=lambda t: t[0][1].start)
        chs = [ch for ch in en if ch != ' ']
        grupos = [[o[1].start, o[1].stop, [k]] for o, k in objs]
        while len(grupos) > len(chs):
            j = min(range(len(grupos) - 1), key=lambda j: grupos[j + 1][0] - grupos[j][1])
            a, b = grupos[j], grupos[j + 1]; grupos[j:j + 2] = [[a[0], max(a[1], b[1]), a[2] + b[2]]]
        if len(grupos) != len(chs): raise ValueError((en, len(grupos)))
        lab2 = np.zeros_like(lab)
        for j, g in enumerate(grupos): lab2[np.isin(lab, g[2])] = j + 1
        _, (iy, ix) = ndimage.distance_transform_edt(lab2 == 0, return_indices=True)
        dono = lab2[iy, ix]
        for j, ch in enumerate(chs):
            sel = (dono == j + 1) & sil
            ys, xs = np.where(sel); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            G.setdefault(ch, []).append(dict(m=sel[y0:y1, x0:x1], x0=int(x0), y0=int(y0), de=en, r=r, dono=(dono == j + 1)))
    return G

# ------------------------------------------------------------------ estilo e montagem
TOPO, CAP0 = 32, 78          # linha do topo e altura das letras originais (dentro da célula)

def tabela(A, G, v, dmax=24):
    """cor média por (linha relativa, distância à borda em 1/2 px) nas letras originais da cor v"""
    soma = np.zeros((CH, dmax * 2 + 1, 3)); n = np.zeros((CH, dmax * 2 + 1))
    for ch, its in G.items():
        for it in its:
            if it['r'] is None: continue
            m = np.pad(it['m'], 2); d = ndimage.distance_transform_edt(m)
            k = np.clip(np.round(d * 2).astype(int), 0, dmax * 2)
            c = celula(A, it['r'], v)[it['y0'] - 2:it['y0'] - 2 + m.shape[0], it['x0'] - 2:it['x0'] - 2 + m.shape[1], :3].astype(np.float64)
            ys = np.arange(m.shape[0])[:, None] + it['y0'] - 2 + np.zeros_like(k)
            sel = m > 0
            np.add.at(soma, (ys[sel], k[sel]), c[sel]); np.add.at(n, (ys[sel], k[sel]), 1)
    T = np.zeros_like(soma); ok = n > 0
    T[ok] = soma[ok] / n[ok][:, None]
    # buracos: vizinho mais perto
    _, (iy, ix) = ndimage.distance_transform_edt(~ok, return_indices=True)
    return T[iy, ix]

def _amplia(m, w, h):
    return np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((w, h), Image.BILINEAR), np.float32) > 0.5

def pinta_letra(T, m_ss, y_topo, cap, ox, oy):
    """m_ss: silhueta em SS; y_topo/cap em px nativos (posição da letra na célula). Devolve (rgba premult SS, ox, oy)"""
    d = ndimage.distance_transform_edt(np.pad(m_ss, 1))[1:-1, 1:-1] / SS
    k = np.clip(d * 2, 0, T.shape[1] - 1)
    ys = (np.arange(m_ss.shape[0]) / SS + oy)[:, None] + np.zeros_like(k)
    yt = np.clip(TOPO + (ys - y_topo) * CAP0 / cap, 0, CH - 1)
    y0 = np.floor(yt).astype(int); fy = (yt - y0)[..., None]; y1 = np.minimum(y0 + 1, CH - 1)
    k0 = np.floor(k).astype(int); fk = (k - k0)[..., None]; k1 = np.minimum(k0 + 1, T.shape[1] - 1)
    c = (T[y0, k0] * (1 - fy) * (1 - fk) + T[y1, k0] * fy * (1 - fk) + T[y0, k1] * (1 - fy) * fk + T[y1, k1] * fy * fk)
    a = m_ss.astype(np.float32)[..., None]
    return np.concatenate([c * a, a], -1)

def metricas(G):
    gaps = []; 
    for en in EN:
        pass
    return gaps

def _corte_B(b):
    dir_ = np.array([np.where(r)[0].max() if r.any() else 0 for r in b])
    h = len(b); meio = range(int(h * 0.3), int(h * 0.7))
    return min(meio, key=lambda y: dir_[y])

def _uniao(a, b, w=None):
    w = w or max(a.shape[1], b.shape[1]); h = max(a.shape[0], b.shape[0])
    out = np.zeros((h, w), bool); out[:a.shape[0], :a.shape[1]] |= a[:, :w]; out[:b.shape[0], :b.shape[1]] |= b[:, :w]; return out

def _entalhe_U(u):
    lab, n = ndimage.label(~u); cx = u.shape[1] // 2
    return lab == lab[0, cx]

def constroi(G):
    """letras que não existem nos botões, montadas com pedaços das originais (formas binárias)"""
    pega = lambda c: G[c][0]['m']
    B_, F_, A_, U_ = pega('B'), pega('F'), pega('A'), pega('U')
    yc = _corte_B(B_)
    # P: parte de cima do B + haste do F embaixo
    f = F_.copy(); hd = np.where(f[-8:].any(0))[0].max(); f[:, hd + 1:] = 0
    P = np.zeros_like(B_); P[:yc] = B_[:yc]; P[yc:, :f.shape[1]] |= f[yc:B_.shape[0]]
    # R: parte de cima do B + pernas do A
    R = np.zeros((B_.shape[0], max(B_.shape[1], A_.shape[1])), bool); R[:yc, :B_.shape[1]] = B_[:yc]; R[yc:, :A_.shape[1]] = A_[yc:B_.shape[0]]
    # H: bloco do U com entalhe curto em cima e embaixo
    ent = _entalhe_U(U_); bloco = U_ | ent
    ys = np.where(ent.any(1))[0]; h = U_.shape[0]; corte = int(h * 0.40)
    e1 = ent.copy(); e1[corte:] = False
    H = bloco & ~e1 & ~np.flipud(e1)
    # cantos de cima do bloco: o entalhe do U chega na borda; mantém a borda arredondada de fora do U
    fora = ~bloco
    for ch, m in (('P', P), ('R', R), ('H', H)):
        G[ch] = [dict(m=m, x0=0, y0=TOPO, de='montada', r=None)] + G.get(ch, [])

def acento(tipo, w_letra):
    """silhueta do acento em px nativos (escala das letras originais, altura 78)"""
    from PIL import ImageDraw
    S = 4
    if tipo == 'agudo':
        W, H = 34, 19; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        d.polygon([(0, H * S), (15 * S, H * S), (W * S, 0), (19 * S, 0)], fill=255)
    elif tipo == 'til':
        W, H = int(w_letra * 0.72), 18; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        t = 9.5 * S; xs = np.linspace(0, 1, 60); amp = (H * S - t) / 2
        pts = [(t / 2 + x * (W * S - t), H * S / 2 - amp * np.sin(2 * np.pi * x - np.pi / 2) * -1) for x in xs]
        for p, q in zip(pts, pts[1:]): d.line([p, q], fill=255, width=int(t))
        for p in (pts[0], pts[-1]): d.ellipse([p[0] - t / 2, p[1] - t / 2, p[0] + t / 2, p[1] + t / 2], fill=255)
    elif tipo == 'cedilha':
        W, H = 26, 16; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        d.rectangle([8 * S, 0, 17 * S, 8 * S], fill=255); d.rectangle([4 * S, 7 * S, W * S, H * S], fill=255)
    a = np.asarray(im, np.float32) / 255
    a = ndimage.gaussian_filter(a, S * 1.2)   # cantos arredondados como as letras
    return np.asarray(Image.fromarray(a, 'F').resize((W, H), Image.BOX), np.float32) > 0.5

ACENTOS = {'Í': ('I', 'agudo'), 'Ó': ('O', 'agudo'), 'Á': ('A', 'agudo'), 'Õ': ('O', 'til'), 'Ç': ('C', 'cedilha'), 'É': ('E', 'agudo'), 'Ã': ('A', 'til')}
FOLGA_AC = 4

def palavra(G, T, texto, cap, base, cx, bg, gap=0, esp=20, sx=1.0, maxw=None):
    """compõe o texto sobre bg (célula rgba) com base (linha de baixo das letras) e centro cx"""
    k = cap / CAP0; pecas = []; x = 0.0
    for c in texto:
        if c == ' ': x += esp * k; continue
        bch, ac = ACENTOS.get(c, (c, None)); m = G[bch][0]['m']
        w = max(1, int(round(m.shape[1] * k * sx))); h = int(round(m.shape[0] * k))
        pecas.append(dict(m=m, x=x, w=w, h=h, top=base - int(round(CAP0 * k)), ac=ac))
        x += w + gap * k
    W = x - gap * k
    if maxw and W > maxw:
        return palavra(G, T, texto, cap, base, cx, bg, gap, esp, sx * maxw / W * 0.995, None)
    x0 = cx - W / 2
    can = np.zeros((CH * SS, CW * SS, 4), np.float32)
    def comp(rgba, ox, oy):
        h, w = rgba.shape[:2]; ox = int(round(ox * SS)); oy = int(round(oy * SS))
        reg = can[oy:oy + h, ox:ox + w]; a = rgba[..., 3:4]
        reg[...] = rgba + reg * (1 - a)
    for p in pecas:
        mss = _amplia(p['m'], p['w'] * SS, p['h'] * SS)
        comp(pinta_letra(T, mss, p['top'], cap, 0, p['top']), x0 + p['x'], p['top'])
        if p['ac']:
            am = acento(p['ac'], p['m'].shape[1]); aw = int(round(am.shape[1] * k * sx)); ah = int(round(am.shape[0] * k))
            ass = _amplia(am, aw * SS, ah * SS)
            if p['ac'] == 'cedilha':
                ay = base - 2; ax = x0 + p['x'] + p['w'] / 2 - aw / 2
            else:
                ay = p['top'] - FOLGA_AC - ah; ax = x0 + p['x'] + p['w'] / 2 - aw / 2 + (2 * k if p['ac'] == 'agudo' else 0)
            comp(pinta_letra(T, ass, ay, ah * CAP0 / 24, 0, ay), ax, ay)
    small = np.asarray(Image.fromarray(np.zeros((1, 1), np.float32)))
    out = np.zeros((CH, CW, 4), np.float32)
    for i in range(4):
        out[..., i] = np.asarray(Image.fromarray(can[..., i], 'F').resize((CW, CH), Image.BOX), np.float32)
    a = out[..., 3:4]; bgf = bg.astype(np.float32)
    res = bgf.copy(); res[..., :3] = out[..., :3] + bgf[..., :3] * (1 - a)
    return np.clip(res, 0, 255).astype(np.uint8), W

def pinta_nativo(T, m, y_topo, cap=CAP0, mapa_topo=TOPO):
    """silhueta binária nativa -> (cor, alfa); a linha y da letra usa a linha mapa_topo + (y - y_topo)*CAP0/cap da tabela.
    borda antisserrilhada: m em 4x suavizado."""
    S = 4
    big = np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((m.shape[1] * S, m.shape[0] * S), Image.BILINEAR), np.float32)
    big = ndimage.gaussian_filter(big, S * 0.45) > 0.5
    a = np.asarray(Image.fromarray(big.astype(np.float32), 'F').resize((m.shape[1], m.shape[0]), Image.BOX), np.float32)
    d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
    k = np.clip(np.round(d * 2).astype(int), 0, T.shape[1] - 1)
    ys = np.clip(np.round(mapa_topo + (np.arange(m.shape[0]) + y_topo - y_topo) * CAP0 / cap).astype(int), 0, CH - 1)[:, None] + np.zeros_like(k)
    c = T[ys, k]
    # pixels de borda (alfa parcial) levam a cor do contorno (d mínimo)
    c[~m] = T[ys[~m], 1]
    return c, a

# ------------------------------------------------------------------ versão nativa (sem escala): pixels originais
def _faixa(A, it, v, bgc, outc, pad=3):
    """sprite rgba (premultiplicado, float) da letra original na cor v, altura toda da célula"""
    c = celula(A, it['r'], v).astype(np.float32)
    x0 = it['x0'] - pad; w = it['m'].shape[1] + 2 * pad
    sel = np.zeros((CH, w), bool); sel[it['y0']:it['y0'] + it['m'].shape[0], pad:pad + it['m'].shape[1]] = it['m']
    own = np.zeros((CH, w), bool); own[it['y0'] - pad:it['y0'] + it['m'].shape[0] + pad, :] = True
    if 'dono' in it: own &= it['dono'][:, x0:x0 + w]
    rgb = c[:, x0:x0 + w, :3]
    dif = np.abs(rgb - bgc[:, None, :3]).max(-1); ref = np.maximum(np.abs(outc[:3] - bgc[:, :3]).max(-1), 1)[:, None]
    a = np.where(sel, 1.0, np.clip(dif / ref, 0, 1)) * (own | sel)
    a = np.where(ndimage.binary_dilation(sel, iterations=pad) | sel, a, 0)
    return np.concatenate([rgb * a[..., None], a[..., None]], -1), sel

def _hibrida(T, novo, fonte_rgb, fonte_d, y0):
    """letra montada: pixels da fonte onde a distância à borda não mudou; resto pela tabela"""
    d = ndimage.distance_transform_edt(np.pad(novo, 1))[1:-1, 1:-1]
    k = np.clip(np.round(d * 2).astype(int), 0, T.shape[1] - 1)
    ys = (np.arange(novo.shape[0]) + y0)[:, None] + np.zeros_like(k)
    tab = T[np.clip(ys, 0, CH - 1), k]
    igual = (np.abs(d - fonte_d) < 0.6) & novo & (fonte_d > 0)
    cor = np.where(igual[..., None], fonte_rgb, tab)
    S = 4
    big = np.asarray(Image.fromarray(novo.astype(np.float32), 'F').resize((novo.shape[1] * S, novo.shape[0] * S), Image.BILINEAR), np.float32)
    big = ndimage.gaussian_filter(big, S * 0.45) > 0.5
    a = np.asarray(Image.fromarray(big.astype(np.float32), 'F').resize((novo.shape[1], novo.shape[0]), Image.BOX), np.float32)
    a = np.maximum(a, novo.astype(np.float32))
    cor = np.where(novo[..., None], cor, T[np.clip(ys, 0, CH - 1), 1])
    return np.concatenate([cor * a[..., None], a[..., None]], -1)


def acento2(tipo, w_letra):
    """acentos pequenos (cabem nos 17 px acima das letras)"""
    from PIL import ImageDraw
    S = 4
    if tipo == 'agudo':
        W, H = 30, 14; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        d.polygon([(0, H * S), (17 * S, H * S), (W * S, 0), (13 * S, 0)], fill=255)
    elif tipo == 'til':
        W, H = int(w_letra * 0.74), 15; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        t = 10.5 * S; xs = np.linspace(0, 1, 80); amp = (H * S - t) / 2
        pts = [(t / 2 + x * (W * S - t), H * S / 2 + amp * np.cos(2 * np.pi * x) * -1 * -1 if False else H * S / 2 - amp * np.sin(2 * np.pi * x)) for x in xs]
        for p, q in zip(pts, pts[1:]): d.line([p, q], fill=255, width=int(t))
        for p in (pts[0], pts[-1]): d.ellipse([p[0] - t / 2, p[1] - t / 2, p[0] + t / 2, p[1] + t / 2], fill=255)
    elif tipo == 'cedilha':
        W, H = 22, 14; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        d.rectangle([6 * S, 0, 15 * S, 7 * S], fill=255); d.rectangle([3 * S, 6 * S, W * S, H * S], fill=255)
    a = ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, S * 0.9)
    return np.asarray(Image.fromarray(a, 'F').resize((W, H), Image.BOX), np.float32) > 0.5

def _local(A, it, v):
    c = celula(A, it['r'], v).astype(np.float32)[it['y0']:it['y0'] + it['m'].shape[0], it['x0']:it['x0'] + it['m'].shape[1], :3]
    return c, ndimage.distance_transform_edt(np.pad(it['m'], 1))[1:-1, 1:-1]

def _tira(rgba, pad=3):
    """rgba local (altura da letra, começa em TOPO) -> faixa da altura da célula"""
    h, w = rgba.shape[:2]; out = np.zeros((CH, w + 2 * pad, 4), np.float32); out[TOPO:TOPO + h, pad:pad + w] = rgba; return out

def fonte(A, v, masks):
    """{letra: faixa rgba premult (CH x w)} na cor v; inclui P, R, H montadas e as peças de acento"""
    G = letras(A); bg = fundo(A, v, masks); bgc = bg[:, 360].astype(np.float32)
    T = tabela(A, G, v)
    outc = np.array([celula(A, 0, v)[33, 250, :3]], np.float32)[0]
    F = {}
    for ch, its in G.items():
        it = its[0]; F[ch] = _faixa(A, it, v, bgc, np.r_[outc, 255])[0]
    pega = lambda c: G[c][0]
    B_, F_, A_, U_ = pega('B'), pega('F'), pega('A'), pega('U')
    Bc, Bd = _local(A, B_, v); Fc, Fd = _local(A, F_, v); Ac, Ad = _local(A, A_, v); Uc, Ud = _local(A, U_, v)
    G2 = {k: [dict(m=x[0]['m'])] for k, x in G.items()}; constroi(G2)
    yc = _corte_B(B_['m'])
    def junta(novo, partes):
        h, w = novo.shape; rgb = np.zeros((h, w, 3), np.float32); d = np.zeros((h, w), np.float32)
        for (c, dd, r0, r1) in partes:
            ww = min(w, c.shape[1]); rgb[r0:r1, :ww] = c[r0:r1, :ww]; d[r0:r1, :ww] = dd[r0:r1, :ww]
        return _tira(_hibrida(T, novo, rgb, d, TOPO))
    P = G2['P'][0]['m']; R = G2['R'][0]['m']; H = G2['H'][0]['m']
    F['P'] = junta(P, [(Bc, Bd, 0, yc), (Fc, Fd, yc, P.shape[0])])
    F['R'] = junta(R, [(Bc, Bd, 0, yc), (Ac, Ad, yc, R.shape[0])])
    F['H'] = junta(H, [(Uc, Ud, 0, H.shape[0])])
    F['_T'] = T; F['_bg'] = bg
    return F

def palavra2(F, texto, cx=360, maxw=560, esp=20, gap=-1):
    """monta na largura natural numa camada larga e comprime na horizontal só se passar de maxw"""
    bg = F['_bg']; T = F['_T']; pecas = []; x = 0.0
    for c in texto:
        if c == ' ': x += esp; continue
        b, ac = ACENTOS.get(c, (c, None)); t = F[b]; pecas.append([t, x, ac]); x += t.shape[1] - 6 + gap
    W = int(np.ceil(x - gap)) + 8
    can = np.zeros((CH, W + 8, 4), np.float32)
    def comp(rgba, ox, oy=0):
        ox = int(round(ox)); h, w = rgba.shape[:2]
        reg = can[oy:oy + h, ox:ox + w]; a = rgba[:reg.shape[0], :reg.shape[1], 3:4]
        reg[...] = rgba[:reg.shape[0], :reg.shape[1]] + reg * (1 - a)
    for t, px, ac in pecas:
        comp(t, 4 + px - 3)
        if ac:
            wl = t.shape[1] - 6; am = acento2(ac, wl)
            rg = _hibrida(T, am, np.zeros(am.shape + (3,), np.float32), np.zeros(am.shape, np.float32), TOPO + 4)
            ay = (TOPO - 2 - am.shape[0]) if ac != 'cedilha' else 109
            ax = px + wl / 2 - am.shape[1] / 2 + (2 if ac == 'agudo' else 0)
            comp(rg, 4 + ax, ay)
    largura = x - gap; sx = min(1.0, maxw / largura)
    if sx < 1.0:
        nw = max(1, int(round(can.shape[1] * sx)))
        can = np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(can[..., i]), 'F').resize((nw, CH), Image.BICUBIC), np.float32) for i in range(4)], -1)
        can[..., 3] = np.clip(can[..., 3], 0, 1); can[..., :3] = np.clip(can[..., :3], 0, 255 * can[..., 3:4])
    out = np.zeros((CH, CW, 4), np.float32); ox = int(round(cx - (4 + largura / 2) * sx))
    out[:, ox:ox + can.shape[1]] = can[:, :CW - ox]
    a = out[..., 3:4]; res = bg.astype(np.float32).copy(); res[..., :3] = out[..., :3] + res[..., :3] * (1 - a)
    return np.clip(res, 0, 255).astype(np.uint8), largura * sx
