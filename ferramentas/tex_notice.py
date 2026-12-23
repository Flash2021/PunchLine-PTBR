"""Janela de aviso (ui_notice.txp / notice_001.tga): NOTICE -> AVISO (fonte condensada, contorno rosa),
YES/NO/OK -> SIM/NÃO/OK (fonte grotesca da interface, mesmo peso)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, tex_opcoes as TO
ORIG = os.path.join(R, 'extraido/steam/_data/ui/ui_notice.txp'); SAI = os.path.join(R, 'saida/_data/ui/ui_notice.txp')
CELS = [(12, 196), (220, 404), (428, 612), (636, 820)]   # SIM azul, SIM preto, NÃO azul, NÃO preto
PT = ['SIM', 'SIM', 'NÃO', 'NÃO']; Y0, Y1 = 508, 564
ROSA = (226, 156, 255)

def disco(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + r

def aviso(im, orig, bc):
    A = orig.astype(np.int32)
    preto = (A[..., :3].max(-1) < 60) & (A[..., 3] > 200)
    sub = preto[40:140, 150:330]; ys, xs = np.where(sub)
    y0, y1, x0 = 40 + ys.min(), 40 + ys.max() + 1, 150 + xs.min()
    # apaga: acima do topo da caixa -> transparente; dentro da caixa -> coluna limpa da caixa
    topo = 103
    im[38:topo, 146:330] = 0
    im[topo:146, 146:330] = orig[topo:146, 400:401]
    # letras do próprio NOTICE (O, I) + A, V, S da fonte condensada ampliadas e suavizadas
    bn = G.Banco('notice'); bn.amostra(orig, (150, 40, 330, 140), 'NOTICE', 'escuro')
    cap = y1 - y0
    for ch in 'AVS':
        it = bc.glifo_cap(ch, cap); g = ndimage.gaussian_filter(it['g'], 1.3)
        g = np.clip((g - 0.5) * 2.2 + 0.5, 0, 1)
        bn.g[ch] = [dict(it, g=g.astype(np.float32), cap=cap)]
    M, sobe = bn.render('AVISO', cap=cap)
    base = y0 + sobe; H, W = M.shape
    pad = 9; can = np.zeros((H + 2 * pad, W + 2 * pad), np.float32); can[pad:pad + H, pad:pad + W] = M
    cont = ndimage.grey_dilation(can, footprint=disco(7))
    oy, ox = base - sobe - pad, x0 - pad
    G.pinta(im, cont, 0, ox, oy, ROSA)
    G.pinta(im, can, 0, ox, oy, (0, 0, 0))

def botoes(im, orig, bg):
    for (a, b), pt in zip(CELS, PT):
        md = G.medida(orig, (a + 6, Y0 + 2, b - 6, Y1 - 2), 'claro')
        im[Y0:Y1, md['x0'] - 5:md['x1'] + 5] = orig[Y0:Y1, a + 22:a + 23]   # pílula é lisa na horizontal
        cap = 34 if 'Ã' in pt else 38; M, sobe = bg.render(pt, cap=cap)
        cx = (md['x0'] + md['x1']) / 2; meio = (md['y0'] + md['y1']) / 2
        ys_ = np.where(M.max(1) > 0.3)[0]; mt = (ys_.min() + ys_.max()) / 2
        base = int(round(meio - mt + sobe))
        G.pinta(im, M, sobe, int(round(cx - M.shape[1] / 2)), base, (255, 255, 255))

def main(prev=None):
    _, o = txp.abre(ORIG); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['notice_001.tga']).convert('RGBA')).copy(); orig = im.copy()
    cfg = np.asarray(Image.open(os.path.join(R, 'extraido/png/ui/ui_config__config_001.png')).convert('RGBA'))
    aviso(im, orig, TO.banco_cond()); botoes(im, orig, TO.banco(cfg))
    txp.troca(ORIG, SAI, {'notice_001.tga': Image.fromarray(im)})
    if prev:
        def bgc(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        l = Image.new('RGB', (1568, 1162)); l.paste(bgc(orig), (0, 0)); l.paste(bgc(im), (0, 586)); l.save(os.path.join(prev, 'notice_lado.png'))
    print('ok:', SAI)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
