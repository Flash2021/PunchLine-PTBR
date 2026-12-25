"""Letras animadas soltas (ui_ita_start: "Trick / Start!", "Trick Chain / Start!"; ui_achieved_lv: "Level Up",
"Order Complete"). Cada letra é uma peça no .anm com dezenas de quadros-chave. Mantemos o número de peças: cada peça
passa a levar um grupo de letras PT (1 ou mais), cada letra na cor da sequência original da palavra; o atlas é
reorganizado no espaço das letras antigas (e áreas vazias) e todos os quadros de cada peça são remapeados
(mesmo movimento relativo, caixa nova).
Letras: as das duas texturas (mesma família gorda); as que faltam são montadas de peças delas (u, b, g, s, V, N, M, í, ã)."""
import os, sys, struct, collections
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import anm, txp

SS = 4
ITA = {(1008, 880): 'T', (1104, 880): 'r', (1176, 880): 'i', (1224, 880): 'c', (1320, 880): 'k', (1416, 880): 'S', (1504, 880): 't',
       (1008, 1000): 'S', (1112, 1000): 't', (1184, 1000): 'a', (1280, 1000): 'r', (1360, 1000): 't', (1432, 1000): '!',
       (1008, 1120): 'T', (1096, 1120): 'i', (1144, 1120): 'k', (1232, 1120): 'C', (1336, 1120): 'h', (1424, 1120): 'i',
       (1472, 1120): 't', (1536, 1120): '!',
       (1008, 1224): 'r', (1080, 1224): 'c', (1168, 1224): 'a', (1256, 1224): 'n', (1344, 1224): 'a', (1432, 1224): 'r'}
ACH = {(112, 224): 'L', (200, 248): 'e', (288, 248): 'v', (384, 248): 'e', (472, 224): 'l', (520, 224): 'U', (632, 224): 'p',
       (728, 224): 'O', (808, 224): 'd', (888, 224): 'C', (968, 224): 'm', (1048, 224): 'p', (1128, 224): 'l', (1160, 224): 't',
       (1208, 224): 'r', (1256, 224): 'e', (1320, 224): 'r', (1296, 576): 'o', (1360, 576): 'e', (1424, 576): 'e'}
DESC = set('pgq')

def carrega(nome):
    _, o = txp.abre(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp')); t = txp.texturas(o)[0]
    return np.asarray(txp.imagem(o, t).convert('RGBA')).copy(), t['nome']

def slots(nome, mapa, cortes):
    """peças de letra agrupadas por (animação, uv): caixa de repouso (moda), registros, letra"""
    d = open(os.path.join(R, 'extraido/anm', nome + '.anm'), 'rb').read(); P = anm.pecas2(d)
    S = collections.OrderedDict()
    for o, t, uv, v, c in P:
        if uv[:2] not in mapa: continue
        a = sum(o >= x for x in cortes)
        S.setdefault((a, uv), dict(uv=uv, ch=mapa[uv[:2]], anim=a, recs=[], cnt=collections.Counter()))
        S[(a, uv)]['recs'].append((o, v))
        if any(v): S[(a, uv)]['cnt'][(min(v[:4]), max(v[:4]), min(v[4:]), max(v[4:]))] += 1
    for s in S.values(): s['box'] = s['cnt'].most_common(1)[0][0]
    return d, S

def palavras(S):
    """agrupa as peças em palavras: mesma animação, mesma faixa vertical, vizinhas em x"""
    out = []
    por = collections.defaultdict(list)
    for k, s in S.items(): por[s['anim']].append(k)
    for a, ks in por.items():
        ks.sort(key=lambda k: S[k]['box'][3])                 # pela base
        linhas = []
        for k in sorted(ks, key=lambda k: (S[k]['box'][3] // 80, S[k]['box'][0])):
            b = S[k]['box']
            for L in linhas:
                lb = S[L[-1]]['box']
                if abs(lb[3] - b[3]) < 40 and 0 <= b[0] - lb[1] < 60 or (abs(lb[3] - b[3]) < 40 and b[0] - lb[1] < 0 and b[0] > lb[0]):
                    L.append(k); break
            else: linhas.append([k])
        for L in linhas: L.sort(key=lambda k: S[k]['box'][0]); out.append(L)
    return out

# ---------------------------------------------------------------- banco de letras
class Banco:
    def __init__(self):
        self.g = {}          # ch -> dict(m=float mask, base=linha de base na máscara, cap=altura de maiúscula da fonte)

    def amostra(self, img, S, palavra, cap_fonte):
        k0 = palavra[0]; sc = (S[k0]['box'][1] - S[k0]['box'][0]) / (S[k0]['uv'][2] - S[k0]['uv'][0])
        bases = []
        for k in palavra:
            s = S[k]; u0, v0, u1, v1 = s['uv']; A = img[v0:v1, u0:u1, 3].astype(np.float32) / 255
            ys = np.where(A.max(1) > 0.5)[0]
            if s['ch'] not in DESC: bases.append(s['box'][2] + (ys.max() + 1) * sc)
        Yb = np.median(bases)
        for k in palavra:
            s = S[k]; ch = s['ch']
            if ch in self.g: continue
            u0, v0, u1, v1 = s['uv']; A = img[v0:v1, u0:u1, 3].astype(np.float32) / 255
            ys, xs = np.where(A > 0.02); a, b, e, f = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            base = (Yb - s['box'][2]) / sc - a
            self.g[ch] = dict(m=A[a:b, e:f], base=base, cap=cap_fonte)

    def norm(self, ch, cap):
        """máscara na escala da maiúscula 'cap'"""
        g = self.g[ch]; k = cap / g['cap']; m = g['m']
        if abs(k - 1) < 1e-3: return m, g['base']
        h, w = m.shape; W, H = max(1, round(w * k)), max(1, round(h * k))
        return np.asarray(Image.fromarray(m).resize((W, H), Image.LANCZOS)).clip(0, 1), g['base'] * H / h

def _desenha(w, h, fn):
    U = Image.new('F', (w * SS, h * SS), 0); fn(ImageDraw.Draw(U), SS)
    return np.asarray(U.resize((w, h), Image.BOX), np.float32).clip(0, 1)

def _haste(b):
    m = b.g['l']['m']; return float(np.median((m > 0.5).sum(1)[m.shape[0] // 4: 3 * m.shape[0] // 4]))

def constroi(b):
    """letras que faltam, feitas das letras do banco"""
    g = b.g; cap = g['T']['cap']
    def put(ch, m, base, cap_=None): g[ch] = dict(m=m.astype(np.float32), base=base, cap=cap_ or cap)
    n = g['n']; put('u', np.rot90(n['m'], 2), n['base'], n['cap'])
    if 'p' in g:
        p = g['p']; m = p['m']; xh = p['base']
        bm = np.flipud(m); put('b', bm, bm.shape[0], p['cap'])         # p de cabeça pra baixo = b
        q = np.fliplr(m)
        # g de um andar: q sem a ponta da haste + gancho = metade de baixo do o
        o, ob = b.norm('o', p['cap'])
        dep = m.shape[0] - xh; ib = int(round(xh))
        G = np.zeros((m.shape[0] + 2, max(q.shape[1], o.shape[1])), np.float32); G[:m.shape[0], :q.shape[1]] = q
        corte = ib + int(dep * 0.30); G[corte:, :] = 0
        G[ib:corte, :q.shape[1]] = q[ib:corte]
        ho = o.shape[0]; meia = o[ho // 2:]
        alvo_h = G.shape[0] - (ib + int(dep * 0.05)); alvo_w = q.shape[1]
        meia = np.asarray(Image.fromarray(meia).resize((alvo_w, max(4, alvo_h)), Image.LANCZOS)).clip(0, 1)
        y0 = G.shape[0] - meia.shape[0]; G[y0:, :alvo_w] = np.maximum(G[y0:, :alvo_w], meia)
        # tira o canto esquerdo de cima do gancho (abre a curva para a esquerda)
        put('g', G, xh, p['cap'])
    S, sb = b.norm('S', cap); xh_ = b.g['e']['base'] * cap / b.g['e']['cap']
    k = (xh_ + 1) / S.shape[0]
    s = np.asarray(Image.fromarray(S).resize((max(1, round(S.shape[1] * k * 1.06)), max(1, round(S.shape[0] * k))), Image.LANCZOS)).clip(0, 1)
    put('s', s, s.shape[0], cap)
    v, vb = b.norm('v', cap)
    V = np.asarray(Image.fromarray(v).resize((round(v.shape[1] * 1.12), round(cap)), Image.LANCZOS)).clip(0, 1)
    put('V', V, V.shape[0], cap)
    T = _haste(b) * cap / b.g['l']['cap']; H = int(round(cap))
    def N_(d, s):
        w = N_.w; t = T
        d.rectangle([0, 0, t * s, H * s], fill=1); d.rectangle([(w - t) * s, 0, w * s, H * s], fill=1)
        d.polygon([(0, 0), (t * 1.25 * s, 0), (w * s, H * s), ((w - t * 1.25) * s, H * s)], fill=1)
    N_.w = int(round(b.norm('U', cap)[0].shape[1] * 1.02)); put('N', _desenha(N_.w, H, N_), H)
    def M_(d, s):
        w = M_.w; t = T; mid = w / 2
        d.rectangle([0, 0, t * s, H * s], fill=1); d.rectangle([(w - t) * s, 0, w * s, H * s], fill=1)
        d.polygon([(0, 0), (t * 1.1 * s, 0), ((mid + t * 0.5) * s, H * 0.80 * s), ((mid - t * 0.5) * s, H * 0.80 * s)], fill=1)
        d.polygon([(w * s, 0), ((w - t * 1.1) * s, 0), ((mid - t * 0.5) * s, H * 0.80 * s), ((mid + t * 0.5) * s, H * 0.80 * s)], fill=1)
    M_.w = int(round(b.norm('U', cap)[0].shape[1] * 1.30)); put('M', _desenha(M_.w, H, M_), H)
    # suaviza os cantos retos das letras desenhadas como as originais (cantos levemente arredondados)
    for ch in 'NM':
        m = g[ch]['m']; g[ch]['m'] = ndimage.gaussian_filter(m, 0.7).clip(0, 1)
    # í: i sem pingo + agudo
    i, ib = b.norm('i', cap); col = (i > 0.5).sum(1); corpo = np.where(col == 0)[0]
    topo = corpo.max() + 1 if len(corpo) else 0          # 1ª linha do corpo (abaixo do pingo)
    body = i[topo:]; ah = topo + 2
    def ag(d, s):
        w = ag.w; d.polygon([(w * 0.30 * s, ah * s), (w * 0.62 * s, ah * s), (w * 1.05 * s, 2 * s), (w * 0.62 * s, 0)], fill=1)
    ag.w = body.shape[1]; A = _desenha(body.shape[1] + 6, ah, ag)
    I = np.zeros((ah + body.shape[0], body.shape[1] + 6), np.float32); I[:ah] = A; I[ah:, :body.shape[1]] = np.maximum(I[ah:, :body.shape[1]], body)
    put('í', I, ib - topo + ah, cap)
    # ã: a + til
    a, ab = b.norm('a', cap); w = a.shape[1]; th = max(3, int(T * 0.62)); alt = int(cap * 0.24)
    def til(d, s):
        pts = [((0.10 + 0.8 * t) * w * s, (alt * 0.5 - np.sin(t * 2 * np.pi) * alt * 0.32) * s) for t in np.linspace(0, 1, 40)]
        d.line(pts, fill=1, width=int(th * s), joint='curve')
        for x, y in (pts[0], pts[-1]): d.ellipse([x - th * s / 2, y - th * s / 2, x + th * s / 2, y + th * s / 2], fill=1)
    Tl = _desenha(w, alt, til); folga = int(cap * 0.07)
    Am = np.zeros((alt + folga + a.shape[0], w), np.float32); Am[:alt] = Tl; Am[alt + folga:] = a
    put('ã', Am, ab + alt + folga, cap)

# ---------------------------------------------------------------- composição
def grupos(texto, n):
    """divide o texto (sem espaços nas pontas) em n grupos contíguos, equilibrando a largura (nº de letras)"""
    chars = list(texto)
    if n >= len(chars): return chars + [''] * (n - len(chars))
    # programação dinâmica: minimiza o maior grupo
    L = len(chars); best = {}
    import functools
    @functools.lru_cache(None)
    def f(i, k):
        if k == 1: return (L - i, ((i, L),))
        res = None
        for j in range(i + 1, L - k + 2):
            sub = f(j, k - 1); c = max(j - i, sub[0])
            if res is None or c < res[0]: res = (c, ((i, j),) + sub[1])
        return res
    return [''.join(chars[a:b]) for a, b in f(0, n)[1]]

def compoe(b, S, palavra, texto, img, cap, cores, aperto, lim=900, _fit=None, cap_r=None, _cap0=None):
    """devolve, por peça: imagem RGBA do grupo, caixa nova (x0,x1,y0,y1) na tela"""
    ks = palavra; sc = (S[ks[0]]['box'][1] - S[ks[0]]['box'][0]) / (S[ks[0]]['uv'][2] - S[ks[0]]['uv'][0])
    # base da palavra na tela e espaço entre letras do original
    bases, xs = [], []
    for k in ks:
        s = S[k]; u0, v0, u1, v1 = s['uv']; A = img[v0:v1, u0:u1, 3] > 127
        ys = np.where(A.max(1))[0]; cs = np.where(A.max(0))[0]
        if s['ch'] not in DESC: bases.append(s['box'][2] + (ys.max() + 1) * sc)
        xs.append((s['box'][0] + cs.min() * sc, s['box'][0] + (cs.max() + 1) * sc))
    Yb = float(np.median(bases)); gaps = [xs[i + 1][0] - xs[i][1] for i in range(len(xs) - 1)]
    gap = float(np.median(gaps)) / sc if gaps else 4.0
    larg_orig = xs[-1][1] - xs[0][0]; cx = (xs[0][0] + xs[-1][1]) / 2 + {'Travessura': -40}.get(texto, 0)      # o olhinho fica por cima, à direita
    letras = texto.replace(' ', ''); esp_antes = set()
    n = 0
    for c in texto:
        if c == ' ': esp_antes.add(n)
        else: n += 1
    gs = grupos(letras, len(ks))
    pos = []; x = 0.0; ci = 0
    for gi, gtxt in enumerate(gs):
        for ch in gtxt:
            if ci in esp_antes: x += cap * 0.28
            m, bl = b.norm(ch, cap); pos.append((gi, ch, m, bl, x, cores[ci % len(cores)])); ci += 1
            x += m.shape[1] + gap
    W = x - gap
    if _fit is None:
        fit = min(1.0, max(larg_orig * aperto, lim) / (W * sc))
        alvo = cap * fit                                   # maiúscula final em px de atlas (escala sc)
        cr = min(alvo, cap_r) if cap_r else alvo
        return compoe(b, S, palavra, texto, img, cr, cores, aperto, lim, fit, cap_r, cap)
    fit = _fit; s_tela = sc * (_cap0 * fit) / cap          # desenhado em 'cap'; tela no tamanho final
    out = {}
    for gi, k in enumerate(ks):
        L = [p for p in pos if p[0] == gi]
        if not L: out[k] = None; continue
        x0 = min(p[4] for p in L); x1 = max(p[4] + p[2].shape[1] for p in L)
        asc = max(p[3] for p in L); desc = max(p[2].shape[0] - p[3] for p in L)
        w = int(np.ceil(x1 - x0)) + 4; h = int(np.ceil(asc + desc)) + 4
        im = np.zeros((h, w, 4), np.float32)
        for _, ch, m, bl, xx, cor in L:
            ox = int(round(xx - x0)) + 2; oy = int(round(asc - bl)) + 2
            a = np.zeros((h, w), np.float32); a[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m
            im[..., :3] = im[..., :3] * (1 - a[..., None]) + np.asarray(cor, np.float32) * a[..., None]
            im[..., 3] = np.maximum(im[..., 3], a)
        rgba = np.dstack([im[..., :3], im[..., 3:] * 255]).clip(0, 255).astype(np.uint8)
        X0 = cx - W * s_tela / 2 + (x0 - 2) * s_tela; Y0 = Yb - (asc + 2) * s_tela
        out[k] = (rgba, (X0, X0 + w * s_tela, Y0, Y0 + h * s_tela))
    return out, fit

# ---------------------------------------------------------------- atlas
def empacota(img, livres_rects, ocupados_rects, imagens):
    """coloca as imagens em áreas livres (alfa 0 e fora de peças usadas) do atlas; devolve uv de cada uma"""
    H, W = img.shape[:2]
    occ = img[..., 3] > 0
    for u0, v0, u1, v1 in ocupados_rects: occ[v0:v1, u0:u1] = True
    for u0, v0, u1, v1 in livres_rects: occ[v0:v1, u0:u1] = False; img[v0:v1, u0:u1] = 0
    occ = ndimage.binary_dilation(occ, iterations=2)
    sat = np.pad(occ.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    def livre(x, y, w, h): return sat[y + h, x + w] - sat[y, x + w] - sat[y + h, x] + sat[y, x] == 0
    uvs = {}
    ordem = sorted(imagens.items(), key=lambda t: -t[1].shape[0] * t[1].shape[1])
    for k, im in ordem:
        h, w = im.shape[:2]; achou = None
        for y in range(0, H - h, 2):
            for x in range(0, W - w, 2):
                if livre(x, y, w, h): achou = (x, y); break
            if achou: break
        if not achou: raise RuntimeError(f'sem espaço no atlas para {k} {w}x{h}')
        x, y = achou; img[y:y + h, x:x + w] = im; occ[max(0, y - 2):y + h + 2, max(0, x - 2):x + w + 2] = True
        sat = np.pad(occ.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        uvs[k] = (x, y, x + w, y + h)
    return uvs

def remapeia(d, S, novos, uvs):
    """reescreve uv e vértices de todos os quadros de cada peça"""
    d = bytearray(d); E = '<' if d[4] == 0 else '>'
    for k, s in S.items():
        bx0, bx1, by0, by1 = s['box']; cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        nv = novos.get(k)
        for o, v in s['recs']:
            if nv is None:
                struct.pack_into(E + '8h', d, o, *([0] * 8)); continue
            (X0, X1, Y0, Y1) = nv[1]; ax = (X1 - X0) / (bx1 - bx0); ay = (Y1 - Y0) / (by1 - by0)
            ncx, ncy = (X0 + X1) / 2, (Y0 + Y1) / 2
            if any(v):
                xs = v[:4]; ys = v[4:]; rcx = (min(xs) + max(xs)) / 2; rcy = (min(ys) + max(ys)) / 2
                nx = [round(ncx + (rcx - cx) + (x - rcx) * ax) for x in xs]
                ny = [round(ncy + (rcy - cy) + (y - rcy) * ay) for y in ys]
                struct.pack_into(E + '8h', d, o, *(nx + ny))
            struct.pack_into(E + '4h', d, o + 16, *uvs[k])
    return bytes(d)
