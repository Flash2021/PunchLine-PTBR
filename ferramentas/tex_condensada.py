"""Fonte condensada: SELECT -> ESCOLHA (adv_text, gallery, music, chapter) e dias da semana (adv_001)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, tex_opcoes as TO

SELECT = [('ui_adv', 'ui_adv_text.tga', (14, 12, 120, 58), False),
          ('ui_gallery', 'gallery_001.tga', (954, 156, 1050, 197), True),
          ('ui_music', 'music_004.tga', (21, 11, 120, 53), True),
          ('ui_chapter', 'chapter_002.tga', (2425, 972, 2515, 1010), True)]
DIAS = ['DOM', 'SEG', 'TER', 'QUA', 'QUI', 'SEX', 'SÁB']

def banco():
    b = TO.banco_cond(); G.monta_cond_extras(b); G.monta_acento(b, 'Á', 'A', 'agudo', haste='I'); return b

def select(im, orig, box, aba, b):
    x0, y0, x1, y1 = box; A = orig.astype(np.int32)
    pr = (A[y0 - 2:y1 + 2, x0 - 2:x1 + 2, :3].max(-1) < 90) & (A[y0 - 2:y1 + 2, x0 - 2:x1 + 2, 3] > 30)
    ys, xs = np.where(pr); X0, Y0 = x0 - 2 + xs.min(), y0 - 2 + ys.min(); X1, Y1 = x0 - 2 + xs.max() + 1, y0 - 2 + ys.max() + 1
    mk = ndimage.binary_dilation(pr, iterations=2)
    if aba: G.inpinta(im, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), mk, raio=4)
    else: im[y0 - 2:y1 + 2, x0 - 2:x1 + 2][mk] = 0
    cap = Y1 - Y0; M, s = b.render('ESCOLHA', cap=cap)
    lim = (X1 - X0) + 6
    if M.shape[1] > lim: M, s = b.render('ESCOLHA', cap=cap, sx=lim / M.shape[1])
    G.pinta(im, M, s, X0, Y1, (0, 0, 0))

def dias(im, orig, b):
    for i, d in enumerate(DIAS):
        x0 = 320 + 80 * i; cel = orig[0:64, x0:x0 + 80]
        md = G.medida(orig, (x0, 0, x0 + 80, 64), 'alfa')
        im[0:64, x0:x0 + 80, 3] = 0
        cap = 42; M, s = b.render(d, cap=cap)
        if M.shape[1] > 76: M, s = b.render(d, cap=cap, sx=76 / M.shape[1])
        cx = x0 + 40; base = md['base'] + 3
        G.pinta(im, M, s, int(round(cx - M.shape[1] / 2)), base, tuple(int(c) for c in md['cor']))
        # a cor da textura é lisa: o alfa carrega o desenho
        reg = im[0:64, x0:x0 + 80]; reg[..., :3] = np.asarray(md['cor'], np.uint8)

def main(prev=None):
    b = banco(); feitos = {}
    def pega(nome, tga):
        if (nome, tga) not in feitos:
            _, o = txp.abre(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp')); tx = {t['nome']: t for t in txp.texturas(o)}
            im = np.asarray(txp.imagem(o, tx[tga]).convert('RGBA')).copy(); feitos[(nome, tga)] = [im, im.copy()]
        return feitos[(nome, tga)]
    for nome, tga, box, aba in SELECT:
        im, orig = pega(nome, tga); select(im, orig, box, aba, b)
    im, orig = pega('ui_adv', 'ui_adv_001.tga'); dias(im, orig, b)
    for (nome, tga), (im, orig) in feitos.items():
        np.save(os.path.join(R, 'saida', f'_tmp_{tga[:-4]}.npy'), im)
    if prev:
        def bgc(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        o = Image.new('RGB', (1300, 300))
        im, orig = feitos[('ui_adv', 'ui_adv_001.tga')]; o.paste(bgc(orig).crop((320, 0, 880, 64)), (0, 0)); o.paste(bgc(im).crop((320, 0, 880, 64)), (600, 0))
        for k, (nome, tga, box, aba) in enumerate(SELECT):
            im, orig = feitos[(nome, tga)]; x0, y0, x1, y1 = box
            o.paste(bgc(orig).crop((x0 - 12, y0 - 8, x1 + 30, y1 + 8)), (k * 300, 80)); o.paste(bgc(im).crop((x0 - 12, y0 - 8, x1 + 30, y1 + 8)), (k * 300, 160))
        o.save(os.path.join(prev, 'condensada.png'))
    return feitos

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
