"""Tela de resultado (ui_result.txp / result_001.tga): RESULT -> RESULTADO (letras do próprio RESULT + A, D, O
da mesma fonte, tiradas dos botões do menu), linhas de contagem e "Comentário do Morador"."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, botoes as B, tex_ajudas as TA
from tex_ita import negrito
ORIG = os.path.join(R, 'extraido/steam/_data/ui/ui_result.txp'); SAI = os.path.join(R, 'saida/_data/ui/ui_result.txp')
ROSA = (226, 156, 255)

def disco(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + r

def titulo(im, orig):
    A = orig.astype(np.int32)
    pr = (A[..., :3].max(-1) < 60) & (A[..., 3] > 200)
    sub = pr[40:140, 400:860]; lab, n = ndimage.label(sub)
    pares = sorted([(o, i + 1) for i, o in enumerate(ndimage.find_objects(lab)) if o], key=lambda t: t[0][1].start)
    objs = [o for o, k in pares]; letras = {}
    for ch, (o, k) in zip('RESULT', pares):
        letras.setdefault(ch, ((lab[o] == k).astype(np.float32), o[0].start + 40))
    xs0 = [o[1].start for o in objs]; xs1 = [o[1].stop for o in objs]
    gap = int(np.median([a - b for a, b in zip(xs0[1:], xs1[:-1])]))
    y_top = min(o[0].start for o in objs) + 40; H = max(o[0].stop for o in objs) + 40 - y_top
    adv = np.asarray(Image.open(os.path.join(R, 'extraido/png/ui/ui_advmenu__advmenu_001.png')).convert('RGBA'))
    Gb = B.letras(adv); U_b = Gb['U'][0]['m']; U_r = letras['U'][0]
    sx = U_r.shape[1] / U_b.shape[1]; sy = H / U_b.shape[0]
    for ch in 'ADO':
        m = Gb[ch][0]['m'].astype(np.float32)
        g = np.asarray(Image.fromarray(m, 'F').resize((int(round(m.shape[1] * sx)), H), Image.BILINEAR), np.float32)
        letras[ch] = (np.clip((ndimage.gaussian_filter(g, 0.6) - 0.5) * 3 + 0.5, 0, 1), y_top)
    texto = 'RESULTADO'
    W = sum(letras[c][0].shape[1] for c in texto) + gap * (len(texto) - 1)
    cx = (xs0[0] + xs1[-1]) / 2 + 400; x = int(round(cx - W / 2))
    # apaga o RESULT: acima do topo da caixa -> transparente; dentro -> coluna limpa
    topo = 94; x_a, x_b = 400 + xs0[0] - 12, 400 + xs1[-1] + 12
    im[30:topo, x_a:x_b] = 0
    im[topo:150, x_a:x_b] = orig[topo:150, 1000:1001]
    M = np.zeros((orig.shape[0], orig.shape[1]), np.float32)
    for c in texto:
        g, y0 = letras[c]; h, w = g.shape; M[y0:y0 + h, x:x + w] = np.maximum(M[y0:y0 + h, x:x + w], g); x += w + gap
    cont = ndimage.grey_dilation(M, footprint=disco(7))
    G.pinta(im, cont, 0, 0, 0, ROSA); G.pinta(im, M, 0, 0, 0, (0, 0, 0))

def linhas(im, orig, b):
    w = (orig[..., :3].astype(int).min(-1) > 150) & (orig[..., 3] > 100)
    # linha 1: troca só "Times Humanity's Been Destroyed" e reposiciona "(Total)" original logo depois
    tot = orig[1420:1462, 462:540].copy(); mt = w[1420:1462, 462:540]
    for (y0, y1, x1) in ((1420, 1462, 540), (1485, 1520, 420)):
        reg = w[y0:y1, 55:x1]; im[y0:y1, 55:x1][ndimage.binary_dilation(reg, iterations=1)] = orig[y0, 52]
    M, s = b.render('Destruições da Humanidade', cap=23, sx=0.80); M = negrito(M, 0.8)
    G.pinta(im, M, s, 58, 1452, (255, 255, 255))
    xt = 58 + M.shape[1] + 6
    if xt + tot.shape[1] > 541: print('AVISO: (Total) passa dos dois-pontos')
    reg = im[1420:1462, xt:xt + tot.shape[1]]; a = tot[..., 3:4].astype(np.float32) / 255 * mt[..., None]
    reg[..., :3] = (tot[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8); reg[..., 3] = np.maximum(reg[..., 3], (a[..., 0] * 255).astype(np.uint8))
    M, s = b.render('Vezes na Zona Vermelha', cap=23, sx=0.80); M = negrito(M, 0.8)
    G.pinta(im, M, s, 58, 1516, (255, 255, 255))

def comentario(im, orig, b):
    md = G.medida(orig, (595, 1425, 1010, 1480), 'escuro')
    for y in range(md['y0'] - 3, md['y1'] + 3): im[y, md['x0'] - 4:md['x1'] + 4] = orig[y, 1015]
    M, s = b.render('Comentário do Morador', cap=md['base'] - md['y0'])
    disp = 1012 - md['x0']
    if M.shape[1] > disp: M, s = b.render('Comentário do Morador', cap=md['base'] - md['y0'], sx=disp / M.shape[1])
    G.pinta(im, M, s, md['x0'], md['base'], tuple(int(c) for c in md['cor']))

def main(prev=None):
    _, o = txp.abre(ORIG); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['result_001.tga']).convert('RGBA')).copy(); orig = im.copy()
    b = TA.banco(); titulo(im, orig); linhas(im, orig, b); comentario(im, orig, b)
    txp.troca(ORIG, SAI, {'result_001.tga': Image.fromarray(im)})
    if prev:
        def bgc(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        l = Image.new('RGB', (1264, 2 * 300)); l.paste(bgc(orig).crop((0, 0, 1264, 150)), (0, 0)); l.paste(bgc(im).crop((0, 0, 1264, 150)), (0, 150))
        l.paste(bgc(orig).crop((0, 1400, 1264, 1536)), (0, 300)); l.paste(bgc(im).crop((0, 1400, 1264, 1536)), (0, 450)); l.save(os.path.join(prev, 'result_lado.png'))
    print('ok:', SAI)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
