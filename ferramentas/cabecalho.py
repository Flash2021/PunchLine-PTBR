"""Fonte dos títulos de tela (MUSIC, PANTS GALLERY, CHAPTER SELECT, CONFIG): letras opacas com degradê/bisel e
sombra suave. Letras existentes = pixels originais (corpo); letras que faltam = silhueta da mesma família
(botões do menu) pintada pela tabela cor[y relativo, distância à borda] das letras originais.
Sombra de todas as letras = modelo ajustado (desfoque + deslocamento) da sombra original."""
import numpy as np
from scipy import ndimage, optimize
from PIL import Image

def corpo_padrao(A): return (A[..., 3] > 200) & (A[..., :3].astype(int).max(-1) > 120)

class Fonte:
    def __init__(self):
        self.L = {}; self.amostras = []

    def amostra(self, A, box, texto, corpo=corpo_padrao):
        x0, y0, x1, y1 = box; R = np.asarray(A)[y0:y1, x0:x1].copy()
        c = corpo(R); lab, n = ndimage.label(c)
        objs = sorted([(o, i + 1) for i, o in enumerate(ndimage.find_objects(lab)) if o and (o[0].stop - o[0].start) > 0.5 * R.shape[0] * 0.5],
                      key=lambda t: t[0][1].start)
        chs = [ch for ch in texto if ch != ' ']
        if len(objs) != len(chs): raise ValueError(f'{texto}: {len(objs)} letras achadas')
        for ch, (o, k) in zip(chs, objs):
            m = lab == k
            ys, xs = np.where(m); a, b, e, f = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            self.L.setdefault(ch, []).append(dict(m=m[a:b, e:f], rgb=R[a:b, e:f, :3].astype(np.float32), H=b - a, w=f - e))
        self.amostras.append((R, c, lab))

    def H(self): return int(np.median([v[0]['H'] for v in self.L.values()]))

    def tabela(self, nbins_y=64, dmax=30):
        soma = np.zeros((nbins_y, dmax * 2 + 1, 3)); n = np.zeros((nbins_y, dmax * 2 + 1))
        for its in self.L.values():
            for it in its:
                m = it['m']; d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
                k = np.clip(np.round(d * 2).astype(int), 0, dmax * 2)
                yb = np.clip((np.arange(m.shape[0]) / m.shape[0] * nbins_y).astype(int), 0, nbins_y - 1)[:, None] + np.zeros_like(k)
                np.add.at(soma, (yb[m], k[m]), it['rgb'][m]); np.add.at(n, (yb[m], k[m]), 1)
        ok = n > 0; T = np.zeros_like(soma); T[ok] = soma[ok] / n[ok][:, None]
        _, (iy, ix) = ndimage.distance_transform_edt(~ok, return_indices=True)
        self.T = T[iy, ix]; return self.T

    def sombra(self):
        """ajusta alfa_sombra = k * gauss(corpo deslocado de (dy,dx), sigma) fora do corpo; cor da sombra"""
        R, c, lab = self.amostras[0]
        a = R[..., 3].astype(np.float32) / 255; fora = ~ndimage.binary_dilation(c, iterations=2)
        cor = np.median(R[..., :3][fora & (a > 0.2)], 0) if (fora & (a > 0.2)).any() else np.array([0, 0, 0])
        def erro(p):
            dy, dx, s, k = p
            g = ndimage.gaussian_filter(ndimage.shift(c.astype(np.float32), (dy, dx), order=1), max(0.3, s)) * k
            return ((g - a)[fora] ** 2).mean()
        best = min(((erro((dy, dx, s, k)), (dy, dx, s, k)) for dy in (0, 2, 4, 6) for dx in (0, 2, 4, 6) for s in (2, 4, 6) for k in (0.5, 0.8)))
        r = optimize.minimize(erro, best[1], method='Nelder-Mead', options=dict(maxiter=120, xatol=0.1, fatol=1e-6))
        self.p_sombra = r.x; self.cor_sombra = cor; return r.x, cor

    def pinta(self, m, base_rgb=None):
        """corpo de uma silhueta pela tabela (ou pelos pixels originais, se base_rgb dado com a mesma silhueta)"""
        if base_rgb is not None: return base_rgb
        d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; T = self.T
        k = np.clip(np.round(d * 2).astype(int), 0, T.shape[1] - 1)
        yb = np.clip((np.arange(m.shape[0]) / m.shape[0] * T.shape[0]).astype(int), 0, T.shape[0] - 1)[:, None] + np.zeros_like(k)
        return T[yb, k]

def suaviza(m, s=0.8):
    g = ndimage.gaussian_filter(m.astype(np.float32), s); return g

def compoe(fonte, itens, H_alvo, gap, esp, sx=1.0):
    """itens: lista de ('l', dict(m, rgb|None)) / ('esp',) / ('ac', dict(m), dx, dy relativos à letra anterior).
    Devolve rgba float (premult) do texto com sombra, e a largura."""
    k = H_alvo / fonte.H()
    pecas = []; x = 0.0; ult = None
    for it in itens:
        if it[0] == 'esp': x += esp * k; continue
        if it[0] == 'l':
            d = it[1]; m = d['m']; w = max(1, int(round(m.shape[1] * k * sx))); h = max(1, int(round(m.shape[0] * k)))
            rgb = d['rgb'] if d.get('rgb') is not None else fonte.pinta(m)
            mm = np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((w, h), Image.LANCZOS), np.float32)
            cc = np.stack([np.asarray(Image.fromarray(rgb[..., i].astype(np.float32), 'F').resize((w, h), Image.LANCZOS), np.float32) for i in range(3)], -1)
            pecas.append((x, H_alvo - h, np.clip(mm, 0, 1), cc)); ult = (x, w, H_alvo - h); x += w + gap * k
        elif it[0] == 'ac':
            d = it[1]; m = d['m']; w = max(1, int(round(m.shape[1] * k * sx))); h = max(1, int(round(m.shape[0] * k)))
            rgb = fonte.pinta(m)
            mm = np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((w, h), Image.LANCZOS), np.float32)
            cc = np.stack([np.asarray(Image.fromarray(rgb[..., i].astype(np.float32), 'F').resize((w, h), Image.LANCZOS), np.float32) for i in range(3)], -1)
            lx, lw, ly = ult; pecas.append((lx + lw / 2 - w / 2 + it[2] * k, ly - h - it[3] * k, np.clip(mm, 0, 1), cc))
    W = int(np.ceil(x - gap * k)) + 40; top = int(min(0, min(p[1] for p in pecas))); Hh = H_alvo - top + 30
    corpo = np.zeros((Hh, W)); cor = np.zeros((Hh, W, 3))
    for px, py, mm, cc in pecas:
        xi, yi = int(round(px)) + 10, int(round(py)) - top + 10; h, w = mm.shape
        reg = corpo[yi:yi + h, xi:xi + w]; a = mm[:reg.shape[0], :reg.shape[1]]
        cor[yi:yi + h, xi:xi + w] = cc[:reg.shape[0], :reg.shape[1]] * a[..., None] + cor[yi:yi + h, xi:xi + w] * (1 - a[..., None])
        corpo[yi:yi + h, xi:xi + w] = a + reg * (1 - a)
    dy, dx, s, kk = fonte.p_sombra
    sh = np.clip(ndimage.gaussian_filter(ndimage.shift((corpo > 0.5).astype(np.float32), (dy * k, dx * k), order=1), max(0.3, s * k)) * kk, 0, 1)
    sh = sh * (1 - corpo)
    rgba = np.zeros((Hh, W, 4), np.float32)
    rgba[..., :3] = cor * corpo[..., None] + fonte.cor_sombra * sh[..., None]
    rgba[..., 3] = corpo + sh
    return rgba, 10 - 0, 10 - top, x - gap * k     # imagem, origem x, y do topo das letras, largura

def cola(im, rgba, ox, oy):
    """compõe rgba premultiplicado sobre im (uint8 rgba) na posição (ox, oy) da origem"""
    h, w = rgba.shape[:2]; H, W = im.shape[:2]
    xa, ya = max(0, ox), max(0, oy); xb, yb = min(W, ox + w), min(H, oy + h)
    src = rgba[ya - oy:yb - oy, xa - ox:xb - ox]; dst = im[ya:yb, xa:xb].astype(np.float32)
    a = src[..., 3:4]; da = dst[..., 3:4] / 255
    oa = a + da * (1 - a)
    rgb = (src[..., :3] + dst[..., :3] * da * (1 - a)) / np.maximum(oa, 1e-6)
    im[ya:yb, xa:xb] = np.concatenate([np.clip(rgb, 0, 255), np.clip(oa * 255, 0, 255)], -1).astype(np.uint8)
