"""Tela de capítulos (ui_chapter.txp / chapter_002.tga): tudo na vertical (gira, edita, desgira).
CHAPTER SELECT -> CAPÍTULOS; abas Chapter1..4 -> Capítulo 1..4 (dígitos originais); barras de ajuda."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, ajuda, tex_ajudas as TA, titulos_tela as TT, cabecalho as C

def gira(im, x0, x1, y0, y1): return np.rot90(im[y0:y1, x0:x1], 1).copy()
def desgira(im, rot, x0, x1, y0, y1): im[y0:y1, x0:x1] = np.rot90(rot, -1)

def cabecalho(im, orig):
    x0, x1, y0, y1 = 2412, 2545, 1200, 2262
    r = gira(orig, x0, x1, y0, y1); c = C.corpo_padrao(r); ys, xs = np.where(c)
    f, Gb = TT.fonte_lilas(); novo = gira(im, x0, x1, y0, y1)
    TT.escreve(novo, f, Gb, 'CAPÍTULOS', (0, 0, novo.shape[1], novo.shape[0]), 88, x_ini=int(xs.min()), base=int(ys.max()) + 1, maxw=novo.shape[1] - xs.min() - 8)
    desgira(im, novo, x0, x1, y0, y1)

PILULAS = [((2626, 2672, 1217, 1479), '1'), ((2546, 2592, 1217, 1479), '2'), ((2626, 2672, 1513, 1775), '3'), ((2546, 2592, 1513, 1775), '4')]
CONTORNO = (222, 128, 212)

def disco(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + r

def pilulas(im, orig, b):
    for (x0, x1, y0, y1), dig in PILULAS:
        pad = 6; X0, X1, Y0, Y1 = x0 - pad, x1 + pad, y0 - pad, y1 + pad
        r = gira(orig, X0, X1, Y0, Y1).astype(np.int32); novo = gira(im, X0, X1, Y0, Y1)
        bco = (r[..., :3].min(-1) > 235) & (r[..., 3] > 200)
        lab, n = ndimage.label(bco); objs = sorted([(o, i + 1) for i, o in enumerate(ndimage.find_objects(lab)) if o and (o[0].stop - o[0].start) > 8], key=lambda t: t[0][1].start)
        ys = [o[0].start for o, k in objs] + [o[0].stop for o, k in objs]; ty0, ty1 = min(ys), max(ys)
        tx0 = min(o[1].start for o, k in objs); tx1 = max(o[1].stop for o, k in objs)
        # dígito original (último componente): cobertura do branco
        od, kd = objs[-1]; cov = G.cobertura(r[..., :4].astype(np.uint8), 'claro')
        dig_m = (cov * ndimage.binary_dilation(lab == kd, iterations=1))[ty0 - 1:ty1 + 1, od[1].start - 1:od[1].stop + 1]
        # apaga texto+contorno: a pílula é lisa ao longo do comprimento -> copia uma coluna limpa
        rosa = (np.abs(r[..., 0] - CONTORNO[0]) < 40) & (r[..., 1] < 190) & (r[..., 2] > 150)
        mk = ndimage.binary_dilation(bco | rosa, iterations=2)
        mk[:, :tx0 - 8] = False; mk[:, tx1 + 8:] = False
        G.inpinta(novo, (0, 0, novo.shape[1], novo.shape[0]), mk, raio=5)
        oc = objs[0][0]; cap = oc[0].stop - oc[0].start; base = oc[0].stop     # altura e base do C
        M, s = b.render('Capítulo', cap=cap)
        esp = int(round(cap * 0.28)); W = M.shape[1] + esp + dig_m.shape[1]
        disp = (tx1 - tx0) + 20
        if W > disp:
            M, s = b.render('Capítulo', cap=cap, sx=max(0.8, (disp - esp - dig_m.shape[1]) / M.shape[1])); W = M.shape[1] + esp + dig_m.shape[1]
        cx = (tx0 + tx1) / 2; xa = int(round(cx - W / 2))
        tudo = np.zeros(novo.shape[:2], np.float32)
        def poe(g, yy, xx):
            h, w = g.shape; ya, xa_ = max(0, yy), max(0, xx); yb, xb = min(tudo.shape[0], yy + h), min(tudo.shape[1], xx + w)
            tudo[ya:yb, xa_:xb] = np.maximum(tudo[ya:yb, xa_:xb], g[ya - yy:yb - yy, xa_ - xx:xb - xx])
        poe(M, base - s, xa)
        xd = xa + M.shape[1] + esp; poe(dig_m, ty0 - 1, xd)
        cont = ndimage.grey_dilation(tudo, footprint=disco(2))
        G.pinta(novo, cont, 0, 0, 0, CONTORNO); G.pinta(novo, tudo, 0, 0, 0, (255, 255, 255))
        desgira(im, novo, X0, X1, Y0, Y1)

BARRAS = [((2688, 2732, 1291, 2092), ['Mudar Página', 'Selecionar', 'Voltar']), ((2624, 2668, 1883, 2303), ['Selecionar', 'Voltar'])]

def barras(im, orig, b, log):
    for (x0, x1, y0, y1), pts in BARRAS:
        r = gira(orig, x0, x1, y0, y1); novo = gira(im, x0, x1, y0, y1)
        ajuda.refaz(novo, r, (0, 0, r.shape[1], r.shape[0]), pts, b, log, nome='cap:' + pts[0])
        desgira(im, novo, x0, x1, y0, y1)

def main(prev=None):
    _, o = txp.abre(os.path.join(R, 'extraido/steam/_data/ui/ui_chapter.txp')); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['chapter_002.tga']).convert('RGBA')).copy(); orig = im.copy()
    b = TA.banco(); log = []
    cabecalho(im, orig); pilulas(im, orig, b); barras(im, orig, b, log)
    print('\n'.join(log) if log else 'sem avisos')
    np.save(os.path.join(R, 'saida', '_tmp_chapter_002.npy'), im)
    if prev:
        def bgc(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        l = Image.new('RGB', (2 * 372 + 10, 1164)); l.paste(bgc(orig).crop((2380, 1140, 2752, 2304)), (0, 0)); l.paste(bgc(im).crop((2380, 1140, 2752, 2304)), (382, 0))
        l.save(os.path.join(prev, 'capitulos_lado.png'))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
