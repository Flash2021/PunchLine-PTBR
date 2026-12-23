"""Aviso de abertura (_data/image/logo03.txp, PCL_attention): texto roxo com contorno branco sobre estampa repetida.
Fundo refeito copiando a própria estampa (período 184 x 136 / 0 x 272); letras recortadas das duas linhas originais."""
import os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp
SRC = os.path.join(R, 'extraido/steam/_data/image/logo03.txp'); SAI = os.path.join(R, 'saida/_data/image/logo03.txp')
ROXO = (132, 63, 255); CONT = 6.5
EN = [((233, 248, 1678, 318), 'The persons and events in this game are fictitious.'),
      ((123, 349, 1788, 418), 'Any similarity to actual persons or events is unintentional.')]
PT = ['Todas as pessoas e acontecimentos desta obra são fictícios.',             # この作品はフィクションです
      'Toda semelhança com pessoas ou fatos reais é mera coincidência.']        # 実在の人物・団体・事件とは関係ありません
CX = 955

def banco(A):
    b = G.Banco('aviso'); bases = []
    for bx, t in EN: bases.append(bx[1] + b.amostra(A, bx, t, 'cor=843fff'))
    gap = lambda it: bool((it['g'].max(1) < 0.1).any())           # i tem pingo separado; l não
    b.g['l'] = [it for it in b.g['l'] if not gap(it)]; b.g['i'] = [it for it in b.g['i'] if gap(it) and it['g'].shape[1] <= 12]
    d = b.glifo('d'); G._novo(b, 'b', d['g'][:, ::-1].copy(), d['sobe'], 'd espelhado')
    G.monta_acento(b, 'ã', 'a', 'til'); G.monta_acento(b, 'é', 'e', 'agudo'); G.monta_acento(b, 'ç', 'c', 'cedilha')
    G.monta_acento(b, 'í', 'i', 'agudo', sem_pingo=True); G.monta_acento(b, 'ê', 'e', 'circ')
    return b, bases

def fundo(A):
    """refaz a faixa do texto copiando a estampa de outro período"""
    p = np.abs(A[..., :3].astype(int) - np.array(ROXO)).max(-1) < 60; p[:200] = 0; p[450:] = 0
    suja = ndimage.binary_dilation(p, iterations=11); suja[:, :] |= False
    out = A.copy(); H, W = suja.shape; falta = suja.copy()
    for dx, dy in [(184, -136), (-184, -136), (0, -272), (368, -272), (-368, -272), (184, 136), (-184, 136)]:
        ys, xs = np.where(falta); sy, sx = ys + dy, xs + dx
        ok = (sy >= 0) & (sy < H) & (sx >= 0) & (sx < W)
        ok[ok] &= ~suja[sy[ok], sx[ok]] & (sy[ok] < 530)
        out[ys[ok], xs[ok]] = A[sy[ok], sx[ok]]; falta[ys[ok], xs[ok]] = False
    if falta.any(): out = np.dstack([cv2.inpaint(np.ascontiguousarray(out[..., :3]), falta.astype(np.uint8), 5, cv2.INPAINT_TELEA), out[..., 3:]])
    return out

def escreve(im, M, sobe, x0, base):
    h, w = M.shape; pad = 10; Y0 = base - sobe - pad; X0 = x0 - pad
    C = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); C[pad:pad + h, pad:pad + w] = M
    dist = ndimage.distance_transform_edt(C < 0.5); contorno = np.clip(CONT + 0.5 - dist, 0, 1)
    reg = im[Y0:Y0 + C.shape[0], X0:X0 + C.shape[1], :3].astype(np.float32)
    reg = reg * (1 - contorno[..., None]) + 255 * contorno[..., None]
    reg = reg * (1 - C[..., None]) + np.array(ROXO, np.float32) * C[..., None]
    im[Y0:Y0 + C.shape[0], X0:X0 + C.shape[1], :3] = np.clip(reg, 0, 255).astype(np.uint8)

def main(prev=None, grava=False):
    A = np.array(Image.open(os.path.join(R, 'extraido/png/image/logo03__PCL_attention.png')).convert('RGBA'))
    b, bases = banco(A); im = fundo(A)
    for t, base in zip(PT, bases):
        M, s = b.render(t)
        if M.shape[1] > 1840: M, s = b.render(t, sx=1840 / M.shape[1]); print('comprimido', t)
        escreve(im, M, s, int(round(CX - M.shape[1] / 2)), base)
    if prev: Image.fromarray(im).save(prev)
    if grava:
        tga = [t['nome'] for t in txp.texturas(txp.abre(SRC)[1])][0]
        txp.troca(SRC, SAI, {tga: Image.fromarray(im)}); print('gravado', SAI)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else None, '--grava' in sys.argv)
