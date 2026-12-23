"""Menu do título (ui_title.txp / title_001.tga): palavras giradas ~22,5°, justificadas na mesma largura.
1) desgira as 9 palavras rosa e monta o alfabeto 'pl_titulo' com as próprias letras (V, J, X e acentos montados);
2) para cada célula: apaga, escreve o PT com o estilo (gradiente, borda, sombra) copiado pixel a pixel
   do original desgirado, e gira de volta para o mesmo ângulo e centro.
Uso: tex_titulo.py [pasta_previa]   -> saida/_data/ui/ui_title.txp"""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F)
sys.path.insert(0, F)
import alfabeto as A, gira, txp
from alfabeto import H0, TOPO, BAIXO
from estilo import estilo_bisel, com_campo
from scipy import ndimage

ORIG = os.path.join(R, 'extraido/steam/_data/ui/ui_title.txp')
SAI = os.path.join(R, 'saida/_data/ui/ui_title.txp')
CHAVE = 'expr=np.clip((a-110)/100,0,1)'

# célula (x, y) 448x240 -> (inglês, PT)
ROSA = [((768, 480), 'NEW GAME', 'NOVO JOGO'), ((1216, 480), 'LOAD', 'CARREGAR'), ((1664, 480), 'CONFIG', 'OPÇÕES'),
        ((2112, 480), 'SPECIAL', 'EXTRAS'), ((768, 720), 'MANUAL', 'MANUAL'), ((1216, 720), 'MUSIC', 'MÚSICAS'),
        ((1664, 720), 'GALLERY', 'GALERIA'), ((2112, 720), 'CHAPTER', 'CAPÍTULOS'), ((0, 1248), 'SHORT ANIM.', 'ANIME CURTO')]
CINZA = [((2624, 0), 'MUSIC', 'MÚSICAS'), ((2624, 240), 'GALLERY', 'GALERIA'), ((2624, 720), 'SHORT ANIM.', 'ANIME CURTO')]
CHAVE_C = 'expr=np.clip((r-150)/15,0,1)*(a>250)'
BARRA = 136.0      # cinza liso da barra dos itens bloqueados
CW, CH = 448, 240

def camada_texto(u, cor=BARRA):
    """separa o texto em relevo da barra cinza: alfa = quanto o pixel difere da barra (sobre a barra dá o original)"""
    v = u[..., :3].astype(np.float32); d = v[..., 0] - cor
    dentro = ndimage.binary_erosion(u[..., 3] == 255, iterations=3)
    al = np.clip(np.abs(d) / 12, 0, 1) * dentro
    c = cor + d / np.maximum(al, 1e-3)
    out = np.dstack([np.clip(np.stack([c] * 3, -1), 0, 255), al * 255]).astype(np.uint8)
    out[al == 0] = 0
    return out

def recorte(u):
    ys, xs = np.where(u[..., 3] > 100); return u[ys.min() - 8:ys.max() + 9, xs.min() - 8:xs.max() + 9]

def monta(im, prev=None):
    alf = A.Alfabeto('pl_titulo')
    for (x, y), en, _ in ROSA:
        c = im[y:y + CH, x:x + CW]; u = recorte(gira.desgira(c, gira.angulo(c)))
        am = A.extrai(u, en, CHAVE, k=0)
        alf.adiciona(am, f'title {en}')
    # bordas lisas: as letras vieram de recortes pequenos e girados (serrilhado ampliado)
    for ch in list(alf.g): alf.g[ch] = A.afia(ndimage.gaussian_filter(alf.g[ch], 1.6), 0.45)
    trc = alf.trc; U = alf.g['U']; h, w = U.shape
    # V: hastes retas até ~45% e diagonais que se encontram num ponto embaixo (como o V do SAVE)
    t = trc * 1.0; yb = TOPO + H0; ym = TOPO + H0 * 0.42
    V = A.poligono(U.shape, [(0, TOPO), (t, TOPO), (t, ym), (w / 2, yb - H0 * 0.30), (w - t, ym), (w - t, TOPO), (w, TOPO),
                             (w, ym + t * 0.3), (w / 2 + t * 0.55, yb), (w / 2 - t * 0.55, yb), (0, ym + t * 0.3)])
    # cantos de cima levemente redondos como nas outras hastes: copia o topo das hastes do U
    V[:TOPO + int(t)] = np.maximum(V[:TOPO + int(t)] * 0, U[:TOPO + int(t)])
    alf.g['V'] = V; alf.fontes['V'] = 'hastes do U + diagonais'
    # J: U sem a parte de cima da haste esquerda
    J = U.copy(); J[:TOPO + int(H0 * 0.62), :int(t) + 2] = 0
    alf.g['J'] = J; alf.fontes['J'] = 'U sem haste esquerda'
    # X: diagonais na grossura do traço, largura do N
    alf.g['X'] = A.x_diagonais(alf.g['N'].shape[1], t * 1.15); alf.fontes['X'] = 'diagonais'
    A.acentua(alf, 'ÇÚÍÃÁÉÓ', trc=trc, esp=0.95, alt=0.16, larg=0.5, folga=0.05)
    alf.g['Õ'] = A.acento(alf.g['O'], 'til', trc, esp=0.62, alt=0.2, larg=0.62, folga=0.05); alf.fontes['Õ'] = 'O + til'
    for ch in 'VJXÇÕÚÍÃÁÉÓ': alf.g[ch] = A.afia(ndimage.gaussian_filter(alf.g[ch], 1.6), 0.45)
    alf.espaco = 0.30 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'pl_titulo'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_pl_titulo.png'))
    return alf

def palavra(alf, pt, cap, alvo, ss=4):
    """máscara do PT justificada na largura 'alvo' (px), como o original"""
    gap0 = alf.gap if alf.gap else 0.08 * H0
    sx = 1.0
    M, yt, yb = alf.render(pt, cap, gap=gap0, sx=sx)
    if M.shape[1] > alvo:       # comprime de leve
        sx = max(0.86, alvo / M.shape[1]); M, yt, yb = alf.render(pt, cap, gap=gap0, sx=sx)
    else:                        # abre o espaçamento até chegar no alvo
        n = len(pt.replace(' ', '')) - 1
        extra = (alvo - M.shape[1]) / max(1, n) / (cap / H0) / sx
        M, yt, yb = alf.render(pt, cap, gap=gap0 + extra, sx=sx)
    return M, yt, yb

BASE = {'V': 'U', 'J': 'U', 'X': 'N', 'Ç': 'C', 'Õ': 'O', 'Ó': 'O', 'Ú': 'U', 'Í': 'I', 'Ã': 'A', 'Á': 'A', 'É': 'E'}
M_SOMBRA = 9   # margem de sombra/contorno em volta de cada letra

def banco_letras(u, om, en, origem):
    """recorta cada letra ORIGINAL colorida (com borda e sombra) da palavra desgirada.
    Cada pixel vai para a letra mais próxima (as sombras vizinhas não se misturam)."""
    from estilo import _cols, _faixa
    segs = _cols(om, 3); letras = en.replace(' ', '')
    assert len(segs) == len(letras), (en, segs)
    t0, t1 = _faixa(om)
    dist = np.stack([ndimage.distance_transform_edt(~((om > 0.5) & (np.arange(om.shape[1])[None] >= a) & (np.arange(om.shape[1])[None] < b))) for a, b in segs])
    dono = dist.argmin(0)
    out = {}
    for k, (ch, (a, b)) in enumerate(zip(letras, segs)):
        x0 = max(0, a - M_SOMBRA); x1 = min(u.shape[1], b + M_SOMBRA)
        sp = u[:, x0:x1].copy(); sp[dono[:, x0:x1] != k] = 0
        out.setdefault(ch, []).append(dict(img=sp, m=om[:, x0:x1] * (dono[:, x0:x1] == k), dx=a - x0, w=b - a, t0=t0, cap=t1 - t0, origem=origem))
    # espaço e vão típicos desta palavra
    gaps = [segs[k + 1][0] - segs[k][1] for k in range(len(segs) - 1)]
    return out, gaps

def letra_montada(alf, ch, cap, banco, origs):
    """letra que não existe no original: forma do alfabeto, contorno/sombra pela tabela de chanfro,
    miolo com a cor da letra-base original"""
    M, yt, yb = alf.render(ch, cap)
    G = M_SOMBRA
    lay = estilo_bisel(origs, M, G=G)
    b = banco[BASE[ch]][0]
    lay = com_campo(lay, b['img'].astype(np.float32), b['m'], M, G)
    m = np.pad(M, G)
    xs = np.where((m > 0.5).any(0))[0]
    return dict(img=np.asarray(lay), dx=int(xs.min()), w=int(xs.max() - xs.min() + 1), t0=int(round(yt)) + G, cap=cap, origem='montada')

def compoe(pt, banco, alf, cap, alvo, gap_min, esp, origs):
    pecas = []
    for ch in pt:
        if ch == ' ': pecas.append(None); continue
        if ch in banco: pecas.append(banco[ch][0])
        else: pecas.append(letra_montada(alf, ch, cap, banco, origs))
    n = sum(1 for p in pecas if p) - 1; nesp = pt.count(' ')
    soma = sum(p['w'] for p in pecas if p)
    gap = (alvo - soma - nesp * esp) / max(1, n - nesp)
    sx = 1.0
    if gap < gap_min:
        gap = gap_min; sx = max(0.86, (alvo - nesp * esp - gap * (n - nesp)) / soma)
    topo = max(p['t0'] for p in pecas if p); baixo = max(p['img'].shape[0] - p['t0'] for p in pecas if p)
    W = int(soma * sx + gap * n + nesp * esp + 2 * M_SOMBRA + 4)
    can = Image.new('RGBA', (W, topo + baixo), (0, 0, 0, 0)); x = M_SOMBRA + 2.0; prev_sp = False
    for p in pecas:
        if p is None: x += esp - gap; continue
        img = Image.fromarray(p['img'])
        if sx != 1.0: img = img.resize((max(1, int(round(img.width * sx))), img.height), Image.LANCZOS)
        can.alpha_composite(img, (int(round(x - p['dx'] * sx)), topo - p['t0']))
        x += p['w'] * sx + gap
    return np.asarray(can), sx, gap

def cel(im, x, y, en, pt, alf, log, P):
    c = im[y:y + CH, x:x + CW].copy()
    ang = gira.angulo(c)
    u = recorte(gira.desgira(c, ang))
    if P['cinza']:
        tex = camada_texto(u); om = A.cobertura(u, CHAVE_C)
        v = c[..., 0].astype(np.float32); m0 = (c[..., 0] > 150) & (c[..., 3] == 255)
    else:
        tex = u; om = A.cobertura(u, CHAVE); m0 = c[..., 3] > 100
    ys, xs = np.where(m0); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    tinta = np.where((om > 0.5).any(0))[0]; larg = tinta.max() - tinta.min() + 1
    local, gaps = banco_letras(tex, om, en, en)
    banco = {k: list(v_) for k, v_ in P['banco'].items()}
    for k, v_ in local.items(): banco[k] = v_ + banco.get(k, [])     # prefere a letra da própria célula
    if P['cinza']: alvo = larg                                       # tem de caber na barra
    else: alvo = min(max(larg, 330) if len(pt) > len(en) else larg, 362)
    lay, sx, gap = compoe(pt, banco, alf, P['cap'], alvo, P['gap'], P['esp'], P['origs'])
    back = gira.desgira(lay, -ang, pad=4)
    if P['cinza']:   # apaga o relevo original devolvendo o cinza da barra
        dif = (np.abs(c[..., 0].astype(np.float32) - BARRA) > 3) & ndimage.binary_erosion(c[..., 3] == 255, iterations=2)
        dif = ndimage.binary_dilation(dif, iterations=2) & (c[..., 3] == 255)
        c[dif, :3] = int(BARRA)
    else:
        c[:] = 0
    by, bx = np.where(back[..., 3] > 100); bcx, bcy = (bx.min() + bx.max()) / 2, (by.min() + by.max()) / 2
    if P['cinza'] and any(ch in 'ÁÉÍÓÚÃÕ' for ch in pt):   # acento não pode passar do topo da barra
        f = np.radians(-ang); cx += 4 * np.sin(f); cy += 4 * np.cos(f)
    ox, oy = int(round(cx - bcx)), int(round(cy - bcy))
    out = Image.fromarray(c); out.alpha_composite(Image.fromarray(back), (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
    o = np.asarray(out)
    tb = np.where(o[..., 3] > 0)
    if tb[0].min() == 0 or tb[1].min() == 0 or tb[0].max() == CH - 1 or tb[1].max() == CW - 1: log.append(f'AVISO {pt}: encosta na borda da célula')
    im[y:y + CH, x:x + CW] = o
    mont = [ch for ch in pt if ch != ' ' and ch not in banco]
    log.append(f'{en:12s} -> {pt:12s} ang {ang:.1f} larg EN {larg} alvo {alvo} vão {gap:.1f} sx {sx:.2f} montadas {"".join(mont)}')

def prepara(orig, lista, cinza):
    origs = []; banco = {}; caps = []; gs = []; esps = []
    for (x, y), en, _ in lista:
        c = orig[y:y + CH, x:x + CW]; u = recorte(gira.desgira(c, gira.angulo(c)))
        if cinza: tex = camada_texto(u); om = A.cobertura(u, CHAVE_C)
        else: tex = u; om = A.cobertura(u, CHAVE)
        origs.append((tex.astype(np.float32), om))
        b, gaps = banco_letras(tex, om, en, en)
        for k, v in b.items(): banco.setdefault(k, []).extend(v)
        caps.append(next(iter(b.values()))[0]['cap'])
        if ' ' in en:
            ie = len(en.split(' ')[0]) - 1; esps.append(gaps[ie]); gs += [g for k, g in enumerate(gaps) if k != ie]
    return dict(origs=origs, banco=banco, cap=int(round(np.median(caps))), gap=float(np.median(gs)), esp=float(np.median(esps)), cinza=cinza)

def main(prev=None):
    _, o = txp.abre(ORIG); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['title_001.tga']).convert('RGBA')).copy()
    orig = im.copy()
    alf = monta(orig, prev)
    ROSA_P = prepara(orig, ROSA, False); CINZA_P = prepara(orig, CINZA, True)
    CINZA_P['cap_letra'] = CINZA_P['cap']
    print('rosa: cap', ROSA_P['cap'], 'vão', ROSA_P['gap'], 'espaço', ROSA_P['esp'], '| cinza: cap', CINZA_P['cap'], 'vão', CINZA_P['gap'], 'espaço', CINZA_P['esp'])
    log = []
    for (x, y), en, pt in ROSA: cel(im, x, y, en, pt, alf, log, ROSA_P)
    for (x, y), en, pt in CINZA: cel(im, x, y, en, pt, alf, log, CINZA_P)
    print('\n'.join(log))
    import tex_press; tex_press.aplica(im, orig)        # PRESS ANY BUTTON
    novo = Image.fromarray(im)
    os.makedirs(os.path.dirname(SAI), exist_ok=True)
    txp.troca(ORIG, SAI, {'title_001.tga': novo})
    if prev:
        bg = Image.new('RGBA', novo.size, (60, 60, 90, 255)); bg.alpha_composite(novo); bg.convert('RGB').save(os.path.join(prev, 'title_001_pt.jpg'), quality=90)
        b2 = Image.new('RGBA', novo.size, (60, 60, 90, 255)); b2.alpha_composite(Image.fromarray(orig))
        lado = Image.new('RGB', (1792 * 2 + 10, 1008)); lado.paste(b2.crop((0, 480, 2560, 1488)).resize((1792, 706)), (0, 0))
        lado.paste(bg.crop((0, 480, 2560, 1488)).convert('RGB').resize((1792, 706)), (1802, 0)); lado.save(os.path.join(prev, 'title_lado.jpg'), quality=90)
    print('ok:', SAI)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1] if len(sys.argv) > 1 else None)
