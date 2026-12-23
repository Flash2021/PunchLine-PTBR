"""Texto de cor lisa (fonte grotesca da interface) com as letras ORIGINAIS recortadas das texturas.
Cada letra fica guardada no tamanho nativo (cobertura 0..1) com a posição em relação à linha de base.
Separação: componentes conectados (pingo do i/j e acentos juntam com a letra de baixo); letras grudadas
são divididas na coluna de menos tinta.
Uso típico:
    b = Banco('opcoes')
    b.amostra(rgba, (x0, y0, x1, y1), 'BGM Volume', 'claro')
    M, base = b.render('Volume da Música')      # cobertura + y da linha de base
"""
import numpy as np
from scipy import ndimage

def cobertura(A, modo):
    A = A.astype(np.float32); a = A[..., 3] / 255
    if modo == 'claro': return a * np.clip((A[..., :3].min(-1) - 90) / 110, 0, 1)
    if modo == 'escuro': return a * np.clip((150 - A[..., :3].max(-1)) / 110, 0, 1)
    if modo == 'alfa': return a
    if modo.startswith('cor='):
        c = np.array([int(modo[4 + i:6 + i], 16) for i in (0, 2, 4)], np.float32)
        return a * np.clip((70 - np.abs(A[..., :3] - c).max(-1)) / 40, 0, 1)
    raise ValueError(modo)

def _componentes(m, lim=0.25):
    lab, n = ndimage.label(m > lim)
    objs = ndimage.find_objects(lab)
    cs = []
    for i, sl in enumerate(objs):
        if sl is None: continue
        area = int((lab[sl] == i + 1).sum())
        if area < 3: continue
        cs.append(dict(i=i + 1, y0=sl[0].start, y1=sl[0].stop, x0=sl[1].start, x1=sl[1].stop, area=area))
    return lab, cs

class Banco:
    def __init__(self, nome):
        self.nome = nome; self.g = {}; self.gaps = []; self.esps = []; self.caps = []; self.xs = []

    def amostra(self, rgba, box, texto, modo, origem='', limiar=0.25):
        x0, y0, x1, y1 = box
        m = cobertura(np.asarray(rgba)[y0:y1, x0:x1], modo)
        lab, cs = _componentes(m, limiar)
        if not cs: raise ValueError(f'{texto}: sem tinta')
        # linha de base: fundo mais comum das componentes grandes (ignora descendentes)
        H = max(c['y1'] - c['y0'] for c in cs)
        grandes = [c for c in cs if c['y1'] - c['y0'] > 0.45 * H]
        base = int(np.median([c['y1'] for c in grandes]))
        # junta marcas pequenas (pingos, acentos) com a componente de baixo que cobre o mesmo x
        cs.sort(key=lambda c: c['x0'])
        pequenas = [c for c in cs if (c['y1'] - c['y0']) < 0.35 * H and c['y1'] < base - 0.4 * H]
        corpo = [c for c in cs if c not in pequenas]
        for p in pequenas:
            cx = (p['x0'] + p['x1']) / 2
            sob = [c for c in corpo if c['x0'] - 1 <= cx <= c['x1'] + 1]
            if sob: sob[0].setdefault('extra', []).append(p)
            else: corpo.append(p)          # apóstrofo, aspas: peça própria
        letras = [ch for ch in texto if ch != ' ']
        corpo.sort(key=lambda c: (c['x0'] + c['x1']) / 2)
        # componentes que cobrem 2+ letras (grudadas): divide a mais larga na coluna de menos tinta
        pecas = [dict(c) for c in corpo]
        while len(pecas) < len(letras):
            k = max(range(len(pecas)), key=lambda j: (pecas[j]['x1'] - pecas[j]['x0']) / max(1, pecas[j]['y1'] - pecas[j]['y0']))
            p = pecas[k]; w = p['x1'] - p['x0']
            sub = m[:, p['x0']:p['x1']] * np.isin(lab[:, p['x0']:p['x1']], [p['i']] + [e['i'] for e in p.get('extra', [])])
            col = sub.sum(0); lo, hi = int(w * 0.3), int(w * 0.7)
            cx = p['x0'] + lo + int(np.argmin(col[lo:hi]))
            a = dict(p, x1=cx, corte=(p['x0'], cx)); b = dict(p, x0=cx, corte=(cx, p['x1']), extra=[])
            a['extra'] = [e for e in p.get('extra', []) if (e['x0'] + e['x1']) / 2 < cx]
            b['extra'] = [e for e in p.get('extra', []) if (e['x0'] + e['x1']) / 2 >= cx]
            pecas[k:k + 1] = [a, b]
        if len(pecas) != len(letras):
            raise ValueError(f'{texto!r}: {len(pecas)} peças para {len(letras)} letras')
        # vãos e espaços
        pal = []; n = 0
        for c in texto:
            if c == ' ': pal.append(n - 1)
            else: n += 1
        for i in range(len(pecas) - 1):
            g = pecas[i + 1]['x0'] - pecas[i]['x1']
            (self.esps if i in pal else self.gaps).append(g)
        CAPS = 'ABCDEFGHIKLMNOPRSTUVWXYZ'
        caps = [base - p['y0'] for ch, p in zip(letras, pecas) if ch in CAPS]
        if caps: self.caps.append(int(np.median(caps)))
        xs = [base - p['y0'] for ch, p in zip(letras, pecas) if ch in 'xvwzmnrsuaceo']
        if xs: self.xs.append(int(np.median(xs)))
        cap_am = (self.caps[-1] if caps else None)
        for ch, p in zip(letras, pecas):
            ids = [p['i']] + [e['i'] for e in p.get('extra', [])]
            xa, xb = p['x0'], p['x1']
            for e in p.get('extra', []): xa = min(xa, e['x0']); xb = max(xb, e['x1'])
            sl = np.isin(lab, ids)
            g = np.where(sl, m, 0)[:, xa:xb]
            if 'corte' in p:   # letra vinda de divisão: só a parte do lado dela
                c0, c1 = p['corte']; g = g.copy(); g[:, :max(0, c0 - xa)] = 0; g[:, c1 - xa:] = 0
            # inclui a borda antisserrilhada (pixels fracos vizinhos)
            viz = ndimage.binary_dilation(sl, iterations=1)[:, xa:xb]
            g = np.maximum(g, np.where(viz, m[:, xa:xb], 0))
            if 'corte' in p:
                c0, c1 = p['corte']; g[:, :max(0, c0 - xa)] = 0; g[:, c1 - xa:] = 0
            ys = np.where(g.max(1) > 0.05)[0]
            g = g[ys.min():ys.max() + 1]
            item = dict(g=g, sobe=base - ys.min(), origem=origem or texto, cap=cap_am)
            self.g.setdefault(ch, []).append(item)
        return base

    # ------------------------------------------------------------------ montagem
    def tem(self, texto): return sorted({c for c in texto if c != ' ' and c not in self.g})

    def glifo(self, ch):
        return self.g[ch][0]

    def metricas(self):
        return dict(gap=float(np.median(self.gaps)) if self.gaps else 2.0,
                    esp=float(np.median(self.esps)) if self.esps else 10.0,
                    cap=int(np.median(self.caps)) if self.caps else 0, x=int(np.median(self.xs)) if self.xs else 0)

    def glifo_cap(self, ch, cap):
        it = self.g[ch][0]
        if not cap or not it.get('cap') or it['cap'] == cap: return it
        k = cap / it['cap']; g = it['g']
        from PIL import Image
        g2 = np.asarray(Image.fromarray(g, 'F').resize((max(1, int(round(g.shape[1] * k))), max(1, int(round(g.shape[0] * k)))), Image.LANCZOS), np.float32)
        return dict(it, g=np.clip(g2, 0, 1), sobe=int(round(it['sobe'] * k)), cap=cap)

    def render(self, texto, gap=None, esp=None, sx=1.0, ajustes=None, cap=None):
        """cobertura do texto e y da linha de base. cap: altura de maiúscula alvo (escala as letras de outras amostras)"""
        mt = self.metricas(); k = (cap / mt['cap']) if (cap and mt['cap']) else 1.0
        gap = mt['gap'] * k if gap is None else gap; esp = mt['esp'] * k if esp is None else esp
        if cap is None: cap = mt['cap'] or None
        glifo = lambda c: self.glifo_cap(c, cap)
        falt = self.tem(texto)
        if falt: raise KeyError(f'banco {self.nome}: faltam {falt}')
        sobe = max(glifo(c)['sobe'] for c in texto if c != ' ')
        desce = max(glifo(c)['g'].shape[0] - glifo(c)['sobe'] for c in texto if c != ' ')
        x = 0.0; pos = []; ant = None
        for c in texto:
            if c == ' ': x += esp; ant = None; continue
            if ant is not None:
                x += gap + (ajustes or {}).get(ant + c, 0)
            pos.append((x, c)); x += glifo(c)['g'].shape[1]; ant = c
        W = int(np.ceil(x)) + 2; Hh = sobe + desce + 2
        can = np.zeros((Hh, W), np.float32)
        for xx, c in pos:
            it = glifo(c); g = it['g']; y = sobe - it['sobe']
            xi = int(np.floor(xx)); fr = xx - xi
            gg = g if fr < 0.01 else ndimage.shift(np.pad(g, ((0, 0), (0, 1))), (0, fr), order=1)
            h, w = gg.shape; can[y:y + h, xi:xi + w] = np.maximum(can[y:y + h, xi:xi + w], gg[:, :min(w, W - xi)])
        if sx != 1.0:
            from PIL import Image
            can = np.asarray(Image.fromarray(can, 'F').resize((max(1, int(round(W * sx))), Hh), Image.LANCZOS), np.float32)
        self.posicoes = pos
        return np.clip(can, 0, 1), sobe

    def folha(self, caminho):
        from PIL import Image, ImageDraw
        chs = sorted(self.g); tiles = []
        for ch in chs:
            g = self.g[ch][0]['g']
            t = np.ones((g.shape[0] + 16, g.shape[1] + 8)); t[2:2 + g.shape[0], 4:4 + g.shape[1]] = 1 - g
            im = Image.fromarray((t * 255).astype(np.uint8)).convert('RGB'); tiles.append((ch, im))
        W = 1400; x = y = 0; rowh = max(t.height for _, t in tiles) + 14
        out = Image.new('RGB', (W, rowh * (1 + sum(t.width for _, t in tiles) // (W - 60) + 1)), 'white'); d = ImageDraw.Draw(out)
        for ch, t in tiles:
            if x + t.width > W: x = 0; y += rowh
            out.paste(t, (x, y)); d.text((x + 2, y + rowh - 14), ch, fill=(200, 0, 0)); x += t.width + 6
        out.save(caminho)

# ------------------------------------------------------------------ letras montadas (pedaços das originais)
from PIL import Image as _I, ImageDraw as _D
SS = 4
def _up(g): return np.asarray(_I.fromarray(g.astype(np.float32), 'F').resize((g.shape[1] * SS, g.shape[0] * SS), _I.BICUBIC), np.float32)
def _down(g, w, h): return np.clip(np.asarray(_I.fromarray(g, 'F').resize((w, h), _I.BOX), np.float32), 0, 1)
def _traco(b):
    l = b.glifo('l')['g']; return float((l > 0.5).sum(1)[l.shape[0] // 4: 3 * l.shape[0] // 4].mean())

def _novo(b, ch, g, sobe, origem):
    b.g[ch] = [dict(g=np.clip(g, 0, 1).astype(np.float32), sobe=int(sobe), origem=origem, cap=b.metricas()['cap'] or None)]

def monta_agudo(b, ch, base, alt=None, sem_pingo=False):
    """letra + acento agudo: cunha inclinada na grossura do traço, acima da altura-x"""
    it = b.glifo(base); g = it['g'].copy(); sobe = it['sobe']; xh = b.metricas()['x']
    if sem_pingo:   # tira o pingo do i (tudo acima da altura-x com folga)
        corte = sobe - xh - 1
        if corte > 0: g[:corte] = 0
        ys = np.where(g.max(1) > 0.05)[0]; g = g[ys.min():]; sobe = sobe - ys.min()
    t = _traco(b); alt = alt or 0.30 * b.metricas()['cap']; folga = 0.12 * b.metricas()['cap']
    novo_sobe = int(round(xh + folga + alt))
    H = max(g.shape[0] - sobe, 0) + novo_sobe + 1; W = max(g.shape[1], int(t * 3))
    can = np.zeros((H, W), np.float32); y0 = novo_sobe - sobe; x0 = (W - g.shape[1]) // 2
    can[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] = g
    U = np.zeros((H * SS, W * SS), np.float32); im = _I.fromarray(U, 'F'); d = _D.Draw(im)
    cx = (W / 2 + 0.15 * t) * SS; yb = (novo_sobe - xh - folga) * SS; ya = yb - alt * SS
    tw = t * 1.05 * SS
    d.polygon([(cx - tw * 0.9, yb), (cx - tw * 0.15, yb), (cx + tw * 1.0, ya), (cx + tw * 0.05, ya)], fill=1.0)
    ac = _down(np.asarray(im, np.float32), W, H)
    g2 = np.maximum(can, ac); xs = np.where(g2.max(0) > 0.05)[0]; g2 = g2[:, xs.min():xs.max() + 1]
    _novo(b, ch, g2, novo_sobe, f'{base} + agudo')

def monta_f(b):
    """f: haste do l (altura de ascendente), barra do t, braço do r no topo"""
    l = b.glifo('l'); t_ = b.glifo('t'); r = b.glifo('r'); xh = b.metricas()['x']
    T = _traco(b)
    sobe = l['sobe']; H = l['g'].shape[0]
    # braço do r: parte à direita da haste, acima de metade da altura-x
    rg = r['g']; hst = int(round(T)) + 1
    braco = rg[:max(2, int(rg.shape[0] * 0.55)), hst - 1:]
    # barra do t: linhas da barra (as mais largas perto da altura-x)
    tg = t_['g']; perfil = (tg > 0.5).sum(1); ytb = int(np.argmax(perfil[:int(len(perfil) * 0.7)]))
    lin = [y for y in range(len(perfil)) if perfil[y] >= 0.8 * perfil[ytb] and abs(y - ytb) < T * 1.5]
    barra = tg[min(lin):max(lin) + 1]
    W = max(tg.shape[1], hst + braco.shape[1] - 1) + 1
    can = np.zeros((H, W), np.float32)
    # haste: colunas do l, alinhadas à esquerda da barra do t
    lx = np.where(l['g'].max(0) > 0.5)[0]; haste = l['g'][:, lx.min():lx.max() + 1]
    hx = int(np.where(tg.max(0) > 0.5)[0][np.argmax((tg > 0.5).sum(0))]) - haste.shape[1] // 2
    hx = max(0, min(hx, W - haste.shape[1]))
    can[:, hx:hx + haste.shape[1]] = np.maximum(can[:, hx:hx + haste.shape[1]], haste)
    # tira o topo reto da haste e põe o braço curvado
    topo = int(round(T * 1.2)); can[:topo, :] = 0
    bx = hx; can[:braco.shape[0], bx:bx + braco.shape[1]] = np.maximum(can[:braco.shape[0], bx:bx + braco.shape[1]], braco[:, :W - bx])
    # barra na altura-x
    yb = sobe - (t_['sobe'] - min(lin))
    can[yb:yb + barra.shape[0], :barra.shape[1]] = np.maximum(can[yb:yb + barra.shape[0], :barra.shape[1]], barra[:, :W])
    xs = np.where(can.max(0) > 0.05)[0]; can = can[:, xs.min():xs.max() + 1]
    _novo(b, 'f', can, sobe, 'l + barra do t + braço do r')

def monta_z(b):
    """z: barras de cima/baixo e diagonal na grossura do traço, largura do x"""
    x = b.glifo('x'); xh = b.metricas()['x']; T = _traco(b)
    W = x['g'].shape[1]; H = x['g'].shape[0]; sobe = x['sobe']
    U = _I.new('F', (W * SS, H * SS), 0); d = _D.Draw(U)
    t = T * SS * 0.92; h = H * SS; w = W * SS; m = 0.04 * w
    d.rectangle([m, 0, w - m, t], fill=1.0); d.rectangle([m, h - t, w - m, h], fill=1.0)
    td = T * SS * 1.12
    d.polygon([(w - m - td, t - 1), (w - m, t - 1), (m + td, h - t + 1), (m, h - t + 1)], fill=1.0)
    _novo(b, 'z', _down(np.asarray(U, np.float32), W, H), sobe, 'barras + diagonal')


def escreve(im, box, M, sobe, x0, base, cor, apaga_box=None, maxw=None, log=None, nome=''):
    """apaga a caixa (alfa 0) e escreve a cobertura M (linha de base em 'sobe') com a cor dada,
    começando em x0 e com a linha de base em y=base (coordenadas da textura)."""
    if apaga_box:
        a0, b0, a1, b1 = apaga_box; im[b0:b1, a0:a1] = 0
    H, W = M.shape; y0 = base - sobe
    X0, Y0, X1, Y1 = box
    if maxw and W > maxw and log is not None: log.append(f'AVISO {nome}: {W} px > {maxw}')
    x1 = min(x0 + W, X1); y1 = min(y0 + H, Y1); ya = max(y0, Y0)
    if y0 < Y0 or y0 + H > Y1 or x0 + W > X1:
        if log is not None and (M[max(0, Y0 - y0):Y1 - y0, :X1 - x0].sum() < M.sum() - 0.5): log.append(f'AVISO {nome}: passa da célula')
    m = M[ya - y0:y1 - y0, :x1 - x0]
    reg = im[ya:y1, x0:x1].astype(np.float32)
    a_old = reg[..., 3:4] / 255; a_new = m[..., None]
    ao = a_new + a_old * (1 - a_new)
    rgb = (np.asarray(cor, np.float32) * a_new + reg[..., :3] * a_old * (1 - a_new)) / np.maximum(ao, 1e-6)
    im[ya:y1, x0:x1] = np.dstack([np.clip(rgb, 0, 255), np.clip(ao * 255, 0, 255)]).astype(np.uint8)

def medida(im, box, modo):
    """posição da tinta original: x0, linha de base, cor média (pixels fortes)"""
    x0, y0, x1, y1 = box; A = np.asarray(im)[y0:y1, x0:x1]
    m = cobertura(A, modo)
    lab, cs = _componentes(m)
    H = max(c['y1'] - c['y0'] for c in cs); grandes = [c for c in cs if c['y1'] - c['y0'] > 0.45 * H]
    base = int(np.median([c['y1'] for c in grandes]))
    xs = np.where(m.max(0) > 0.25)[0]; ys = np.where(m.max(1) > 0.25)[0]
    forte = m > 0.9
    cor = np.median(A[..., :3][forte], 0) if forte.any() else np.array([255, 255, 255])
    return dict(x0=x0 + int(xs.min()), x1=x0 + int(xs.max()) + 1, y0=y0 + int(ys.min()), y1=y0 + int(ys.max()) + 1, base=y0 + base, cor=cor)

def _traco_de(b, ch):
    l = b.glifo(ch)['g']; return float((l > 0.5).sum(1)[l.shape[0] // 4: 3 * l.shape[0] // 4].mean())

def monta_acento(b, ch, base, tipo, sem_pingo=False, haste='l', esc=1.0, til_larg=None, til_alt=None):
    """acento (agudo, grave, til, circ) acima da letra base, ou cedilha embaixo; grossura do traço do banco"""
    it = b.glifo(base); g = it['g'].copy(); sobe = it['sobe']
    cap = it.get('cap') or b.metricas()['cap']
    if sem_pingo:
        xh = int(round(cap * 0.72)); corte = sobe - xh - 1
        if corte > 0: g[:corte] = 0
        ys = np.where(g.max(1) > 0.05)[0]; g = g[ys.min():]; sobe = sobe - ys.min()
    T = _traco_de(b, haste) * (cap / (b.glifo(haste).get('cap') or cap)) * esc
    desce = g.shape[0] - sobe
    if tipo == 'cedilha':
        alt = 0.30 * cap; novo_sobe = sobe; H = int(np.ceil(sobe + max(desce, alt + 0.05 * cap))) + 1
    else:
        alt = (0.26 if tipo != 'til' else (til_alt or 0.24)) * cap; folga = (0.12 if tipo != 'til' else 0.09) * cap
        novo_sobe = int(round(sobe + folga + alt)); H = novo_sobe + desce + 1
    W = max(g.shape[1], int(T * 3.2))
    can = np.zeros((H, W), np.float32); y0 = novo_sobe - sobe; x0 = (W - g.shape[1]) // 2
    can[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] = g
    U = _I.new('F', (W * SS, H * SS), 0); d = _D.Draw(U); t = T * SS; cx = W / 2 * SS
    if tipo == 'agudo':
        yb = (novo_sobe - sobe - folga) * SS; ya = yb - alt * SS; cx += 0.15 * t
        d.polygon([(cx - t * 0.9, yb), (cx - t * 0.1, yb), (cx + t * 1.0, ya), (cx + t * 0.1, ya)], fill=1.0)
    elif tipo == 'grave':
        yb = (novo_sobe - sobe - folga) * SS; ya = yb - alt * SS; cx -= 0.15 * t
        d.polygon([(cx + t * 0.9, yb), (cx + t * 0.1, yb), (cx - t * 1.0, ya), (cx - t * 0.1, ya)], fill=1.0)
    elif tipo == 'circ':
        yb = (novo_sobe - sobe - folga) * SS; ya = yb - alt * SS; w = g.shape[1] * 0.36 * SS
        d.line([(cx - w, yb), (cx, ya + t * 0.4), (cx + w, yb)], fill=1.0, width=int(t * 0.9), joint='curve')
    elif tipo == 'til':
        yb = (novo_sobe - sobe - folga) * SS; ya = yb - alt * SS; w = (g.shape[1] * til_larg if til_larg else min(g.shape[1] * 0.34, T * 1.9)) * SS
        tw = t * 0.75; xs = np.linspace(-1, 1, 80); amp = max((alt * SS - tw) / 2, 0.6 * tw); ym = (ya + yb) / 2
        pts = [(cx + w * x, ym - amp * np.sin(np.pi * x)) for x in xs]
        for (xa_, ya_), (xb_, yb_) in zip(pts, pts[1:]): d.line([(xa_, ya_), (xb_, yb_)], fill=1.0, width=int(round(tw)))
        for xq, yq in (pts[0], pts[-1]): d.ellipse([xq - tw / 2, yq - tw / 2, xq + tw / 2, yq + tw / 2], fill=1.0)
    elif tipo == 'cedilha':
        yt = novo_sobe * SS - t * 0.2; cx -= 0.05 * t
        d.rectangle([cx - t * 0.35, yt, cx + t * 0.35, yt + alt * SS * 0.45], fill=1.0)
        d.arc([cx - t * 1.2, yt + alt * SS * 0.35, cx + t * 0.9, yt + alt * SS], 250, 140, fill=1.0, width=int(t * 0.65))
    ac = _down(np.asarray(U, np.float32), W, H)
    g2 = np.maximum(can, ac); xs = np.where(g2.max(0) > 0.05)[0]; g2 = g2[:, xs.min():xs.max() + 1]
    b.g[ch] = [dict(g=g2, sobe=int(novo_sobe), origem=f'{base} + {tipo}', cap=cap)]

def monta_z2(b, ch='Z', base='X', haste='I'):
    x = b.glifo(base); T = _traco_de(b, haste)
    W = x['g'].shape[1]; H = x['g'].shape[0]; sobe = x['sobe']
    U = _I.new('F', (W * SS, H * SS), 0); d = _D.Draw(U)
    t = T * SS * 0.80; h = H * SS; w = W * SS; m = 0.03 * w; td = T * SS * 1.05
    d.rectangle([m, 0, w - m, t], fill=1.0); d.rectangle([m, h - t, w - m, h], fill=1.0)
    d.polygon([(w - m - td, t - 1), (w - m, t - 1), (m + td, h - t + 1), (m, h - t + 1)], fill=1.0)
    b.g[ch] = [dict(g=_down(np.asarray(U, np.float32), W, H), sobe=sobe, origem='barras + diagonal', cap=x.get('cap'))]

def preenche(im, box, mascara=None):
    """apaga o que está na caixa interpolando, coluna a coluna, a cor de cima e de baixo (fundo liso ou degradê vertical)"""
    x0, y0, x1, y1 = box; A = im.astype(np.float32)
    top = A[y0 - 1, x0:x1]; bot = A[y1, x0:x1]
    t = ((np.arange(y0, y1) - (y0 - 1)) / (y1 - y0 + 1))[:, None, None]
    fill = top[None] * (1 - t) + bot[None] * t
    if mascara is None: im[y0:y1, x0:x1] = np.clip(fill, 0, 255).astype(np.uint8)
    else:
        m = mascara[..., None]; im[y0:y1, x0:x1] = np.clip(A[y0:y1, x0:x1] * (1 - m) + fill * m, 0, 255).astype(np.uint8)

def pinta(im, M, sobe, x0, base, cor):
    """compõe cobertura M com a cor sobre o que já existe (mantém alfa do fundo); recorta nas bordas"""
    H, W = M.shape; y0 = base - sobe
    ya, xa = max(0, y0), max(0, x0); yb, xb = min(im.shape[0], y0 + H), min(im.shape[1], x0 + W)
    if ya >= yb or xa >= xb: return
    reg = im[ya:yb, xa:xb].astype(np.float32); m = M[ya - y0:yb - y0, xa - x0:xb - x0, None]
    reg[..., :3] = reg[..., :3] * (1 - m) + np.asarray(cor, np.float32) * m
    reg[..., 3:] = np.maximum(reg[..., 3:], m * 255)
    im[ya:yb, xa:xb] = np.clip(reg, 0, 255).astype(np.uint8)

def monta_L(b, base='E', haste='I'):
    """L: haste e barra de baixo do E (tira as barras de cima e do meio)"""
    it = b.glifo(base); g = it['g'].copy(); T = _traco_de(b, haste) * ((it.get('cap') or 1) / (b.glifo(haste).get('cap') or it.get('cap') or 1))
    perfil = (g > 0.5).sum(1); barra = perfil > 0.6 * g.shape[1]
    baixo = np.where(barra)[0]; yb = baixo.max()
    while yb - 1 in baixo: yb -= 1          # início do último bloco de barra (a de baixo)
    meio = g[~barra]; hs = int(np.where(meio.mean(0) > 0.5)[0].max()) + 1   # borda direita da haste
    g[:yb, hs + 1:] = 0
    b.g['L'] = [dict(it, g=g, origem='E sem barras de cima')]


def inpinta(im, box, mascara, raio=4):
    """apaga os pixels da máscara reconstruindo o fundo (cv2 Telea); box = região, mascara do tamanho da box"""
    import cv2
    x0, y0, x1, y1 = box; reg = im[y0:y1, x0:x1]
    mk = (np.asarray(mascara) > 0).astype(np.uint8) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(reg[..., :3]), mk, raio, cv2.INPAINT_TELEA)
    al = cv2.inpaint(np.ascontiguousarray(reg[..., 3]), mk, raio, cv2.INPAINT_TELEA)
    im[y0:y1, x0:x1] = np.dstack([rgb, al])

def monta_j(b):
    """j: i (com pingo) até a linha de base + a cauda do g embaixo, alinhando a haste do i com a haste direita do g"""
    i = b.glifo('i'); g = b.glifo('g')
    gi = i['g']; gg = g['g']; ki = i.get('cap'); kg = g.get('cap')
    if ki and kg and ki != kg: g = b.glifo_cap('g', ki); gg = g['g']
    cauda = gg[g['sobe'] - 3:]                    # abaixo da linha de base (com 3 linhas de emenda)
    hs_g = np.where((gg[max(0, g['sobe'] - 4):g['sobe']] > 0.5).any(0))[0].max()   # borda direita da haste do g
    hs_i = np.where((gi[-4:] > 0.5).any(0))[0].max()
    # alinha pela haste: borda direita do g logo abaixo da linha de base
    hs_g = np.where((gg[g['sobe'] + 1:g['sobe'] + 4] > 0.5).any(0))[0].max()
    dx = hs_g - hs_i
    W = max(gg.shape[1], gi.shape[1] + max(0, dx)); H = i['sobe'] - 3 + cauda.shape[0]
    can = np.zeros((H, W), np.float32)
    can[:i['sobe'], max(0, dx):max(0, dx) + gi.shape[1]] = gi[:i['sobe']]
    # só a parte da cauda do g que pertence à haste direita e ao gancho (tira a barriga, que fica acima da base)
    cc = cauda.copy(); larg_h = gi.shape[1]
    cc[:, :max(0, hs_g - int(2.0 * larg_h))] = 0          # gancho curto para a esquerda
    cc[:3, :max(0, dx)] = 0                               # emenda: só a haste
    can[i['sobe'] - 3:, :cc.shape[1]] = np.maximum(can[i['sobe'] - 3:, :cc.shape[1]], cc)
    xs = np.where(can.max(0) > 0.05)[0]; can = can[:, xs.min():xs.max() + 1]
    b.g['j'] = [dict(i, g=can, origem='i + cauda do g')]

def monta_cond_extras(b):
    """fonte condensada: B (topo do R + base do D), G (C + haste/barra), Q (O + perna)"""
    R_ = b.glifo('R'); D_ = b.glifo('D'); C_ = b.glifo('C'); O_ = b.glifo('O')
    cap = R_.get('cap')
    D = b.glifo_cap('D', cap)['g'] if D_.get('cap') != cap else D_['g']
    Rg = R_['g']; h = Rg.shape[0]; w = max(Rg.shape[1], D.shape[1]); meio = int(h * 0.5)
    Bm = np.zeros((h, w), np.float32); Bm[:meio, :Rg.shape[1]] = Rg[:meio]
    Dd = D[:h] if D.shape[0] >= h else np.pad(D, ((0, h - D.shape[0]), (0, 0)))
    Bm[meio:, :Dd.shape[1]] = np.maximum(Bm[meio:, :Dd.shape[1]], Dd[meio:])
    b.g['B'] = [dict(R_, g=Bm, origem='topo do R + base do D')]
    Cc = b.glifo_cap('C', cap) if C_.get('cap') != cap else C_; g = Cc['g'].copy(); T = _traco_de(b, 'I')
    hh, ww = g.shape; t = int(round(T))
    g[int(hh * 0.52):hh - 1, ww - t:ww] = np.maximum(g[int(hh * 0.52):hh - 1, ww - t:ww], 1.0)
    g[int(hh * 0.52):int(hh * 0.52) + t, int(ww * 0.5):ww] = 1.0
    b.g['G'] = [dict(Cc, g=g, origem='C + haste e barra')]
    Oo = b.glifo_cap('O', cap) if O_.get('cap') != cap else O_; g = np.pad(Oo['g'].copy(), ((0, int(T)), (0, int(T))))
    hh, ww = g.shape
    from PIL import Image as _Im, ImageDraw as _Dr
    U = _Im.new('F', (ww * SS, hh * SS), 0); d = _Dr.Draw(U)
    d.line([(ww * 0.55 * SS, hh * 0.70 * SS), (ww * SS - 1, hh * SS - 1)], fill=1.0, width=int(T * SS))
    g = np.maximum(g, _down(np.asarray(U, np.float32), ww, hh))
    b.g['Q'] = [dict(Oo, g=g, origem='O + perna')]
