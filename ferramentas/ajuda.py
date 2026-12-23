"""Barras de ajuda (ícones de botão + texto branco sobre faixa preta): mantém os ícones originais e
reescreve os textos em PT com o banco da fonte grotesca, reposicionando os ícones conforme o tamanho novo."""
import numpy as np
from scipy import ndimage
import grotesca as G

def analisa(im, box, forcados=None):
    """ícones (componentes altos e cheios) e textos (o resto) da faixa"""
    x0, y0, x1, y1 = box
    m = G.cobertura(im[y0:y1, x0:x1], 'claro'); lab, n = ndimage.label(m > 0.5)
    comps = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None: continue
        comps.append((sl[1].start, sl[1].stop, sl[0].start, sl[0].stop, i + 1))
    if not comps: return [], [], m
    hs = sorted(c[3] - c[2] for c in comps); cap = hs[len(hs) // 2]
    hmax = max(c[3] - c[2] for c in comps)
    def cheio(c):
        return (m[c[2]:c[3], c[0]:c[1]] > 0.5).mean() > 0.55
    icones = [c for c in comps if (c[3] - c[2]) >= 0.75 * hmax and (c[1] - c[0]) >= 30 and cheio(c)]
    if forcados:   # faixas x (relativas à caixa) que são ícones, mesmo em pedaços
        icones = [c for c in icones if not any(a <= c[0] < b for a, b in forcados)]
        for a, b in forcados:
            ys = np.where((m[:, a:b] > 0.5).any(1))[0]; icones.append((a, b, ys.min(), ys.max() + 1, -1))
    icones.sort()
    # textos: tinta entre ícones
    resto = np.isin(lab, [c[4] for c in comps if c not in icones]) * m
    for c in icones: resto[:, c[0]:c[1]] = 0
    cols = resto.max(0) > 0.2; textos = []
    limites = [0] + [v for c in icones for v in (c[0], c[1])] + [m.shape[1]]
    for a, b in zip(limites[::2], limites[1::2]):
        xs = np.where(cols[a:b])[0]
        if len(xs): textos.append((a + xs.min(), a + xs.max() + 1))
    return icones, textos, m

def refaz(im, orig, box, pts, banco, log, fundo=(0, 0, 0, 255), colunas=None, nome='', forcados=None, cor=(255, 255, 255)):
    """box: faixa (x0,y0,x1,y1) com os ícones e textos; pts: textos PT na ordem. Devolve as posições x dos ícones."""
    x0, y0, x1, y1 = box
    icones, textos, m = analisa(orig, box, forcados)
    seq = []   # ('i', sprite rgba, x_orig) / ('t', idx)
    for c in icones: seq.append(('i', c[0]))
    for k, t in enumerate(textos): seq.append(('t', t[0], k))
    seq.sort(key=lambda s: s[1])
    if sum(1 for s in seq if s[0] == 't') != len(pts):
        raise ValueError(f'{nome}: {len(textos)} textos achados, {len(pts)} traduções')
    # medidas originais
    mt = [(t, ) for t in textos]
    sub = m
    ys = np.where((sub > 0.5).any(1))[0]
    # linha de base e cap do texto: pelas componentes de altura mediana
    lab, n = ndimage.label(sub > 0.5); objs = [o for o in ndimage.find_objects(lab) if o]
    hs = sorted(o[0].stop - o[0].start for o in objs); capm = hs[len(hs) // 2]
    baixos = [o[0].stop for o in objs if abs((o[0].stop - o[0].start) - capm) <= 1]
    base = y0 + int(np.median(baixos))
    caps = []
    for a, b in textos:   # primeira letra de cada texto (maiúscula): altura até a linha de base
        col = sub[:, a:a + 4] > 0.5; ys_ = np.where(col.any(1))[0]; caps.append(base - y0 - ys_.min())
    cap = int(np.median(caps))
    gaps_it = []; gaps_ti = []
    for a, b in zip(seq, seq[1:]):
        fa = (icones[[c[0] for c in icones].index(a[1])][1] if a[0] == 'i' else textos[a[2]][1])
        (gaps_it if a[0] == 'i' else gaps_ti).append(b[1] - fa)
    g_it = int(np.median(gaps_it)) if gaps_it else 14; g_ti = max(16, int(min(gaps_ti))) if gaps_ti else 20
    spr = {c[0]: orig[y0:y1, x0 + c[0]:x0 + c[1]].copy() for c in icones}
    # limpa tudo da faixa (do primeiro elemento ao fim) com a cor da faixa
    ini = seq[0][1]; fim = max([c[1] for c in icones] + [t[1] for t in textos])
    reg = im[y0:y1, x0 + ini - 2:x0 + fim + 3]
    tinta = ndimage.binary_dilation(m[:, ini - 2:fim + 3] > 0.02, iterations=2)
    reg[tinta] = fundo
    # largura total prevista; se passar da faixa, aperta os vãos e comprime os textos
    rend = {k: banco.render(p, cap=cap) for k, p in enumerate(pts)}
    larg_ic = sum(c[1] - c[0] for c in icones)
    total = larg_ic + sum(r[0].shape[1] for r in rend.values()) + g_it * len(icones) + g_ti * (len(seq) - len(icones) - 1 + (1 if seq[-1][0] == 'i' else 0))
    disp = (x1 - x0) - ini - 4
    if total > disp:
        falta = total - disp; corta = min(falta, (g_ti - 12) * max(1, len(pts) - 1)); g_ti -= corta / max(1, len(pts) - 1); falta -= corta
        if falta > 0:
            soma_t = sum(r[0].shape[1] for r in rend.values()); sx = max(0.8, 1 - falta / soma_t)
            rend = {k: banco.render(p, cap=cap, sx=sx) for k, p in enumerate(pts)}
            log.append(f'{nome}: textos comprimidos {sx:.2f}')
    g_ti = int(round(g_ti))
    x = ini; pos = []; ii = 0
    for s in seq:
        if s[0] == 'i':
            if colunas and ii < len(colunas): x = max(x, colunas[ii])
            sp = spr[s[1]]; w = sp.shape[1]
            alvo = im[y0:y1, x0 + x:x0 + x + w]
            a = sp[..., 3:4].astype(np.float32) / 255
            alvo[...] = np.clip(sp * a + alvo * (1 - a), 0, 255).astype(np.uint8)
            pos.append(x); ii += 1; x += w + g_it
        else:
            M, sobe = rend[s[2]]
            G.pinta(im, M, sobe, x0 + x, base, cor); x += M.shape[1] + g_ti
    fim_novo = x - g_ti
    if x0 + fim_novo > x1: log.append(f'AVISO {nome}: passa da faixa ({x0 + fim_novo} > {x1})')
    return pos
