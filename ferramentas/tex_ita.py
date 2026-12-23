"""Interface do minigame (ui_ita.txp / ita_ui.tga): texto curvo do medidor de Sustalma, Medidor de Excitação
(vertical), Usos Restantes, Mapa. Fonte: grotesca da interface condensada na horizontal (a condensada original
tem as letras grudadas demais para recortar)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, ajuda, tex_ajudas as TA
ORIG = os.path.join(R, 'extraido/steam/_data/ui/ui_ita.txp'); SAI = os.path.join(R, 'saida/_data/ui/ui_ita.txp')
CX, CY = 376.18, 509.45; R_OUT, R_IN, R_BASE = 116, 86, 92.5
TH0, TH1 = np.radians(-183), np.radians(-86)

def branco(a): return (a[..., :3].astype(int).min(-1) > 150) & (a[..., 3] > 120)

def negrito(M, px=1.6):
    """engrossa os traços na horizontal em px pixels (fração = mistura) e um pouco na vertical"""
    M = np.pad(M, ((1, 1), (0, int(np.ceil(px)) + 1))); out = M.copy(); k = 0
    while px > 0:
        f = min(1.0, px); k += 1
        sh = np.zeros_like(M); sh[:, k:] = M[:, :-k]; out = np.maximum(out, sh * f); px -= 1
    up = np.zeros_like(out); up[:-1] = out[1:]; out = np.maximum(out, up * 0.45)
    return np.clip(out[1:-1], 0, 1)

def arco(im, orig, b, log):
    H, W = orig.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - CX, yy - CY); th = np.arctan2(yy - CY, xx - CX)
    zona = (r > R_IN) & (r < R_OUT) & (th > TH0) & (th < TH1)
    txt = branco(orig) & zona
    im[ndimage.binary_dilation(txt, iterations=1) & zona] = (0, 0, 0, 255)
    # u do começo do texto original
    u0 = (th[txt].min() - TH0) * R_BASE
    M, sobe = b.render('Medidor de Sustalma', cap=15, sx=0.74); M = negrito(M, 1.3)
    L = int((TH1 - TH0) * R_BASE) + 2; tira = np.zeros((R_OUT - R_IN + 2, L), np.float32)
    base_row = int(round(R_OUT - R_BASE)); y0 = base_row - sobe; x0 = int(round(u0))
    h, w = M.shape
    if x0 + w > L: log.append('AVISO arco: texto passa do arco')
    tira[y0:y0 + h, x0:x0 + w] = M[:, :L - x0]
    u = (th - TH0) * R_BASE; v = R_OUT - r
    cov = ndimage.map_coordinates(tira, [v[zona], u[zona]], order=1, mode='constant')
    a = np.zeros((H, W), np.float32); a[zona] = cov
    G.pinta(im, a, 0, 0, 0, (255, 255, 255))

def vertical(im, orig, b):
    x0, x1, y0, y1 = 22, 60, 652, 806          # "Boom! Gauge" (lido de baixo para cima); setas acima ficam
    reg = orig[y0:y1, x0:x1]; mk = branco(reg)
    sub = im[y0:y1, x0:x1]; sub[ndimage.binary_dilation(mk, iterations=1)] = (0, 0, 0, 255)
    rot = np.rot90(sub, -1).copy()            # texto na horizontal (topo das letras para cima)
    m = np.rot90(mk, -1); ys, xs = np.where(m)
    M, sobe = b.render('Excitação', cap=int(round((ys.max() - ys.min() + 1) * 0.92)), sx=0.70); M = negrito(M, 2.2)
    if M.shape[1] > rot.shape[1] - 4:
        M, sobe = b.render('Excitação', cap=int(round((ys.max() - ys.min() + 1) * 0.92)), sx=0.70 * (rot.shape[1] - 4) / M.shape[1]); M = negrito(M, 2.2)
    base = ys.max() + 1 - (0 if True else 0)
    G.pinta(rot, M, sobe, int(xs.min()), int(base), (255, 255, 255))
    im[y0:y1, x0:x1] = np.rot90(rot, 1)

def usos(im, orig, b):
    # linha 1: U roxo original + "sos"; linha 2: "Restantes"
    w = branco(orig)
    l1 = (913, 590, 945, 624); l2 = (900, 626, 990, 652)
    for (a0, b0, a1, b1) in (l1, l2):
        reg = w[b0:b1, a0:a1]; im[b0:b1, a0:a1][ndimage.binary_dilation(reg, iterations=1)] = 0
    ys, xs = np.where(w[590:624, 913:945]); base1 = 590 + ys.max() + 1; cap1 = ys.max() - ys.min() + 1
    M, s = b.render('sos', cap=int(cap1 / 0.72), sx=0.74); G.pinta(im, negrito(M, 1.4), s, 913, base1, (255, 255, 255))
    ys, xs = np.where(w[626:652, 900:990]); base2 = 626 + ys.max() + 1 - 0
    M, s = b.render('Restantes', cap=int(round((ys.max() - ys.min() + 1))), sx=0.68); G.pinta(im, negrito(M, 1.4), s, 900 + xs.min(), base2, (255, 255, 255))

def main(prev=None):
    _, o = txp.abre(ORIG); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['ita_ui.tga']).convert('RGBA')).copy(); orig = im.copy()
    b = TA.banco(); log = []
    arco(im, orig, b, log); vertical(im, orig, b); usos(im, orig, b)
    ajuda.refaz(im, orig, (930, 765, 1100, 820), ['Mapa'], b, log, nome='Mapa')
    print('\n'.join(log) if log else 'sem avisos')
    txp.troca(ORIG, SAI, {'ita_ui.tga': Image.fromarray(im)})
    if prev:
        def bgc(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        l = Image.new('RGB', (2 * 1128 + 10, 872)); l.paste(bgc(orig), (0, 0)); l.paste(bgc(im), (1138, 0)); l.save(os.path.join(prev, 'ita_lado.png'))
    print('ok:', SAI)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
