"""Seleção de episódio (ui_chapter.txp / episode_001.tga): STORY SELECT -> EPISÓDIOS, "Episode N" -> "Episódio N"
(números originais), SELECT -> ESCOLHA."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, titulos_tela as TT, cabecalho as C

def disco(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + r

def pilulas(im, orig, b):
    A = orig.astype(np.int32)
    pill = (A[..., 3] > 200) & (A[..., 2] < 140) & (A[..., 1] > 180)
    lab, n = ndimage.label(pill)
    rects = sorted([(o[1].start, o[0].start, o[1].stop, o[0].stop) for o in ndimage.find_objects(lab) if o and (o[1].stop - o[1].start) > 200])
    for x0, y0, x1, y1 in rects:
        reg = A[y0:y1, x0:x1]
        dentro = np.zeros(reg.shape[:2], bool); dentro[4:-4, 18:-18] = True
        txt = (reg[..., 2] > 150) & dentro
        fill = txt & (reg[..., 1] > 215)
        lab2, n2 = ndimage.label(ndimage.binary_dilation(txt, iterations=1))
        objs = sorted([(o, i + 1) for i, o in enumerate(ndimage.find_objects(lab2)) if o], key=lambda t: t[0][1].start)
        # separa "Episode" dos números pelo maior vão
        xs = [(o[1].start, o[1].stop, k) for o, k in objs]
        gaps = [xs[i + 1][0] - xs[i][1] for i in range(len(xs) - 1)]; corte = int(np.argmax(gaps)) + 1
        digs = [k for _, _, k in xs[corte:]]
        dm = np.isin(lab2, digs)
        ys, xx = np.where(dm); dy0, dy1, dx0, dx1 = ys.min(), ys.max() + 1, xx.min(), xx.max() + 1
        cov_f = np.clip((reg[..., 1] - 200) / 40.0, 0, 1) * (reg[..., 2] > 150)
        dig = (cov_f * dm)[dy0:dy1, dx0:dx1]
        cor_f = tuple(int(c) for c in np.median(reg[..., :3][fill], 0))
        cont = (reg[..., 2] > 150) & (reg[..., 1] < 200) & dentro
        cor_c = tuple(int(c) for c in np.median(reg[..., :3][cont], 0)) if cont.any() else (176, 155, 200)
        E = objs[0][0]; fe = fill[:, E[1].start:E[1].stop]; ye = np.where(fe.any(1))[0]
        cap = int(ye.max() - ye.min() + 1); base = int(ye.max() + 1)          # altura do miolo do E
        w_en = xs[corte - 1][1] - xs[0][0] - 2                                   # largura do "Episode" original
        Men, _ = b.render('Episode', cap=cap); cap = max(10, int(round(cap * w_en / Men.shape[1])))
        sub = im[y0:y1, x0:x1]
        G.inpinta(sub, (0, 0, sub.shape[1], sub.shape[0]), ndimage.binary_dilation(txt, iterations=2) & dentro, raio=4)
        M, s = b.render('Episódio', cap=cap)
        esp = int(round(cap * 0.30)); W = M.shape[1] + esp + dig.shape[1]
        disp = (x1 - x0) - 44
        if W > disp:
            M, s = b.render('Episódio', cap=cap, sx=max(0.82, (disp - esp - dig.shape[1]) / M.shape[1])); W = M.shape[1] + esp + dig.shape[1]
        xa = int(round((x1 - x0) / 2 - W / 2))
        tudo = np.zeros(sub.shape[:2], np.float32)
        def poe(g, yy, xx):
            h, w = g.shape; ya, xb_ = max(0, yy), max(0, xx); yb, xe = min(tudo.shape[0], yy + h), min(tudo.shape[1], xx + w)
            tudo[ya:yb, xb_:xe] = np.maximum(tudo[ya:yb, xb_:xe], g[ya - yy:yb - yy, xb_ - xx:xe - xx])
        yd = np.where(dig.max(1) > 0.5)[0]; base = dy0 + int(yd.max()) + 1     # mesma linha de base dos números
        poe(M, base - s, xa); poe(dig, dy0, xa + M.shape[1] + esp)
        G.pinta(sub, ndimage.grey_dilation(tudo, footprint=disco(1)), 0, 0, 0, cor_c)
        G.pinta(sub, tudo, 0, 0, 0, cor_f)

def cabecalho(im, orig):
    f, Gb = TT.fonte_lilas()
    TT.escreve(im, f, Gb, 'EPISÓDIOS', (0, 0, 912, 125), 88, alinha='centro', base=105, maxw=880)

def aplica(im, orig, b, bc):
    import tex_condensada as TC
    cabecalho(im, orig); pilulas(im, orig, b); TC.select(im, orig, (314, 620, 410, 661), True, bc)
