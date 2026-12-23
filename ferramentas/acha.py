"""Acha palavras numa textura: componentes de uma cor (sobre outra cor de fundo, opcional) agrupadas por proximidade.
Uso: acha.py <png> <cor texto RRGGBB> [cor fundo RRGGBB] [tol] [junta_px]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
def acha(A, cor, fundo=None, tol=60, junta=14, minh=10):
    A = np.asarray(A).astype(np.int32)
    c = np.array([int(cor[i:i + 2], 16) for i in (0, 2, 4)])
    m = (np.abs(A[..., :3] - c).max(-1) < tol) & (A[..., 3] > 128)
    if fundo:
        f = np.array([int(fundo[i:i + 2], 16) for i in (0, 2, 4)])
        perto = ndimage.binary_dilation((np.abs(A[..., :3] - f).max(-1) < tol) & (A[..., 3] > 128), iterations=6)
        m &= perto
    lab, n = ndimage.label(ndimage.binary_dilation(m, structure=np.ones((3, junta)), iterations=1))
    out = []
    for sl in ndimage.find_objects(lab):
        if sl is None: continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        sub = m[y0:y1, x0:x1]
        if sub.sum() < 30 or (y1 - y0) < minh: continue
        ys = np.where(sub.any(1))[0]; xs = np.where(sub.any(0))[0]
        out.append((x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1))
    return out
if __name__ == '__main__':
    A = Image.open(sys.argv[1]).convert('RGBA')
    for b in acha(A, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None,
                  int(sys.argv[4]) if len(sys.argv) > 4 else 60, int(sys.argv[5]) if len(sys.argv) > 5 else 14): print(b)
