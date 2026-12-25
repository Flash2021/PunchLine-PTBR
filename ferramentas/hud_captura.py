"""Troca o HUD do minigame dentro de capturas de tela (tutoriais/manual) pelas peças PT de ui_ita: acha cada peça do
atlas original na captura (escala + posição, SQDIFF com máscara) e aplica a diferença PT-original."""
import os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import txp
PECAS = {'medidor': (256, 393, 387, 520), 'usos': (891, 596, 995, 660), 'excita': (19, 647, 67, 812), 'mapa': (991, 770, 1096, 824)}
_AT = None
LIM_A = {'medidor': 254, 'excita': 254, 'usos': 250, 'mapa': 250}   # medidor/barra: só o texto (os tracinhos mudam)
ERRO = {'medidor': 900, 'excita': 4000, 'usos': 1500, 'mapa': 1500}

def atlas():
    global _AT
    if _AT is None:
        a = np.asarray(Image.open(os.path.join(R, 'extraido/png/ui/ui_ita__ita_ui.png')).convert('RGBA')).astype(np.float32)
        o = txp.abre(os.path.join(R, 'saida/_data/ui/ui_ita.txp')); o = o[-1] if isinstance(o, tuple) else o; t = [t for t in txp.texturas(o) if 'ita_ui' in str(t['nome'] if isinstance(t, dict) else t)][0]
        b = np.asarray(txp.imagem(o, t)).astype(np.float32)
        z = ndimage.binary_dilation(np.abs(a - b).max(-1) > 30, iterations=5)          # só o texto e o fundo em volta
        a = a.copy(); a[..., 3] = np.where(z | (a[..., 3] < 250), a[..., 3], 251); _AT = (a, b)
    return _AT

def escala(c, s):
    """RGBA float -> redimensionado com alfa pré-multiplicado"""
    h, w = c.shape[:2]; W, H = max(1, int(round(w * s))), max(1, int(round(h * s)))
    p = c.copy(); p[..., :3] *= p[..., 3:4] / 255
    p = cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    a = np.clip(p[..., 3:4], 1e-3, 255); p[..., :3] = np.where(p[..., 3:4] > 0.5, p[..., :3] * 255 / a, 0); return p

def acha(img, nome, esc=np.arange(0.36, 1.25, 0.02), lim=900.0):
    a, _ = atlas(); x0, y0, x1, y1 = PECAS[nome]; c = a[y0 - 4:y1 + 4, x0 - 4:x1 + 4]
    melhor = None; g = cv2.resize(img[..., :3].astype(np.float32), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    for s in esc:
        t = escala(c, s / 2); m = (t[..., 3] > LIM_A[nome]).astype(np.float32)
        if t.shape[0] >= g.shape[0] or t.shape[1] >= g.shape[1] or m.sum() < 20: continue
        r = cv2.matchTemplate(g, np.ascontiguousarray(t[..., :3]), cv2.TM_SQDIFF, mask=np.repeat(m[..., None], 3, -1)) / (m.sum() * 3)
        v, _, p, _ = cv2.minMaxLoc(r)
        if melhor is None or v < melhor[0]: melhor = (v, s, p)
    v, s, p = melhor; best = None                                        # refino em resolução cheia
    for s2 in np.arange(s - 0.025, s + 0.026, 0.005):
        t = escala(c, s2); m = (t[..., 3] > LIM_A[nome]).astype(np.float32)
        X, Y = 2 * p[0], 2 * p[1]; ya, xa = max(0, Y - 8), max(0, X - 8)
        G = img[ya:Y + t.shape[0] + 8, xa:X + t.shape[1] + 8, :3].astype(np.float32)
        if G.shape[0] < t.shape[0] or G.shape[1] < t.shape[1]: continue
        r = cv2.matchTemplate(G, np.ascontiguousarray(t[..., :3]), cv2.TM_SQDIFF, mask=np.repeat(m[..., None], 3, -1)) / (m.sum() * 3)
        v2, _, q, _ = cv2.minMaxLoc(r)
        if best is None or v2 < best[0]: best = (v2, s2, (xa + q[0], ya + q[1]))
    return best if best and best[0] < lim else None

def troca(img, nome, achado):
    """img RGB(A) uint8 -> altera no lugar"""
    a, b = atlas(); x0, y0, x1, y1 = PECAS[nome]; v, s, (X, Y) = achado
    aa = a.copy(); aa[..., 3][aa[..., 3] == 251] = 255
    co, cp = escala(aa[y0 - 4:y1 + 4, x0 - 4:x1 + 4], s), escala(b[y0 - 4:y1 + 4, x0 - 4:x1 + 4], s)
    h, w = co.shape[:2]; h = min(h, img.shape[0] - Y); w = min(w, img.shape[1] - X); co, cp = co[:h, :w], cp[:h, :w]
    ao, ap = co[..., 3] / 255, cp[..., 3] / 255
    dif = ndimage.binary_dilation(np.abs(co - cp).max(-1) > 12, iterations=2)
    reg = img[Y:Y + h, X:X + w, :3].astype(np.float32)
    ambos = dif & (ao > 0.5) & (ap > 0.5) & (nome != 'usos') & (s > 0.95)   # reduzida: a diferença fica fantasma -> apaga e redesenha    # 'usos' é texto solto sobre a cena: apaga e redesenha
    reg[ambos] += (cp[..., :3] * ap[..., None] - co[..., :3] * ao[..., None])[ambos]
    so = dif & ~ambos & (ao > 0.05)
    if nome == 'usos' or s <= 0.95: so = ndimage.binary_dilation(so, iterations=1)
    # captura escurecida (tutorial): as letras novas seguem o brilho das originais naquele ponto
    lum = co[..., :3].min(-1); let = (ao > 0.93) & (lum > 215) & dif
    if s <= 0.95 and let.sum() > 8:
        gan = float(np.clip(np.percentile(reg.min(-1)[let] / lum[let], 80), 0.4, 1.0)); cp = cp.copy(); cp[..., :3] *= gan
    if so.any():
        u8 = np.clip(reg, 0, 255).astype(np.uint8)
        reg = cv2.inpaint(np.ascontiguousarray(u8), ndimage.binary_dilation(so, iterations=1).astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32)
    sp = dif & ~ambos & (ap > 0.02)
    reg[sp] = (reg * (1 - ap[..., None]) + cp[..., :3] * ap[..., None])[sp]
    img[Y:Y + h, X:X + w, :3] = np.clip(reg, 0, 255).astype(np.uint8)

LAYOUT = {'medidor': (108, 761), 'usos': (159, 596), 'excita': (1703, 823), 'mapa': (1571, 978)}   # tela 1920x1080
LOCAL = {'medidor': 3000, 'usos': 8000, 'excita': 6000, 'mapa': 10000}

def local(img, nome, s, X, Y, raio=4):
    a, _ = atlas(); x0, y0, x1, y1 = PECAS[nome]; t = escala(a[y0 - 4:y1 + 4, x0 - 4:x1 + 4], s)
    m = (t[..., 3] > LIM_A[nome]).astype(np.float32); X, Y = int(round(X)), int(round(Y))
    xa, ya = max(0, X - raio), max(0, Y - raio)
    G = img[ya:Y + t.shape[0] + raio, xa:X + t.shape[1] + raio, :3].astype(np.float32)
    if G.shape[0] < t.shape[0] or G.shape[1] < t.shape[1]: return None
    r = cv2.matchTemplate(G, np.ascontiguousarray(t[..., :3]), cv2.TM_SQDIFF, mask=np.repeat(m[..., None], 3, -1)) / (m.sum() * 3)
    v, _, q, _ = cv2.minMaxLoc(r); return (v, s, (xa + q[0], ya + q[1]))

def aplica(img, log=print, pular=()):
    """acha a barra de Excitação (âncora) e deduz escala/posição da tela; confere cada peça no lugar previsto"""
    r = acha(img, 'excita', lim=4000); ref = 'excita'
    if r is None: r = acha(img, 'medidor'); ref = 'medidor'
    if r is None: log('  hud: não achei'); return
    s = r[1]; ox, oy = r[2][0] - s * LAYOUT[ref][0], r[2][1] - s * LAYOUT[ref][1]
    for nome in PECAS:
        if nome in pular: continue
        q = local(img, nome, s, ox + s * LAYOUT[nome][0], oy + s * LAYOUT[nome][1])
        ok = q is not None and q[0] < LOCAL[nome]
        log(f'  hud {nome}: ' + (f'escala {q[1]:.3f} em {q[2]} (erro {q[0]:.0f})' if q else '-') + ('' if ok else ' PULEI'))
        if ok: troca(img, nome, q)
