"""win_help.txp / BG_keybord: tela de ajuda do teclado (F1). Título lilás + 11 rótulos roxos sobre fundo de bolinhas.
uso: python tex_ajuda.py [pasta_previa] [--grava]"""
import os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grotesca as G, txp, tex_manual as TM

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNG = os.path.join(R, 'extraido/png/image/win_help__BG_keybord.png')
SRC = os.path.join(R, 'extraido/steam/_data/image/win_help.txp')
DST = os.path.join(R, 'saida/_data/image/win_help.txp')
MODO = 'cor=3e0066'; COR = (62, 0, 102)

# (caixa do rótulo em inglês, texto EN, linhas PT, alinhamento, largura máxima)
ITENS = [
    ((350, 288, 425, 322), 'EXIT', ['SAIR'], 'c', 200),
    ((438, 230, 528, 264), 'HELP', ['AJUDA'], 'c', 200),
    ((1350, 270, 1695, 304), 'TOGGLE FULL SCREEN', ['ALTERNAR TELA CHEIA'], 'e', 540),
    ((208, 411, 370, 445), 'BACK LOG', ['HISTÓRICO'], 'c', 300),
    ((163, 645, 335, 679), 'SKIP MODE', ['PULAR TEXTO'], 'c', 330),
    ((103, 780, 292, 814), 'AUTO MODE', ['MODO AUTOMÁTICO'], 'd', 255),
    ((1693, 545, 1788, 579), 'MENU', ['MENU'], 'e', 200),
    ((526, 928, 688, 994), 'DECISION / MOVE SKIP', ['CONFIRMAR /', 'PULAR VÍDEO'], ('c', 600), 180),
    ((711, 969, 840, 1003), 'CANCEL', ['CANCELAR'], ('c', 790), 150),
    ((1031, 904, 1215, 938), 'QUICK SAVE', ['SALVAR RÁPIDO'], 'e', 400),
    ((1478, 935, 1602, 969), 'SELECT', ['SELECIONAR'], 'c', 260),
]

def tinta_box(A, box):
    x0, y0, x1, y1 = box; c = G.cobertura(A[y0:y1, x0:x1], MODO); ys, xs = np.where(c > 0.3)
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1

def banco(A):
    b = G.Banco('teclado')
    for box, en, *_ in ITENS:
        for k, linha in enumerate(en.split(' / ') if '/' in en else [en]):
            bx = box if '/' not in en else (box[0], box[1] + k * 33, box[2], box[1] + 33 + k * 33)
            t = linha + (' /' if '/' in en and k == 0 else '')
            x0, y0, x1, y1 = tinta_box(A, bx)
            try: b.amostra(A, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), t, MODO)
            except Exception as e: print('   aviso amostra', t, e)
    # J: o U sem a haste esquerda na parte de cima
    u = b.glifo('U'); g = u['g'].copy(); h, w = g.shape; col = g[: int(h * 0.6)].max(0) > 0.5
    est = np.where(col)[0]; esq = est[est < w / 2]
    if len(esq): g[: int(h * 0.62), : esq.max() + 1] = 0
    b.g['J'] = [dict(u, g=g, origem='U sem haste esquerda')]
    for ch, bs in (('Á', 'A'), ('Ó', 'O'), ('Í', 'I')): G.monta_acento(b, ch, bs, 'agudo', haste='I')
    return b

def apaga_grade(reg, mask, proib):
    """apaga copiando o mesmo ponto da grade de bolinhas (vetores (54,0) e (27,27)) mais próximo que não seja texto"""
    H, W = mask.shape; ys, xs = np.where(mask); falta = mask.copy(); src = reg.copy()
    vets = sorted({(i * 54 + j * 27, j * 27) for i in range(-8, 9) for j in range(-4, 5)} - {(0, 0)}, key=lambda v: np.hypot(*v))
    for dx, dy in vets:
        if not falta.any(): break
        sx, sy = xs + dx, ys + dy; ok = falta[ys, xs] & (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
        ok[ok] &= ~mask[sy[ok], sx[ok]] & ~proib[sy[ok], sx[ok]]
        reg[ys[ok], xs[ok]] = src[sy[ok], sx[ok]]; falta[ys[ok], xs[ok]] = False
    return falta.sum()

def faz():
    A = np.asarray(Image.open(PNG).convert('RGBA')); im = A.copy()
    TM.titulo(im, A, 'CONTROLES')
    b = banco(A); mt = b.metricas(); print('   letras:', ''.join(sorted(b.g)))
    texto = G.cobertura(A, MODO) > 0.08; viz = np.zeros_like(texto)
    for box, *_ in ITENS: x0, y0, x1, y1 = box; viz[y0 - 6:y1 + 6, x0 - 6:x1 + 6] = True
    mask = ndimage.binary_dilation(texto & viz, iterations=5)
    a = A[..., :3].astype(int); roxo = (a[..., 2] - a[..., 1] > 90)          # linhas de ligação e teclas: nunca servem de fonte
    proib = ndimage.binary_dilation(roxo | texto, iterations=6)
    resto = apaga_grade(im[..., :3], mask, proib)
    if resto: print('   pixels sem fonte na grade:', resto)
    for box, en, pt, al, larg in ITENS:
        x0, y0, x1, y1 = tinta_box(A, box); cap = mt['cap']; n = len(pt)
        alt = (y1 - y0) if n == 1 else None
        for k, linha in enumerate(pt):
            sx = 1.0
            M, sobe = b.render(linha, cap=cap, sx=sx)
            if M.shape[1] > larg: M, sobe = b.render(linha, cap=cap, sx=larg / M.shape[1])
            W = M.shape[1]
            if isinstance(al, tuple): x = al[1] - W / 2
            elif al == 'e': x = x0
            elif al == 'd': x = x1 - W
            else: x = (x0 + x1) / 2 - W / 2
            base = y1 if n == 1 else (box[1] + 30 + k * 32)
            Mp = np.pad(M, 6); halo = cv2.GaussianBlur(ndimage.binary_dilation(Mp > 0.3, iterations=2).astype(np.float32), (0, 0), 2.0) * 0.75
            G.pinta(im, halo, sobe + 6, int(round(x)) - 6, base, (255, 255, 255))    # brilho branco em volta, como no original
            G.pinta(im, M, sobe, int(round(x)), base, COR)
    return im

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    im = faz()
    prev = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else None
    if prev: os.makedirs(prev, exist_ok=True); Image.fromarray(im).save(os.path.join(prev, 'ajuda.png'))
    if '--grava' in sys.argv:
        tga = [t['nome'] for t in txp.texturas(txp.abre(SRC)[1])][0]; print('   tga', tga)
        txp.troca(SRC, DST, {tga: Image.fromarray(im)})
    print('ajuda ok')
