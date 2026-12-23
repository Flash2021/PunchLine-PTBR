"""Manual (_data/image/win_manual.txp, 21 páginas 1920x1080; a 21 é a licença do Lua e fica em inglês).
Cada página: título na fonte lilás (listras refeitas) + blocos de texto. Bloco = caixa a limpar + texto PT
(linhas explícitas ou quebra automática), medidas (corpo, entrelinha, base) tiradas das linhas EN da própria caixa.
Ícones de botão no texto: [A] [B] [X] [Y] [L1] [R1] ... recortados da página original (caixas em ICONES)."""
import os, sys, re
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, titulos_tela as TT, cabecalho as C, manual_fonte as MF
SRC = os.path.join(R, 'extraido/steam/_data/image/win_manual.txp'); SAI = os.path.join(R, 'saida/_data/image/win_manual.txp')
PER = 362

# ------------------------------------------------------------------ título (barra listrada)
def titulo(im, A, texto, larg=1660):
    sat = A[..., :3].astype(int).max(-1) - A[..., :3].astype(int).min(-1)
    m = np.zeros(A.shape[:2], bool); m[:150, :larg] = True
    ouro = (A[..., 0] > 170) & (A[..., 1] > 130) & (A[..., 2] < 150)
    let = (sat > 40) & m & ~ouro; let[:, 1680:] = False
    suja = ndimage.binary_dilation(let, iterations=12) & m; suja[:, 1680:] = False
    H_, W_ = suja.shape; falta = suja.copy(); ys, xs = np.where(falta)
    for k in (1, -1, 2, -2, 3, -3, 4, -4):
        sx_ = xs + k * PER; ok = (sx_ >= 0) & (sx_ < 1680) & falta[ys, xs]
        ok[ok] &= ~suja[ys[ok], sx_[ok]]
        im[ys[ok], xs[ok]] = A[ys[ok], sx_[ok]]; falta[ys[ok], xs[ok]] = False
    if falta[:, 330:].any():                                 # sem fonte limpa na página: listras da página 14 (título curto)
        L = MF.pagina(14); f2 = falta.copy(); f2[:, :330] = False; im[f2] = L[f2]
    f, Gb = TT.fonte_lilas()
    if 'O' not in f.L:                                     # O do próprio manual (CONTROL)
        f.amostra(MF.pagina(3), (20, 15, 1000, 140), 'CONTROL')
        try: f.amostra(MF.pagina(9), (20, 15, 640, 140), 'ADV MENU')
        except ValueError as e: print('aviso ADV:', e)
        for ch in ('O', 'D', 'V'):                         # cor pela tabela da fonte (o manual tem outro tom de lilás)
            if ch in f.L: f.L[ch] = [dict(f.L[ch][-1], rgb=None)]
    if 'X' not in f.L:                                     # X: duas diagonais na grossura da haste do N
        from PIL import ImageDraw
        N = f.L['N'][0]['m']; h, w = N.shape; t = int(N[h // 2, :w // 3].sum()) or max(3, w // 4); SS = 4
        U = Image.new('L', (w * SS, h * SS), 0); d = ImageDraw.Draw(U); T = t * SS * 1.05
        d.polygon([(0, 0), (T, 0), (w * SS, h * SS), (w * SS - T, h * SS)], fill=255)
        d.polygon([(w * SS - T, 0), (w * SS, 0), (T, h * SS), (0, h * SS)], fill=255)
        f.L['X'] = [dict(m=np.asarray(U.resize((w, h), Image.BOX)) > 127, rgb=None, H=h, w=w)]
    if 'V' not in f.L:
        sp = np.array(Image.open(os.path.join(R, 'extraido/png/image/save_parts__save_title.png')).convert('RGBA')); f.amostra(sp, (40, 25, 370, 132), 'SAVE')
    rows = let.sum(1); corpo = np.where(rows > rows.max() * 0.15)[0]; H = int(corpo.max() - corpo.min() + 1); base = int(corpo.max() + 1)
    xs = np.where(let.any(0))[0]
    rgba, ox, oy, W = C.compoe(f, TT.itens(f, Gb, texto), H, 5, 28)
    if W > 1560: rgba, ox, oy, W = C.compoe(f, TT.itens(f, Gb, texto), H, 5, 28, sx=1560 / W)
    C.cola(im, rgba, int(xs.min()) - ox, base - H - oy)

# ------------------------------------------------------------------ texto
_BS = {}
def banco(tipo='escuro'):
    if tipo not in _BS:
        _B = MF.banco(tipo); _BS[tipo] = _B
        for ch, base, ta in (('á', 'a', 'agudo'), ('é', 'e', 'agudo'), ('ó', 'o', 'agudo'), ('ú', 'u', 'agudo'), ('â', 'a', 'circ'),
                               ('ê', 'e', 'circ'), ('ô', 'o', 'circ'), ('ã', 'a', 'til'), ('õ', 'o', 'til'), ('ç', 'c', 'cedilha'), ('à', 'a', 'grave')):
            if ch not in _B.g and base in _B.g:
                if ta == 'til': G.monta_acento(_B, ch, base, ta, til_larg=0.40, til_alt=0.17)
                else: G.monta_acento(_B, ch, base, ta)
        if 'í' not in _B.g: G.monta_acento(_B, 'í', 'i', 'agudo', sem_pingo=True)
        for ch, base, ta in (('É', 'E', 'agudo'), ('Á', 'A', 'agudo'), ('Í', 'I', 'agudo'), ('Ó', 'O', 'agudo'), ('Ú', 'U', 'agudo'), ('À', 'A', 'grave'),
                             ('Ç', 'C', 'cedilha'), ('Õ', 'O', 'til'), ('Ã', 'A', 'til'), ('Ê', 'E', 'circ'), ('Ô', 'O', 'circ'), ('Â', 'A', 'circ')):
            if ch not in _B.g and base in _B.g:
                if ta == 'til': G.monta_acento(_B, ch, base, ta, haste='I', til_larg=0.36, til_alt=0.15)
                else: G.monta_acento(_B, ch, base, ta, haste='I')
        if 'z' not in _B.g:                                  # z: barras do x/l e diagonal na grossura do l
            x = _B.g['x'][0]; h, w = x['g'].shape; t = max(2.0, float((_B.g['l'][0]['g'] > 0.5).sum(1).mean()))
            from PIL import ImageDraw; SS = 4; U = Image.new('F', (w * SS, h * SS), 0); d = ImageDraw.Draw(U); T = t * SS * 0.9
            d.rectangle([0, 0, w * SS, T], fill=1.0); d.rectangle([0, h * SS - T, w * SS, h * SS], fill=1.0)
            d.polygon([(w * SS - T * 1.25, T * 0.5), (w * SS, T * 0.5), (T * 1.25, h * SS - T * 0.5), (0, h * SS - T * 0.5)], fill=1.0)
            G._novo(_B, 'z', np.asarray(U.resize((w, h), Image.BOX), np.float32), x['sobe'], 'desenhado (grossura do l)')
        pt = _B.g['.'][0]; pg = pt['g']
        if '2' not in _B.g:                                   # 2 do "Room 102." da página 19
            sub = MF.linha_limpa(MF.pagina(19), (54, 398, 240, 442), False); bt = G.Banco('t')
            bt.amostra(sub, (0, 0, sub.shape[1], sub.shape[0]), 'Room 102.', 'escuro')
            _B.g['2'] = [dict(bt.g['.'][0], cap=27, origem='p19 Room 102 (o recorte junta "oo": o 2 cai na última peça)')]
        if '3' not in _B.g:                                   # 3 do "203." da página 20 (idem: cai na peça do '.')
            sub = MF.linha_limpa(MF.pagina(20), (1360, 418, 1445, 462), False); bt = G.Banco('t')
            bt.amostra(sub, (0, 0, sub.shape[1], sub.shape[0]), '203.', 'escuro')
            assert bt.g['.'][0]['g'].shape[1] >= 14
            _B.g['3'] = [dict(bt.g['.'][0], cap=29, origem='p20 203.')]
        if '*' not in _B.g:                                   # asterisco recortado da página 9 (*Quick save...)
            c = G.cobertura(MF.pagina(9)[645:675, 299:319], 'claro' if tipo == 'claro' else 'claro')
            lab, n = ndimage.label(c > 0.2); o = ndimage.find_objects(lab)[int(np.argmax(ndimage.sum(c > 0.2, lab, range(1, n + 1))))]
            g = c[o]; _B.g['*'] = [dict(g=g.astype(np.float32), sobe=681 - (645 + o[0].start), origem='p9 *', cap=30)]
        if 'X' not in _B.g:                                   # X = x esticado até a altura de maiúscula (traço afinado de volta)
            x = _B.g['x'][0]; cpx = x['cap'] or 40; h = int(round(cpx)); w = int(round(x['g'].shape[1] * 1.22))
            g = np.asarray(Image.fromarray((x['g'] * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
            g = ndimage.grey_erosion(g, size=(2, 1)) if h / x['g'].shape[0] > 1.25 else g
            _B.g['X'] = [dict(g=g, sobe=h, origem='x esticado', cap=cpx)]
        if '-' not in _B.g:                                   # hífen: barra na grossura da haste do l
            l = _B.g['l'][0]; cp = l['cap'] or l['sobe']; t = float((l['g'] > 0.5).sum(1).mean()) * 0.85
            w = int(round(cp * 0.34)); h = int(np.ceil(t)) + 2; g = np.zeros((h, w), np.float32); g[1:h - 1] = 1.0
            fr = t - int(t); g[h - 2] = fr if fr > 0.05 else 1.0
            it = dict(g=g, sobe=int(round(cp * 0.42)), origem='hífen (grossura do l)', cap=cp); _B.g['-'] = [it]
        if '!' not in _B.g:                                   # ! = haste do l afinada embaixo + ponto
            l = _B.g['l'][0]; hl = l['sobe']; hp = pg.shape[0]; gap = max(2, hp // 2); hh = hl - hp - gap
            w = max(l['g'].shape[1], pg.shape[1]); g = np.zeros((hl, w), np.float32)
            st = np.asarray(Image.fromarray((l['g'][:l['sobe']] * 255).astype(np.uint8)).resize((l['g'].shape[1], hh), Image.LANCZOS), np.float32) / 255
            taper = np.linspace(1, 0.7, hh)[:, None]; st2 = np.zeros_like(st)
            for r in range(hh):
                ww = st.shape[1]; k = int(round(ww * taper[r, 0])); o = (ww - k) // 2
                st2[r, o:o + k] = np.asarray(Image.fromarray((st[r:r + 1] * 255).astype(np.uint8)).resize((k, 1), Image.LANCZOS), np.float32)[0] / 255 if k > 0 else 0
            g[:hh, (w - st.shape[1]) // 2:(w - st.shape[1]) // 2 + st.shape[1]] = st2
            g[hl - hp:, (w - pg.shape[1]) // 2:(w - pg.shape[1]) // 2 + pg.shape[1]] = pg[:hp]
            G._novo(_B, '!', g, hl, 'l + ponto')
        if ':' not in _B.g:
            xh = _B.g['x'][0]['sobe']; hp = pg.shape[0]; g = np.zeros((xh, pg.shape[1]), np.float32)
            g[:hp] = pg[:hp]; g[xh - hp:] = pg[:hp]; G._novo(_B, ':', g, xh, 'dois pontos')
        if 'q' not in _B.g and 'p' in _B.g:
            p = _B.g['p'][0]; G._novo(_B, 'q', p['g'][:, ::-1].copy(), p['sobe'], 'p espelhado')
        if '"' not in _B.g and "'" in _B.g:
            a = _B.g["'"][0]['g']; gap = max(2, a.shape[1] // 2); g = np.zeros((a.shape[0], a.shape[1] * 2 + gap)); g[:, :a.shape[1]] = a; g[:, -a.shape[1]:] = a
            G._novo(_B, '"', g, _B.g["'"][0]['sobe'], 'duas aspas')
        ORIG = {'!': 'l', ':': 'x', '"': "'", 'q': 'p', 'z': 'x'}
        for ch, bs in (('á', 'a'), ('é', 'e'), ('ó', 'o'), ('ú', 'u'), ('â', 'a'), ('ê', 'e'), ('ô', 'o'), ('ã', 'a'), ('õ', 'o'), ('ç', 'c'), ('à', 'a'), ('í', 'i'),
                       ('É', 'E'), ('Á', 'A'), ('Í', 'I'), ('Ó', 'O'), ('Ú', 'U'), ('À', 'A'), ('Ç', 'C'), ('Õ', 'O'), ('Ã', 'A'), ('Ê', 'E'), ('Ô', 'O'), ('Â', 'A')): ORIG[ch] = bs
        for ch, bs in ORIG.items():
            if ch in _B.g and bs in _B.g and not str(_B.g[ch][0].get('origem', '')).startswith(('story', 'start', 'titulo', 'extra', 'linha')):
                _B.g[ch][0]['cap'] = _B.g[bs][0]['cap']
    return _BS[tipo]

TOK = re.compile(r'\[([A-Z0-9]+)\]')

def mascara(R_, claro, cor=None):
    R_ = R_.astype(int)
    if cor is not None and not claro and max(cor) - min(cor) > 60: return np.abs(R_ - np.array(cor)).max(-1) < 80
    return (R_.min(-1) > 150) if claro else (R_.max(-1) < 120)

def mede(A, box, claro, cor=None):
    """linhas do texto EN na caixa: [(topo, base, x0, x1)]; claro = texto claro em fundo escuro"""
    x0, y0, x1, y1 = box; R_ = A[y0:y1, x0:x1, :3].astype(int)
    m = mascara(R_, claro, cor)
    rows = m.sum(1); on = rows > max(2, rows.max() * 0.04); out = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i >= 8:
                seg = rows[i:j]; pico = seg.max()
                base = i + int(np.where(seg > pico * 0.30)[0].max()) + 1
                cols = np.where(m[i:j].any(0))[0]
                out.append((y0 + i, y0 + base, x0 + int(cols.min()), x0 + int(cols.max()) + 1))
            i = j
        else: i += 1
    return out

def render_linha(b, txt, cap, icones, sx=1.0):
    """peças da linha: ('t', M, sobe, destaque) e ('i', img, None, None); «...» = trecho em cor de destaque"""
    pecas = []; W = 0; dest = False
    AJ = {c + 'j': -0.16 * cap for c in 'abcdefghiklmnopqrstuvwxyzáéíóúãõâêôçABCDEFGHIKLMNOPRSTUVWXYZ'}
    for k, p in enumerate(TOK.split(txt)):
        if k % 2 == 0:
            for q in re.split(r'([«»])', p):
                if q == '«': dest = True; continue
                if q == '»': dest = False; continue
                if not q: continue
                M, s_ = b.render(q, cap=cap, sx=sx, ajustes=AJ)
                pecas.append(('t', M, s_, dest)); W += M.shape[1]
        else:
            ic = icones[p]; h = int(round(cap * 1.25)); w = int(round(ic.shape[1] * h / ic.shape[0]))
            img = np.asarray(Image.fromarray(ic).resize((w, h), Image.LANCZOS)); pecas.append(('i', img, None, None)); W += w + int(cap * 0.16)
    return pecas, W

def escreve(im, pecas, x, base, cap, cor, cor2=None):
    for tipo, M, s, dest in pecas:
        if tipo == 't':
            G.pinta(im, M, s, int(round(x)), int(round(base)), cor2 if (dest and cor2) else cor); x += M.shape[1]
        else:
            x += int(cap * 0.08); h, w = M.shape[:2]; y = int(round(base - cap / 2 - h / 2))
            a = M[..., 3:4] / 255.0 if M.shape[2] == 4 else 1.0
            reg = im[y:y + h, int(x):int(x) + w, :3].astype(float)
            im[y:y + h, int(x):int(x) + w, :3] = (reg * (1 - a) + M[..., :3] * a).astype(np.uint8); x += w + int(cap * 0.08)

def quebra(b, texto, cap, larg, icones, sx, larg_1=None):
    out = []
    for par in texto.split('\n'):
        palavras = par.split(' '); atual = ''
        for p in palavras:
            t = (atual + ' ' + p).strip()
            lim = larg_1 if (larg_1 and not out) else larg
            if atual and render_linha(b, t, cap, icones, sx)[1] > lim: out.append(atual); atual = p
            else: atual = t
        out.append(atual)
    return out

def bloco(im, A, bl, icones):
    """bl: box, pt, claro, alinha('e'|'c'), cap/entre/base (opcionais), cor (opcional), quebra (bool), sx"""
    box = bl['box']; x0, y0, x1, y1 = box; claro = bl.get('claro', False); b = banco('claro' if claro else 'escuro')
    ls = mede(A, box, claro, bl.get('cor'))
    if bl.get('topo') is not None and bl.get('cap'): ls = ls or [(y0, y0 + bl['cap'], x0, x1)]
    if not ls: raise SystemExit(f'sem texto em {box}')
    caps = [bs - tp for tp, bs, _, _ in ls]; cap = bl.get('cap') or int(np.median(caps) * 0.80)
    entre = bl.get('entre') or (int(np.median(np.diff([l[1] for l in ls]))) if len(ls) > 1 else int(cap * 1.45))
    base0 = bl.get('base') or (y0 + bl['topo'] + cap if bl.get('topo') is not None else ls[0][1])
    R_ = A[y0:y1, x0:x1, :3]
    tm = mascara(R_, claro, bl.get('cor'))
    cor = bl.get('cor') or ((255, 255, 255) if claro else (0, 0, 0)) if not tm.any() else bl.get('cor') or tuple(int(c) for c in np.median(R_[ndimage.binary_erosion(tm)] if ndimage.binary_erosion(tm).any() else R_[tm], 0))
    if bl.get('perfil') is not None:                          # fundo em degradê vertical: copia a coluna de referência
        col = A[y0:y1, bl['perfil'], :3]; im[y0:y1, x0:x1, :3] = col[:, None, :]; fundo = None
    else: fundo = bl.get('fundo') or tuple(int(c) for c in np.median(R_[~ndimage.binary_dilation(tm, iterations=3)], 0))
    if fundo is not None and bl.get('rets'):
        for a_, b_, c_, d_ in bl['rets']: im[b_:d_, a_:c_, :3] = fundo
    elif fundo is not None and bl.get('limpa') == 'tinta':      # só onde havia letra (preserva desenhos na caixa)
        mk = ndimage.binary_dilation(tm, iterations=4); reg = im[y0:y1, x0:x1, :3]; reg[mk] = fundo
    elif fundo is not None: im[y0:y1, x0:x1, :3] = fundo
    larg = (x1 - x0) - 8; sx = bl.get('sx', 0.92)
    linhas = quebra(b, bl['pt'], cap, larg, icones, sx, bl.get('larg_1')) if bl.get('quebra', True) else bl['pt'].split('\n')
    while len(linhas) * entre > (y1 - base0 + cap + entre * 0.35) and cap > 12:      # não coube: diminui
        cap -= 1; entre = int(entre * (cap / (cap + 1))); linhas = quebra(b, bl['pt'], cap, larg, icones, sx, bl.get('larg_1')) if bl.get('quebra', True) else linhas
    dentro = False; L2 = []
    for t in linhas:
        t2 = ('«' + t) if dentro else t
        dentro = t2.count('«') > t2.count('»')
        L2.append(t2 + ('»' if dentro else ''))
    linhas = L2
    for i, t in enumerate(linhas):
        pecas, W = render_linha(b, t, cap, icones, sx)
        if W > larg: pecas, W = render_linha(b, t, cap, icones, sx * larg / W)
        al = bl.get('alinha', 'e'); x = (x0 + 6) if al == 'e' else ((x0 + x1) / 2 - W / 2)
        escreve(im, pecas, x, base0 + i * entre, cap, cor, bl.get('cor2'))

def icones_de(A, caixas):
    out = {}
    for k, (x0, y0, x1, y1) in caixas.items():
        r = A[y0:y1, x0:x1].copy(); out[k] = r
    return out

# ------------------------------------------------------------------ rótulos (fonte própria da página, banco tirado dos rótulos EN)
def tinta(A, box, modo):
    x0, y0, x1, y1 = box; cov = G.cobertura(A[y0:y1, x0:x1], modo); ys, xs = np.where(cov > 0.3)
    return (x0 + int(xs.min()), y0 + int(ys.min()), x0 + int(xs.max()) + 1, y0 + int(ys.max()) + 1), cov

def rotulos(im, A, R_):
    modo = R_['modo']; b = G.Banco('rotulo')
    for box, t in R_['amostras']:
        bx, _ = tinta(A, box, modo); b.amostra(A, (bx[0] - 2, bx[1] - 2, bx[2] + 2, bx[3] + 2), t, modo)
    for ch, bs, ta in R_.get('acentos', []): G.monta_acento(b, ch, bs, ta)
    cor = R_['cor']
    for it in R_['itens']:
        box, pt, al = it[:3]
        (x0, y0, x1, y1), cov = tinta(A, box, modo)
        caps = b.metricas()['cap']
        cap = it[3] if len(it) > 3 else caps
        mk = ndimage.binary_dilation(G.cobertura(A[y0 - 4:y1 + 4, x0 - 4:x1 + 4], modo) > 0.05, iterations=3)
        reg = im[y0 - 4:y1 + 4, x0 - 4:x1 + 4]
        fundo = np.median(reg[~mk][:, :3], 0) if (~mk).any() else np.array([255, 255, 255])
        reg[mk, :3] = fundo
        M, sobe = b.render(pt, cap=cap)
        W = M.shape[1]; x = x0 if al == 'e' else (x1 - W if al == 'd' else (x0 + x1) / 2 - W / 2)
        G.pinta(im, M, sobe, int(round(x)), y1, cor)

# ------------------------------------------------------------------ faixas laranja em negrito (SOUND / TEXT / VOICE)
_BN = None
def banco_negrito():
    global _BN
    if _BN is None:
        b = G.Banco('negrito')
        for pg, y0, y1, x1, t in ((11, 446, 492, 285, 'SOUND'), (12, 206, 251, 238, 'TEXT'), (13, 206, 251, 259, 'VOICE')):
            b.amostra(MF.pagina(pg), (102, y0, x1, y1), t, 'claro')
        n = b.g['N'][0]; g = n['g']; h, w = g.shape
        X = np.maximum(g, g[:, ::-1])[:h // 2 + 1]
        Mg = np.asarray(Image.fromarray((X * 255).astype(np.uint8)).resize((int(round(w * 1.18)), h), Image.LANCZOS), np.float32) / 255
        b.g['M'] = [dict(g=Mg, sobe=n['sobe'], origem='N + N espelhado (metade de cima esticada)', cap=n['cap'])]
        tg = b.g['T'][0]['g']; rows = (tg > 0.5).mean(1); barra = int((rows > 0.6).sum())     # grossura da barra do T
        e = b.g['E'][0]; h = e['sobe']; w = int(round(e['g'].shape[1] * 1.05)); SS = 4
        from PIL import ImageDraw
        U = Image.new('F', (w * SS, h * SS), 0); d = ImageDraw.Draw(U); t = barra * SS
        d.rectangle([0, 0, w * SS, t], fill=1.0); d.rectangle([0, h * SS - t, w * SS, h * SS], fill=1.0)
        d.polygon([(w * SS - t * 1.35, t * 0.9), (w * SS, t * 0.9), (t * 1.35, h * SS - t * 0.9), (0, h * SS - t * 0.9)], fill=1.0)
        b.g['Z'] = [dict(g=np.asarray(U.resize((w, h), Image.BOX), np.float32), sobe=h, origem='Z desenhado (barra do T)', cap=e['cap'])]
        _BN = b
    return _BN

def faixa_grossa(im, A, F_):
    y0, y1 = F_['y']; b = banco_negrito(); x1 = F_.get('x1', 700)
    im[y0:y1, 100:x1, :3] = A[y0:y1, 1500, :3][:, None, :]
    M, sobe = b.render(F_['pt'], cap=F_['cap'])
    halo = ndimage.gaussian_filter(ndimage.binary_dilation(M > 0.3, iterations=2).astype(np.float32), 1.2) * 0.55
    G.pinta(im, halo, sobe, 106, F_['base'], (196, 118, 52))
    G.pinta(im, M, sobe, 106, F_['base'], (255, 255, 255))

# ------------------------------------------------------------------ legendas em negrito (página 15: Play tricks / Gather... / If you see panties...)
_BL = None
def banco_legenda():
    global _BL
    if _BL is None:
        A = MF.pagina(15); b = G.Banco('legenda')
        b.amostra(A, (116, 900, 300, 954), 'Play tricks', 'claro')
        b.amostra(A, (692, 900, 1103, 954), 'Gather soul fragments', 'claro')
        b.amostra(A, (1296, 906, 1840, 950), 'If you see panties, humanity will go extinct!', 'escuro')
        cap = b.g['I'][0]['cap'] or b.g['I'][0]['sobe']
        for M_, m_ in (('S', 's'),):                        # maiúscula = minúscula levada à altura de maiúscula
            it = b.g[m_][0]; h = int(round(it['sobe'] * (b.g['I'][0]['sobe'] / b.g['x'][0]['sobe']) if 'x' in b.g else cap))
            g = np.asarray(Image.fromarray((it['g'] * 255).astype(np.uint8)).resize((int(round(it['g'].shape[1] * 1.12)), h), Image.LANCZOS), np.float32) / 255
            b.g[M_] = [dict(g=g, sobe=h, origem=f'{m_} esticado', cap=it['cap'])]
        I = b.g['I'][0]; ig = I['g']; h = I['sobe']; sw = ig.shape[1]; w = int(round(h * 0.52))
        F = np.zeros((h, w), np.float32); F[:, :sw] = ig[:h]; t = int(round(sw * 0.82))
        F[:t, :w] = 1.0; my = int(round(h * 0.47)); F[my - t // 2:my - t // 2 + t, :int(w * 0.88)] = 1.0
        b.g['F'] = [dict(g=F, sobe=h, origem='I + barras', cap=I['cap'])]
        for ch, bs, ta in (('ç', 'c', 'cedilha'), ('á', 'a', 'agudo'), ('ã', 'a', 'til')): G.monta_acento(b, ch, bs, ta)
        _BL = b
    return _BL

def periodico(im, box, mask, per):
    """apaga a máscara copiando o mesmo fundo listrado k períodos ao lado"""
    x0, y0, x1, y1 = box; reg = im[y0:y1, x0:x1]; src = reg.copy(); ys, xs = np.where(mask); falta = mask.copy()
    for k in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 8, -8, 10, -10, 12, -12):
        sx = xs + k * per; ok = (sx >= 0) & (sx < reg.shape[1]) & falta[ys, xs]
        ok[ok] &= ~mask[ys[ok], sx[ok]]
        reg[ys[ok], xs[ok]] = src[ys[ok], sx[ok]]; falta[ys[ok], xs[ok]] = False
    if falta.any(): reg[...] = cv2.inpaint(np.ascontiguousarray(reg[..., :3]), falta.astype(np.uint8), 4, cv2.INPAINT_TELEA) if reg.shape[2] == 3 else reg

def legenda(im, A, L_):
    b = banco('escuro'); x0, y0, x1, y1 = L_['box']; claro = L_['claro']
    cov = G.cobertura(A[y0:y1, x0:x1], 'claro' if claro else 'escuro'); m = ndimage.binary_dilation(cov > 0.1, iterations=3)
    if L_.get('perfil') is not None: im[y0:y1, x0:x1, :3] = A[y0:y1, L_['perfil'], :3][:, None, :]
    else: periodico(im[..., :3], (x0, y0, x1, y1), m, L_['per'])
    def neg(sx=1.0):                                         # negrito: letras do manual engrossadas (traço ~1,7x)
        k_ = L_['cap'] / b.metricas()['cap']
        M, sobe = b.render(L_['pt'], cap=L_['cap'], gap=b.metricas()['gap'] * k_ + 3, esp=b.metricas()['esp'] * k_ + 8, sx=sx)
        M = np.pad(M, ((2, 2), (2, 2))); M = ndimage.grey_dilation(M, footprint=np.array([[0, 1, 1, 0], [1, 1, 1, 1], [0, 1, 1, 0]], bool))
        return M, sobe + 2
    M, sobe = neg()
    if M.shape[1] > L_['larg']: M, sobe = neg(L_['larg'] / M.shape[1])
    if claro:
        halo = ndimage.gaussian_filter(ndimage.binary_dilation(M > 0.3, iterations=2).astype(np.float32), 1.0) * 0.5
        G.pinta(im, halo, sobe, x0 + 4, L_['base'], (190, 120, 40))
    G.pinta(im, M, sobe, x0 + 4, L_['base'], (255, 255, 255) if claro else (0, 0, 0))

# ------------------------------------------------------------------ capturas de tela dentro do manual
def captura(im, C_):
    """amplia a captura para 1920 de largura, troca HUD/barras como nos tutoriais e devolve só os pixels mudados"""
    import tex_tutoriais as TU, hud_captura as H
    x0, y0, x1, y1 = C_['box']; w, h = x1 - x0, y1 - y0; k = 1920 / w; H_ = int(round(h * k))
    up = cv2.resize(np.ascontiguousarray(im[y0:y1, x0:x1]), (1920, H_), interpolation=cv2.INTER_CUBIC)
    orig = up.copy(); antes = dict(H.LOCAL); H.LOCAL.update(C_.get('local', {}))
    try: H.aplica(up, log=print, pular=C_.get('pular', ()))
    finally: H.LOCAL.clear(); H.LOCAL.update(antes)
    o2 = up.copy()
    for it_ in C_['itens']:
        bx, pt, al = it_[:3]
        if isinstance(bx, str): TU.barra_fixa(up, o2, bx, pt, C_.get('cena', (1, 0, 0)))
        else:
            fx = it_[3] if len(it_) > 3 else None
            if fx is not None and len(it_) > 4 and it_[4] == 'pag':    # medidas em coordenadas da página
                c_, b_, t0, t1 = fx; fx = (int(round(c_ * k)), int(round((b_ - y0) * k)), int(round((t0 - x0) * k)), int(round((t1 - x0) * k)))
            if len(it_) > 5 and it_[5] == 'liso':             # caixa de diálogo lisa: apaga tudo e escreve na cor do texto
                bb = tuple(int(round(v * k)) for v in bx); X0_, Y0_, X1_, Y1_ = bb; reg = up[Y0_:Y1_, X0_:X1_, :3]
                L = reg.astype(np.float32).mean(-1); fundo = np.median(reg[L <= np.percentile(L, 40)], 0)
                cor = np.median(reg[L >= np.percentile(L, 99.3)], 0); reg[...] = fundo
                M, mb, mh = TU.render(pt); sc = fx[0] / mh
                a = cv2.resize(M.astype(np.float32), (max(1, int(round(M.shape[1] * sc))), max(1, int(round(M.shape[0] * sc)))), interpolation=cv2.INTER_AREA).clip(0, 1)
                py = int(round(fx[1] - mb * sc)); px = fx[2]; h_, w_ = a.shape
                sub = up[py:py + h_, px:px + w_, :3].astype(np.float32); a = a[:sub.shape[0], :sub.shape[1], None]
                up[py:py + h_, px:px + w_, :3] = (sub * (1 - a) + cor * a).astype(np.uint8)
            else: TU.barra(up, o2, tuple(int(round(v * k)) for v in bx), pt, al, fx)
    mud = (np.abs(up.astype(int) - orig.astype(int)).max(-1) > 6).astype(np.uint8)
    mud = cv2.dilate(mud, np.ones((7, 7), np.uint8))
    dn = cv2.resize(up, (w, h), interpolation=cv2.INTER_AREA); md = cv2.resize(mud.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > 0.01
    reg = im[y0:y1, x0:x1]; reg[md] = dn[md]

# ------------------------------------------------------------------ páginas
PAGINAS = {}
from manual_paginas import PAGINAS

_FEITAS = {}
# ------------------------------------------------------------------ página 1: índice (letra branca, contorno azul, pontilhado)
AZUL_IND = (33, 116, 244)
def fundo_indice(A):
    """a arte do índice é o fundo dos menus (advmenu_bg) deslocado (-8,-12) com um véu: alinha e ajusta cor por canal"""
    bg = np.asarray(Image.open(os.path.join(R, 'extraido/png/ui/ui_advmenu__advmenu_bg.png')).convert('RGB')).astype(np.float32)
    M = np.float32([[1.00022905, -9.05e-05, -8.08126295], [9.05e-05, 1.00022905, -12.1910465]])
    w = cv2.warpAffine(bg, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    sel = np.ones(A.shape[:2], bool); sel[460:940, 330:1580] = False; sel[60:450, 500:1400] = False
    ref = A[..., :3].astype(np.float32)
    for c in range(3):
        X = np.vstack([w[..., c][sel], np.ones(sel.sum())]).T; k_ = np.linalg.lstsq(X, ref[..., c][sel], rcond=None)[0]
        w[..., c] = w[..., c] * k_[0] + k_[1]
    # véu não é uniforme: corrige o resíduo de baixa frequência, medido fora das letras e interpolado por baixo delas
    txt = ndimage.binary_dilation(texto_azul(A), iterations=4); ok = (~txt).astype(np.float32)
    for c in range(3):
        r_ = (ref[..., c] - w[..., c]) * ok
        num = cv2.GaussianBlur(r_, (0, 0), 18); den = cv2.GaussianBlur(ok, (0, 0), 18)
        w[..., c] += num / np.maximum(den, 1e-3)
    print('   fundo do índice: erro fora do texto %.2f' % np.abs(w - ref)[~txt].mean())
    return np.clip(w, 0, 255).astype(np.uint8)

def texto_azul(A):
    """letras/pontilhado do índice: contorno azul (33,116,244) + o miolo branco que ele cerca"""
    a = A[..., :3].astype(int); az = (a[..., 2] - a[..., 0] > 100) & (a[..., 0] < 130) & (a[..., 2] > 200)
    m = np.zeros(az.shape, bool); m[455:945, 330:1590] = True; az &= m
    return ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(az, iterations=3)), iterations=1)

def disco(r):
    y, x = np.mgrid[-r - 1:r + 2, -r - 1:r + 2]; return np.clip(r + 0.5 - np.hypot(x, y), 0, 1).astype(np.float32)

def indice(im, A, I_):
    limpo = fundo_indice(A); b = banco('escuro'); TA = texto_azul(A)
    for x0, y0, x1, y1 in I_['apaga']:                       # troca só o texto antigo (borda suave), não o retângulo
        m = cv2.GaussianBlur(ndimage.binary_dilation(TA[y0:y1, x0:x1], iterations=2).astype(np.float32), (0, 0), 1.5)[..., None]
        im[y0:y1, x0:x1, :3] = (im[y0:y1, x0:x1, :3] * (1 - m) + limpo[y0:y1, x0:x1] * m).astype(np.uint8)
    for col, (xt, xfim) in enumerate(I_['colunas']):
        for k, txt in enumerate(I_['itens'][col]):
            yc = I_['y0'] + k * I_['passo']; base = yc + I_['desce']
            mt = b.metricas(); k_ = I_['cap'] / mt['cap']
            M, sobe = b.render(txt, cap=I_['cap'], sx=I_.get('sx', 1.0), gap=mt['gap'] * k_ + 1, esp=mt['esp'] * k_ + 5)
            P_ = I_['contorno']; M = np.pad(M, P_ + 2); sobe += P_ + 2
            M = np.maximum(M, ndimage.grey_dilation(M, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) * 0.6)
            dt = ndimage.distance_transform_edt(M < 0.5); azul = np.clip(P_ + 0.5 - dt, 0, 1)
            G.pinta(im, azul, sobe, xt - P_ - 2, base, AZUL_IND); G.pinta(im, M, sobe, xt - P_ - 2, base, (255, 255, 255))
            fim = xt + M.shape[1] - 2 * (P_ + 2) + P_            # borda direita do contorno azul
            cx = xfim - 9; centros = []
            while cx - 9 >= fim + I_['folga']: centros.append(cx); cx -= 15
            if not centros: print('   sem pontilhado:', txt); continue
            L = centros[-1] - 12; W = xfim - L + 3; Hh = 26
            az = np.zeros((Hh, W), np.float32); br = np.zeros((Hh, W), np.float32); D9, D3 = disco(9), disco(3.2)
            for c_ in centros:
                for D, T in ((D9, az), (D3, br)):
                    r = D.shape[0] // 2; xx = c_ - L - r; yy = Hh // 2 - r
                    T[yy:yy + D.shape[0], xx:xx + D.shape[1]] = np.maximum(T[yy:yy + D.shape[0], xx:xx + D.shape[1]], D)
            G.pinta(im, az, Hh // 2, L, yc, AZUL_IND); G.pinta(im, br, Hh // 2, L, yc, (255, 255, 255))

def faz(n):
    A = MF.pagina(n); im = A.copy(); P = PAGINAS[n]
    for src_pg, sbox, dbox in P.get('copia', []):            # captura já traduzida em outra página (mesma cena)
        if src_pg not in _FEITAS: _FEITAS[src_pg] = faz(src_pg)
        x0, y0, x1, y1 = sbox; X0, Y0, X1, Y1 = dbox
        im[Y0:Y1, X0:X1] = cv2.resize(np.ascontiguousarray(_FEITAS[src_pg][y0:y1, x0:x1]), (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA)
    if P.get('titulo'): titulo(im, A, P['titulo'])
    if P.get('indice'): indice(im, A, P['indice'])
    ic = icones_de(A, P.get('icones', {}))
    for R_ in P.get('rotulos', []): rotulos(im, A, R_)
    for C_ in P.get('capturas', []): captura(im, C_)
    for F_ in P.get('faixas', []): faixa_grossa(im, A, F_)
    for L_ in P.get('legendas', []): legenda(im, A, L_)
    for y0, y1, x0, x1, xr in P.get('bordas', []): im[y0:y1, x0:x1] = A[y0:y1, xr:xr + 1]
    for x0, y0, x1, y1 in P.get('apaga_escuro', []):        # resto de letra preta ao lado de desenhos
        R_ = A[y0:y1, x0:x1, :3].astype(int); mk = ndimage.binary_dilation(R_.max(-1) < 100, iterations=2)
        im[y0:y1, x0:x1, :3][mk] = 255
    for bl in P.get('blocos', []): bloco(im, A, bl, ic)
    return im

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    so = [int(x) for x in os.environ.get('SO', '').split(',') if x] or sorted(PAGINAS)
    prev = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else None
    feitos = {}
    for n in so:
        im = _FEITAS.get(n) if n in _FEITAS else faz(n); _FEITAS[n] = im; feitos[n] = im; print(n, 'ok')
        if prev: os.makedirs(prev, exist_ok=True); Image.fromarray(im).save(os.path.join(prev, f'man_{n:02d}.png'))
    if '--grava' in sys.argv:
        nomes = {t['nome']: t for t in txp.texturas(txp.abre(SAI if os.path.exists(SAI) else SRC)[1])}
        base = SAI if os.path.exists(SAI) else SRC
        txp.troca(base, SAI + '.tmp', {f'win_punchiline{n:02d}.tga': Image.fromarray(im) for n, im in feitos.items()})
        os.replace(SAI + '.tmp', SAI); print('gravado', SAI)
