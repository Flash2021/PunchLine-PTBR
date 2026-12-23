"""Títulos de tela na fonte lilás (cabecalho.py): banco com MUSIC + PANTS GALLERY + CHAPTER SELECT;
letras que faltam (O, D...) vêm das silhuetas dos botões do menu; acentos desenhados na mesma espessura."""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import cabecalho as C, botoes as B

def P(f): return np.asarray(Image.open(os.path.join(R, 'extraido/png/ui', f + '.png')).convert('RGBA'))

ACENTOS = {'Ú': ('U', 'agudo'), 'Í': ('I', 'agudo'), 'Á': ('A', 'agudo'), 'Ó': ('O', 'agudo'), 'É': ('E', 'agudo'),
           'Ç': ('C', 'cedilha'), 'Õ': ('O', 'til'), 'Ã': ('A', 'til')}

_cache = {}
def fonte_lilas():
    if 'lilas' in _cache: return _cache['lilas']
    f = C.Fonte()
    f.amostra(P('ui_music__music_004'), (0, 192, 416, 320), 'MUSIC')
    f.amostra(P('ui_gallery__gallery_001'), (0, 0, 960, 130), 'PANTS GALLERY')
    ch = P('ui_chapter__chapter_002')
    rot = np.rot90(ch[1200:2260, 2415:2520], 1).copy()       # CHAPTER SELECT na vertical -> horizontal
    try: f.amostra(rot, (0, 0, rot.shape[1], rot.shape[0]), 'CHAPTERSELECT')
    except ValueError as e: print('aviso chapter:', e)
    f.tabela(); f.sombra()
    adv = P('ui_advmenu__advmenu_001'); Gb = B.letras(adv); B.constroi(Gb)
    _cache['lilas'] = (f, Gb); return f, Gb

def itens(f, Gb, texto, ac_dy=6):
    out = []
    for c in texto:
        if c == ' ': out.append(('esp',)); continue
        b, ac = ACENTOS.get(c, (c, None))
        lil = _cache.get('lilas', (None,))[0]
        if b in f.L: out.append(('l', f.L[b][0]))
        elif b in Gb: out.append(('l', dict(m=Gb[b][0]['m'], rgb=None)))
        else:                                   # letra de outra cor da mesma família: só o formato, pintado pela tabela
            m = lil.L[b][0]['m']; k = f.H() / m.shape[0]
            from PIL import Image as _I
            m = np.asarray(_I.fromarray((m * 255).astype(np.uint8)).resize((max(1, round(m.shape[1] * k)), f.H()), _I.LANCZOS)) > 127
            out.append(('l', dict(m=m, rgb=None)))
        if ac:
            am = B.acento2(ac, out[-1][1]['m'].shape[1])
            if ac == 'cedilha': out.append(('ac', dict(m=am), 0, -(f.H() + am.shape[0] + 2)))
            else: out.append(('ac', dict(m=am), 2 if ac == 'agudo' else 0, ac_dy))
    return out

def escreve(im, f, Gb, texto, box, H_alvo, gap=5, esp=28, alinha='esq', x_ini=None, base=None, maxw=None):
    """limpa a caixa (transparente) e escreve o título; base = linha de baixo das letras"""
    x0, y0, x1, y1 = box
    rgba, ox, oy, W = C.compoe(f, itens(f, Gb, texto), H_alvo, gap, esp)
    if maxw and W > maxw:
        rgba, ox, oy, W = C.compoe(f, itens(f, Gb, texto), H_alvo, gap, esp, sx=maxw / W)
    im[y0:y1, x0:x1] = 0
    xi = x_ini if x_ini is not None else x0
    if alinha == 'centro': xi = int(round((x0 + x1) / 2 - W / 2))
    C.cola(im, rgba, xi - ox, base - H_alvo - oy)
    return W
