"""Tela de salvar/carregar (_data/image/save_parts.txp): LOAD -> CARREGAR (laranja), SAVE -> SALVAR (lilás),
YES/NO -> SIM/NÃO. Títulos na fonte lilás (titulos_tela); o laranja é a mesma fonte com a paleta tirada do LOAD.
Fundo listrado refeito copiando as listras (período 362 px)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import titulos_tela as TT, cabecalho as C, txp
SRC = os.path.join(R, 'extraido/steam/_data/save/save_parts.txp'); SAI = os.path.join(R, 'saida/_data/save/save_parts.txp')
def P(n): return np.array(Image.open(os.path.join(R, f'extraido/png/image/save_parts__{n}.png')).convert('RGBA'))
PER = 362

def limpa(A):
    sat = A[..., :3].astype(int).max(-1) - A[..., :3].astype(int).min(-1)
    m = np.zeros(A.shape[:2], bool); m[:150, :600] = True
    let = ndimage.binary_dilation((sat > 40) & m, iterations=10) & m
    # sombra escura das letras: tudo que difere da listra de um período à direita
    ref = np.roll(A, -PER, axis=1).astype(int); dif = (np.abs(A.astype(int) - ref).max(-1) > 30) & m
    let |= ndimage.binary_dilation(dif, iterations=3) & m
    out = A.copy(); out[let] = ref[let]; return out, (sat > 40) & m

def recolore(rgba, ref_letras):
    """troca a paleta lilás pela do original (laranja): mapeia por ordem de luminância"""
    a = rgba[..., 3] > 0; L = rgba[..., :3].astype(float).mean(-1)
    src = np.sort(L[a]); cores = ref_letras[np.argsort(ref_letras.mean(-1))]
    q = np.searchsorted(src, L[a]) / max(1, len(src) - 1); idx = np.clip((q * (len(cores) - 1)).astype(int), 0, len(cores) - 1)
    out = rgba.copy(); sombra = L[a] < 70                       # contorno/sombra escuros ficam como estão
    novo = cores[idx]; out[..., :3][a] = np.where(sombra[:, None], rgba[..., :3][a], novo); return out

def titulo(A, texto, laranja):
    f, Gb = TT.fonte_lilas(); im, letras = limpa(A)
    if 'V' not in f.L: f.amostra(P('save_title'), (40, 25, 370, 132), 'SAVE')      # V da própria palavra SAVE
    ys, xs = np.where(letras); y0, y1 = ys.min(), ys.max()
    # corpo da letra (sem a sombra): altura das linhas com muita cor
    rows = letras.sum(1); corpo = np.where(rows > rows.max() * 0.15)[0]; H = int(corpo.max() - corpo.min() + 1); base = int(corpo.max() + 1)
    rgba, ox, oy, W = C.compoe(f, TT.itens(f, Gb, texto), H, 5, 28)
    if laranja:
        cores = A[..., :3][letras & (A[..., :3].astype(int).mean(-1) > 90)]
        rgba = recolore(rgba, cores)
    C.cola(im, rgba, int(xs.min()) - ox, base - H - oy)
    return im

import grotesca as G
_BB = None
def banco_bot():
    """letras brancas dos botões YES/NO; I = haste do E; M = N estreitado + espelho; A = topo do Y em V invertido + barra"""
    global _BB
    if _BB: return _BB
    b = G.Banco('botoes'); b.amostra(P('yes_off'), (0, 0, 184, 56), 'YES', 'claro'); b.amostra(P('no_off'), (0, 0, 184, 56), 'NO', 'claro')
    it = lambda c: b.g[c][0]; E = it('E'); g = E['g']
    cols = np.where(g.mean(0) > 0.8)[0]; I = g[:, :cols.max() + 1] if len(cols) else g[:, :8]
    G._novo(b, 'I', I, E['sobe'], 'haste do E')
    N = it('N'); n = N['g']; h, w = n.shape
    st = int(round((n[:, :w // 3] > 0.5).sum(1)[h // 4:3 * h // 4].mean()))       # grossura da haste do N
    SS = 4; Wm = int(round(w * 1.18)); from PIL import ImageDraw
    U = Image.new('F', (Wm * SS, h * SS), 0); d = ImageDraw.Draw(U); t = st * SS; Ww, Hh = Wm * SS, h * SS
    d.rectangle([0, 0, t, Hh], fill=1.0); d.rectangle([Ww - t, 0, Ww, Hh], fill=1.0)
    d.polygon([(0, 0), (t * 1.15, 0), (Ww / 2 + t * 0.55, Hh), (Ww / 2 - t * 0.55, Hh)], fill=1.0)
    d.polygon([(Ww, 0), (Ww - t * 1.15, 0), (Ww / 2 - t * 0.55, Hh), (Ww / 2 + t * 0.55, Hh)], fill=1.0)
    M = np.asarray(U.resize((Wm, h), Image.BOX), np.float32).clip(0, 1)
    G._novo(b, 'M', M, N['sobe'], 'hastes e diagonais na grossura do N')
    Y = it('Y'); y = Y['g']; hy = y.shape[0]; v = y[:int(hy * 0.52)]
    v = np.asarray(Image.fromarray(v.astype(np.float32), 'F').resize((int(y.shape[1] * 0.95), hy), Image.LANCZOS)).clip(0, 1)[::-1]
    t = int(round((I > 0.5).sum(1).mean() * 0.8)); yb = int(hy * 0.62); A = v.copy()
    xs = np.where(A[yb] > 0.5)[0]; A[yb:yb + t, xs.min():xs.max() + 1] = 1.0
    G._novo(b, 'A', A, Y['sobe'], 'V invertido (Y) + barra'); G.monta_acento(b, 'Ã', 'A', 'til', haste='I')
    _BB = b; return b

def botao(A, texto):
    """troca o texto branco do botão (fundo liso) mantendo altura e centro"""
    A = A.copy(); a = A[..., 3] > 200; br = (A[..., :3].astype(int).min(-1) > 150) & a
    ys, xs = np.where(br); y0, y1 = ys.min(), ys.max() + 1
    fundo = np.median(A[..., :3][a & ~ndimage.binary_dilation(br, iterations=3)], 0).astype(np.uint8)
    txt = (np.abs(A[..., :3].astype(int) - fundo.astype(int)).max(-1) > 6) & ndimage.binary_erosion(a, iterations=4)
    A[..., :3][ndimage.binary_dilation(txt, iterations=2) & ndimage.binary_erosion(a, iterations=3)] = fundo
    b = banco_bot(); cap = int(y1 - y0)
    if 'Ã' in texto: cap = int(round(cap * 0.8))
    M, s = b.render(texto, cap=cap)
    if M.shape[1] > 170: M, s = b.render(texto, cap=cap, sx=170 / M.shape[1])
    base = int(round(28 + (M.shape[0] - 2 * (M.shape[0] - s)) / 2)) if 'Ã' in texto else int(y1)   # bloco (til..base) centrado
    base = min(base, 54 - (M.shape[0] - s))
    G.pinta(A, M, s, int(round(92 - M.shape[1] / 2)), base, (255, 255, 255)); return A

def main(prev=None, grava=False):
    novos = {'load_title.tga': titulo(P('load_title'), 'CARREGAR', True), 'save_title.tga': titulo(P('save_title'), 'SALVAR', False)}
    for k in ('yes_off', 'yes_on', 'no_off', 'no_on'): novos[k + '.tga'] = botao(P(k), 'SIM' if k.startswith('yes') else 'NÃO')
    if prev:
        o = Image.new('RGB', (1920, 420), (255, 0, 255))
        for i, k in enumerate(list(novos)[:2]): o.paste(Image.fromarray(novos[k]).convert('RGB'), (0, 180 * i))
        for i, k in enumerate(list(novos)[2:]):
            c = Image.new('RGBA', (184, 56), (255, 0, 255, 255)); c.alpha_composite(Image.fromarray(novos[k])); o.paste(c.convert('RGB'), (200 * i, 362))
        o.save(prev)
    if grava: txp.troca(SRC, SAI, {k: Image.fromarray(v) for k, v in novos.items()}); print('gravado', SAI)
    return novos

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else None, '--grava' in sys.argv)
