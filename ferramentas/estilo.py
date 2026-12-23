"""Estilo copiado do original pixel a pixel (vem do projeto Akiba, tex_jobs.copia_estilo)."""
import numpy as np
from PIL import Image

def copia_estilo(O, om, M, G=24, nb=40, SS=3):
    """estilo copiado do original pixel a pixel: cada pixel novo recebe a cor/alfa médios dos pixels originais
    na mesma altura relativa da maiúscula e na mesma distância (com sinal) da borda do preenchimento.
    Calcula em supersampling (SS) para o contorno sair liso. O: RGBA original (float), om: máscara do
    preenchimento original, M: cobertura nova (0..1). Devolve RGBA com margem G."""
    import numpy as np
    from scipy import ndimage
    def up(a): return ndimage.zoom(a, SS, order=1)
    def sdist(m):
        b = m > 0.5
        return (np.where(b, ndimage.distance_transform_edt(b) - 0.5, -(ndimage.distance_transform_edt(~b) - 0.5))) / SS
    def faixa(m):   # topo/base da maiúscula (ignora acentos e pontas)
        p = (m > 0.5).sum(1); r = np.where(p > 0.25 * p.max())[0]; return r[0], r[-1] + 1
    ND = int(2 * G * 6); off = 2 * G
    def idx(d, m):
        t0, t1 = faixa(m); yy = np.arange(m.shape[0])[:, None] + np.zeros(m.shape)
        yb = np.clip(((yy - t0) / max(1, t1 - t0) * nb).astype(int), 0, nb - 1)
        return yb, np.clip(np.round(d * 2).astype(int) + off, 0, ND - 1)
    # tabela a partir do original
    oms = up(om); Os = np.stack([up(O[..., c]) for c in range(4)], -1)
    yo, dq = idx(sdist(oms), oms)
    a = np.clip(Os[..., 3:4], 0, 255) / 255.0; pm = np.concatenate([Os[..., :3] * a, a], -1)
    acc = np.zeros((nb, ND, 4)); cnt = np.zeros((nb, ND))
    np.add.at(acc, (yo, dq), pm); np.add.at(cnt, (yo, dq), 1)
    acc = ndimage.gaussian_filter1d(acc, 1.0, axis=0); cnt = ndimage.gaussian_filter1d(cnt, 1.0, axis=0)
    # distâncias que faltam numa linha: preenche com a mais próxima que existe (dentro: a mais funda)
    for y in range(nb):
        ok = np.where(cnt[y] > 1e-3)[0]
        if not len(ok): continue
        near = ok[np.abs(np.arange(ND)[:, None] - ok[None]).argmin(1)]
        acc[y] = acc[y, near] * (cnt[y, near] > 0)[:, None]; cnt[y] = cnt[y, near]
        # fora do alcance do brilho original: transparente
        lo = ok.min(); acc[y, :lo] = 0; cnt[y, :lo] = 1
    tab = acc / np.maximum(cnt, 1e-9)[..., None]
    # novo
    Ms = up(np.pad(M, G)); yn, dn = idx(sdist(Ms), Ms)
    out = tab[yn, dn]                                     # pré-multiplicado, em SS
    h, w = out.shape[0] // SS, out.shape[1] // SS
    out = out[:h * SS, :w * SS].reshape(h, SS, w, SS, 4).mean((1, 3))
    al = np.clip(out[..., 3], 0, 1); rgb = np.where(al[..., None] > 0, out[..., :3] / np.maximum(al, 1e-6)[..., None], 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA')


def _cols(m, minw=3):
    c = (m > 0.3).any(0); segs = []; s = None
    for x, v in enumerate(list(c) + [False]):
        if v and s is None: s = x
        if not v and s is not None:
            if x - s >= minw: segs.append((s, x))
            s = None
    return segs

def _faixa(m):
    p = (m > 0.5).sum(1); r = np.where(p > 0.25 * p.max())[0]; return r[0], r[-1] + 1

def estilo_letras(origs, M, pos, G=10, SS=3, ny=24, nx=10):
    """estilo por letra: cada pixel novo recebe a cor/alfa médios dos pixels originais com a mesma
    (altura relativa na maiúscula, posição horizontal relativa dentro da letra, distância com sinal da borda).
    origs: lista de (RGBA float HxWx4, máscara do preenchimento) — palavras originais na MESMA escala do novo.
    M: cobertura nova (0..1); pos: [(x0, x1)] de cada letra nova em px de M. Devolve RGBA (PIL) com margem G."""
    from scipy import ndimage
    up = lambda a: ndimage.zoom(a, SS, order=1)
    def sdist(m):
        b = m > 0.5
        return np.where(b, ndimage.distance_transform_edt(b) - 0.5, -(ndimage.distance_transform_edt(~b) - 0.5)) / SS
    ND = 4 * G * 2 + 1; off = 4 * G
    def idx(m, segs):
        t0, t1 = _faixa(m); H, W = m.shape
        yy = np.arange(H)[:, None] * np.ones((1, W)); yb = np.clip(((yy - t0) / max(1, t1 - t0) * ny).astype(int), 0, ny - 1)
        # cada coluna pertence à letra mais próxima
        cx = np.array([(a + b) / 2 for a, b in segs]); xs = np.arange(W)
        dono = np.abs(xs[:, None] - cx[None]).argmin(1)
        a_ = np.array([segs[k][0] for k in dono]); b_ = np.array([segs[k][1] for k in dono])
        rx = np.clip(((xs - a_) / np.maximum(1, b_ - a_) * nx).astype(int), 0, nx - 1)
        xb = np.ones((H, 1), int) * rx[None]
        d = sdist(m); dq = np.clip(np.round(d * 4).astype(int) + off, 0, ND - 1)
        return yb, xb, dq
    acc = np.zeros((ny, nx, ND, 4)); cnt = np.zeros((ny, nx, ND))
    for O, om in origs:
        oms = up(om); Os = np.stack([up(O[..., c]) for c in range(4)], -1)
        segs = [(a, b) for a, b in _cols(oms, 3 * SS)]
        yb, xb, dq = idx(oms, segs)
        al = np.clip(Os[..., 3:4], 0, 255) / 255.0; pm = np.concatenate([Os[..., :3] * al, al], -1)
        np.add.at(acc, (yb, xb, dq), pm); np.add.at(cnt, (yb, xb, dq), 1)
    # preenche buracos: primeiro vizinhos em y/x, depois a distância mais próxima
    acc = ndimage.gaussian_filter(acc, (0.7, 0.7, 0.6, 0)); cnt = ndimage.gaussian_filter(cnt, (0.7, 0.7, 0.6))
    for y in range(ny):
        for x in range(nx):
            ok = np.where(cnt[y, x] > 1e-3)[0]
            if not len(ok): continue
            near = ok[np.abs(np.arange(ND)[:, None] - ok[None]).argmin(1)]
            acc[y, x] = acc[y, x, near]; cnt[y, x] = cnt[y, x, near]
            lo = ok.min(); acc[y, x, :lo] = 0; cnt[y, x, :lo] = 1
    tab = acc / np.maximum(cnt, 1e-9)[..., None]
    Mp = np.pad(M, G); Ms = up(Mp)
    segs = [(int((a + G) * SS), int((b + G) * SS)) for a, b in pos]
    yb, xb, dq = idx(Ms, segs)
    out = tab[yb, xb, dq]
    h, w = out.shape[0] // SS, out.shape[1] // SS
    out = out[:h * SS, :w * SS].reshape(h, SS, w, SS, 4).mean((1, 3))
    al = np.clip(out[..., 3], 0, 1); rgb = np.where(al[..., None] > 0, out[..., :3] / np.maximum(al, 1e-6)[..., None], 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA')

def com_campo(lay, O, om, M, G, borda=1.0, larg=2.0):
    """troca a cor do miolo pelo campo de cor da palavra original (mesma célula), esticado na largura nova.
    lay: RGBA (PIL) de copia_estilo/estilo_letras (margem G); O/om: original e máscara; M: cobertura nova."""
    from scipy import ndimage
    L = np.asarray(lay).astype(np.float32).copy()
    dent = (om > 0.9) & (ndimage.distance_transform_edt(om > 0.5) > 1.5)
    _, (iy, ix) = ndimage.distance_transform_edt(~dent, return_indices=True)
    campo = O[..., :3][iy, ix]
    campo = np.stack([ndimage.gaussian_filter(campo[..., c], 1.2) for c in range(3)], -1)
    # caixas: tinta original x tinta nova (a faixa da maiúscula define y; x esticado)
    def caixa(m):
        ys = np.where((m > 0.5).sum(1) > 0.25 * (m > 0.5).sum(1).max())[0]; xs = np.where((m > 0.5).any(0))[0]
        return xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    ox0, ox1, oy0, oy1 = caixa(om)
    Mp = np.pad(M, G); nx0, nx1, ny0, ny1 = caixa(Mp)
    H, W = Mp.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = (xx - nx0) / max(1, nx1 - nx0) * (ox1 - ox0) + ox0
    sy = (yy - ny0) / max(1, ny1 - ny0) * (oy1 - oy0) + oy0
    cor = np.stack([ndimage.map_coordinates(campo[..., c], [np.clip(sy, 0, O.shape[0] - 1), np.clip(sx, 0, O.shape[1] - 1)], order=1) for c in range(3)], -1)
    d = ndimage.distance_transform_edt(Mp > 0.5)
    w = np.clip((d - borda) / larg, 0, 1)[..., None]
    L[:H, :W, :3] = w * cor + (1 - w) * L[:H, :W, :3]
    return Image.fromarray(np.clip(L, 0, 255).astype(np.uint8), 'RGBA')

def estilo_bisel(origs, M, G=10, SS=3, na=24, dmax=12):
    """chanfro com luz: cor/alfa médios por (distância com sinal da borda, direção da borda).
    origs: [(RGBA float, máscara)] do mesmo estilo e escala; M: cobertura nova. Devolve RGBA (PIL) com margem G."""
    from scipy import ndimage
    up = lambda a: ndimage.zoom(a, SS, order=1)
    def campos(m):
        b = m > 0.5
        sd = np.where(b, ndimage.distance_transform_edt(b) - 0.5, -(ndimage.distance_transform_edt(~b) - 0.5)) / SS
        s = ndimage.gaussian_filter(sd, 1.5 * SS)
        gy, gx = np.gradient(s); ang = np.arctan2(gy, gx)
        ab = ((ang + np.pi) / (2 * np.pi) * na).astype(int) % na
        db = np.clip(np.round(sd * 4).astype(int) + 4 * dmax, 0, 8 * dmax)
        return db, ab
    ND = 8 * dmax + 1
    acc = np.zeros((ND, na, 4)); cnt = np.zeros((ND, na))
    for O, om in origs:
        oms = up(om); Os = np.stack([up(O[..., c]) for c in range(4)], -1)
        db, ab = campos(oms)
        al = np.clip(Os[..., 3:4], 0, 255) / 255.0; pm = np.concatenate([Os[..., :3] * al, al], -1)
        np.add.at(acc, (db, ab), pm); np.add.at(cnt, (db, ab), 1)
    # suaviza em ângulo (circular) e preenche distâncias vazias pela mais próxima
    acc = ndimage.gaussian_filter1d(acc, 0.8, axis=1, mode='wrap'); cnt = ndimage.gaussian_filter1d(cnt, 0.8, axis=1, mode='wrap')
    for a in range(na):
        ok = np.where(cnt[:, a] > 1e-3)[0]
        near = ok[np.abs(np.arange(ND)[:, None] - ok[None]).argmin(1)]
        acc[:, a] = acc[near, a]; cnt[:, a] = cnt[near, a]
        acc[:ok.min(), a] = 0; cnt[:ok.min(), a] = 1
    tab = acc / np.maximum(cnt, 1e-9)[..., None]
    Ms = up(np.pad(M, G)); db, ab = campos(Ms)
    out = tab[db, ab]
    h, w = out.shape[0] // SS, out.shape[1] // SS
    out = out[:h * SS, :w * SS].reshape(h, SS, w, SS, 4).mean((1, 3))
    al = np.clip(out[..., 3], 0, 1); rgb = np.where(al[..., None] > 0, out[..., :3] / np.maximum(al, 1e-6)[..., None], 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA')
