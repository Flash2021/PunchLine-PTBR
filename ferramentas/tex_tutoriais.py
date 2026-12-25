"""Tutoriais do minigame (_data/image pcl2dimage222-229): capturas de tela com balões.
1) HUD da captura -> peças PT de ui_ita (hud_captura);
2) barras com texto do jogo (classe, missão, ações) -> fonte do próprio jogo (NewCezanne DB já com acentos PT),
   textos = traducao/csv/text.txt; a cor de texto/fundo vem da própria captura (inpaint), então listras por cima continuam;
3) balões roxos -> tex_baloes."""
import os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import txp, hud_captura as H, tex_baloes as TB
from fonte import Fonte
FONTE = os.path.join(R, 'saida/_data/font/NewCezanneProN_DB.f7c')
CL = {'aprendiz': 'Aprendiz de Espiritualista', 'iniciante': 'Espiritualista Iniciante'}
def csv_pt(i): return open(os.path.join(R, 'traducao/csv/text.txt'), encoding='utf-8').read().split('\n')[i]   # índice = id
# barras em coordenadas da TELA (1920x1080): classe (centro), missão (esquerda)
CLASSE, MISSAO = (380, 885, 1035, 940), (410, 965, 1400, 1030)
REDUZ = (0.7, 288, 126)                                    # capturas reduzidas dentro da moldura
CENA = {   # nome: (escala/offset, [(caixa na imagem ou 'classe'/'missao', texto PT, alinhamento)])
 '222': (REDUZ, [((595, 200, 828, 262), 'Balançar', 'c', (20, 232, 667, 754)), ((905, 492, 1430, 542), 'Derrubar', 'c', (20, 523, 1088, 1249)), ('classe', 'Aprendiz de Espiritualista', 'c'),
                 ('missao', 'Assuste a Mikatan e encha o Medidor de Sustalma.', 'e')]),
 '228': (REDUZ, [((495, 345, 720, 390), 'Balançar', 'c'), ('classe', None, 'c'), ('missao', 'Assuste a Mikatan e encha o Medidor de Sustalma.', 'e')]),
 '225': ((1, 0, 0), [('classe', 'Espiritualista Iniciante', 'c'), ('missao', 'Leve a Mikatan até o quarto da Meika.', 'e')]),
}
CENA['223'] = CENA['224'] = CENA['222']; CENA['226'] = CENA['229'] = CENA['225']
CENA['227'] = (REDUZ, CENA['225'][1])
_F = None

def fonte():
    global _F
    if _F is None: _F = Fonte(FONTE)
    return _F

def render(txt):
    """alfa 0..1 do texto na fonte do jogo, tamanho nativo; devolve (alfa, linha de base, altura do H)"""
    f = fonte(); gl = []; x = 0
    for ch in txt:
        g = f.rec(ord(ch)); assert g, f'fonte sem {ch!r}'
        if g['w'] and g['bot'] > g['top']:
            a = f.img[g['y']:g['y'] + g['bot'] - g['top'], g['x']:g['x'] + g['w']][:, :-2].astype(float) / 255
            xo = g['xoff'] - 256 if g['xoff'] > 127 else g['xoff']   # xoff é byte com sinal (j = 255 = -1)
            gl.append((max(0, x + xo), g['top'], a))
        x += g['adv']
    W = max(x, max(p + a.shape[1] for p, _, a in gl)) + 2; Hh = max(t + a.shape[0] for _, t, a in gl) + 2
    M = np.zeros((Hh, W))
    for p, t, a in gl: M[t:t + a.shape[0], p:p + a.shape[1]] = np.maximum(M[t:t + a.shape[0], p:p + a.shape[1]], a)
    gH = f.rec(ord('H')); return M, gH['bot'], gH['bot'] - gH['top']

def texto_mask(A, box):
    x0, y0, x1, y1 = box; L = A[y0:y1, x0:x1, :3].astype(np.float32).mean(-1)
    bg = ndimage.median_filter(L, size=25); return (L - bg) > 38

def cor_texto(reg, m, B):
    """cor do texto em cada ponto, tirada só do miolo das letras (as bordas suavizadas são mais escuras)"""
    L = reg.astype(np.float32).mean(-1); Lm = np.where(m, L, 0); mx = ndimage.maximum_filter(Lm, size=(3, 7)); mg = ndimage.maximum_filter(Lm, size=(9, 31))
    core = m & (L >= 0.93 * mx) & (L >= 0.80 * mg)
    num = cv2.GaussianBlur(reg.astype(np.float32) * core[..., None], (0, 0), sigmaX=6, sigmaY=1.2); den = cv2.GaussianBlur(core.astype(np.float32), (0, 0), sigmaX=6, sigmaY=1.2)
    T = num / np.maximum(den, 1e-4)[..., None]
    if (den < 0.004).any(): T = np.where((den < 0.004)[..., None], cv2.inpaint(np.clip(T, 0, 255).astype(np.uint8), (den < 0.004).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32), T)
    return T

def barra(img, orig, box, pt, al, fix=None):
    x0, y0, x1, y1 = box; m = texto_mask(orig, box)
    if fix:                                   # medidas da captura limpa (222); só apaga dentro da faixa do texto
        fc, fb, fx0, fx1 = fix; z = np.zeros_like(m); z[max(0, fb - fc - 4 - y0):fb + 8 - y0, max(0, fx0 - x0):fx1 - x0] = True; m &= z
    lab, n = ndimage.label(ndimage.binary_opening(m, iterations=0) if False else m)
    objs = [o for o in ndimage.find_objects(lab) if o and (o[0].stop - o[0].start) > 6]
    if not objs: print('   sem texto em', box); return
    ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
    o1 = sorted(objs, key=lambda o: o[1].start)[0]; cap = o1[0].stop - o1[0].start; base = y0 + o1[0].stop
    tx0, tx1 = x0 + xs.min(), x0 + xs.max() + 1
    if fix: cap, base, tx0, tx1 = fix
    reg = img[y0:y1, x0:x1, :3].copy()
    core = m & ~ndimage.binary_erosion(~m, iterations=1) if False else ndimage.binary_erosion(m, iterations=1) | m
    full = ndimage.binary_dilation(m, iterations=3)
    B = cv2.inpaint(np.ascontiguousarray(reg), full.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    Tsrc = np.where(m[..., None], reg, 0).astype(np.uint8)
    T = cor_texto(reg, m, B)
    if pt is None: return
    M, mb, mh = render(pt); s = cap / mh
    W = max(1, int(round(M.shape[1] * s))); Hh = max(1, int(round(M.shape[0] * s)))
    lim = (x1 - x0) - 2 * max(4, tx0 - x0) if al == 'c' else (x1 - tx0 - 12)
    sx = min(1.0, lim / W); Wf = max(1, int(round(W * sx)))
    a = cv2.resize(M.astype(np.float32), (Wf, Hh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).clip(0, 1)
    px = int(round((tx0 + tx1) / 2 - Wf / 2)) if al == 'c' else tx0
    if al == 'c': px = int(round((x0 + x1) / 2 - Wf / 2)) if abs((tx0 + tx1) / 2 - (x0 + x1) / 2) < 25 else int(round((tx0 + tx1) / 2 - Wf / 2))
    py = int(round(base - mb * s))
    A = np.zeros((y1 - y0, x1 - x0), np.float32)
    ax0, ay0 = px - x0, py - y0
    sl_y = slice(max(0, ay0), min(A.shape[0], ay0 + Hh)); sl_x = slice(max(0, ax0), min(A.shape[1], ax0 + Wf))
    A[sl_y, sl_x] = a[sl_y.start - ay0:sl_y.stop - ay0, sl_x.start - ax0:sl_x.stop - ax0]
    out = B + A[..., None] * (T - B)
    img[y0:y1, x0:x1, :3] = np.clip(out, 0, 255).astype(np.uint8)

# medidas do texto original (tela 1920x1080, medidas em 222): zona do texto, topo da maiúscula, base, alinhamento
METR = {'classe': dict(zona=(470, 896, 945, 942), cx=707.5, base=931, cap=27),
        'missao': dict(zona=(424, 976, 1360, 1022), x0=430, base=1013, cap=27, xmax=1385)}

def barra_fixa(img, orig, nome, pt, cena):
    s, ox, oy = cena; md = METR[nome]; T_ = lambda x, y: (ox + s * x, oy + s * y)
    zx0, zy0 = T_(*md['zona'][:2]); zx1, zy1 = T_(*md['zona'][2:])
    box = (int(zx0), int(zy0), int(np.ceil(zx1)), int(np.ceil(zy1))); x0, y0, x1, y1 = box
    m = texto_mask(orig, box)
    reg = img[y0:y1, x0:x1, :3].copy(); full = ndimage.binary_dilation(m, iterations=2)
    B = cv2.inpaint(np.ascontiguousarray(reg), full.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    T = cor_texto(reg, m, B)
    forte = m & (reg.astype(np.float32).mean(-1) > np.percentile(reg.astype(np.float32).mean(-1)[m], 60)) if m.any() else m
    Tc = np.median(reg[forte].astype(np.float32), 0) if forte.any() else np.array([235, 235, 235], np.float32)
    Bc = np.median(B[~full], 0)
    T = np.where((np.abs(T - B).max(-1) > 40)[..., None], T, np.clip(B + 0.75 * (Tc - Bc), 0, 255))   # onde o texto some (listras)
    M, mb, mh = render(pt); k = md['cap'] * s / mh
    W = M.shape[1] * k; Hh = max(1, int(round(M.shape[0] * k)))
    if 'cx' in md: px = T_(md['cx'], 0)[0] - W / 2; lim = (zx1 - zx0)
    else: px = T_(md['x0'], 0)[0]; lim = T_(md['xmax'], 0)[0] - px
    sx = min(1.0, lim / W); Wf = max(1, int(round(W * sx)))
    if 'cx' in md: px = T_(md['cx'], 0)[0] - Wf / 2
    a = cv2.resize(M.astype(np.float32), (Wf, Hh), interpolation=cv2.INTER_AREA).clip(0, 1)
    py = int(round(T_(0, md['base'])[1] - mb * k)); px = int(round(px))
    X0, Y0 = min(x0, px), min(y0, py); X1, Y1 = max(x1, px + Wf), max(y1, py + Hh)
    A = np.zeros((Y1 - Y0, X1 - X0), np.float32); A[py - Y0:py - Y0 + Hh, px - X0:px - X0 + Wf] = a
    A = A[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    img[y0:y1, x0:x1, :3] = np.clip(B + A[..., None] * (T - B), 0, 255).astype(np.uint8)
    if sx < 1: print(f'   {nome}: comprimi {sx:.2f}')

def caixa(nome, cena):
    (s, ox, oy) = cena
    b = CLASSE if nome == 'classe' else MISSAO
    return (int(ox + s * b[0]), int(oy + s * b[1]), int(ox + s * b[2]), int(oy + s * b[3]))

def faz(n, log=print):
    p = os.path.join(R, f'extraido/png/image/pcl2dimage{n}__pcl2dimage{n}.png')
    orig = np.array(Image.open(p).convert('RGBA')); im = orig.copy()
    if n == '224':      # mesma captura da 223, com balão por cima: copia as peças PT só onde nada cobre
        o3, i3 = faz('223', log=lambda *a: None); ig = ndimage.binary_erosion(np.abs(orig[..., :3].astype(int) - o3[..., :3]).max(-1) < 30, iterations=1)
        z = np.zeros(ig.shape, bool); z[380:880, 280:560] = True; z[:, 1400:] = True; ig &= z & (np.abs(i3[..., :3].astype(int) - o3[..., :3]).max(-1) > 0); im[ig] = i3[ig]
    else: H.aplica(im, log=log, pular=('mapa',) if n in ('222', '223', '224') else ())
    cena, itens = CENA[n]; orig2 = im.copy()
    if n in ('222', '223', '224'): log('  (sem Mapa nesta captura)')
    for it_ in itens:
        bx, pt, al = it_[:3]; fix = it_[3] if len(it_) > 3 else None
        if isinstance(bx, str):
            if pt is None and bx == 'classe': pt = csv_pt(118)     # 霊妖波 (id 118; o índice da lista = id)
            barra_fixa(im, orig2, bx, pt, cena)
        else: barra(im, orig2, bx, pt, al, fix)
    TB.aplica(n, im, orig, banco_bal())
    return orig, im

_B = None
def banco_bal():
    global _B
    if _B is None: _B = TB.banco()
    return _B

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    so = [x for x in os.environ.get('SO', '').split(',') if x] or sorted(CENA)
    prev = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else None
    for n in so:
        o, im = faz(n, log=lambda *a: None)
        if prev: os.makedirs(prev, exist_ok=True); Image.fromarray(im).save(os.path.join(prev, f'tut_{n}.png'))
        if '--grava' in sys.argv:
            src = os.path.join(R, 'extraido/steam/_data/image', f'pcl2dimage{n}.txp')
            tga = [t['nome'] for t in txp.texturas(txp.abre(src)[1])][0]
            txp.troca(src, os.path.join(R, 'saida/_data/image', f'pcl2dimage{n}.txp'), {tga: Image.fromarray(im)})
        print(n, 'ok')
