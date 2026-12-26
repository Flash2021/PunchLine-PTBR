"""Cartões de título dos episódios (_data/image/pcl2dimage109..129): legenda em inglês (branca, contorno preto)
-> PT-BR traduzido do título japonês da arte. Letras do banco montado das próprias legendas (grotesca.Banco)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp

EN = {109: 'Find the Nandara Gandara!', 110: 'An Introduction to Cheeromancy', 111: 'Sorrowful Spirit',
      112: 'Ultra High-Tech Optical Camouflage', 113: 'An Invader Attacks!', 114: "Meika's Expecting",
      115: 'Possession Is 9/10ths of the Panties', 116: 'Korai House, Shrouded in Sorrow', 117: 'Muhi and the Present',
      118: 'Ito', 119: 'Beat Up Turtle Man!', 120: "It's New Year's Eve, Meikaemon", 121: 'The Humanity Preservation Project',
      122: 'Three Little Souls', 123: 'Rabura and Gliese', 124: 'Fight, Kenji Miyazawa!', 126: 'Fall',
      127: "The Song That's a Magic Spell", 128: 'Come Together, Justice Punch!', 129: 'Operation Peace-Maker'}
# do título japonês de cada cartão (os já ditos nos diálogos seguem a mesma tradução)
PT = {109: 'Procure o Nandara Gandara, nora!',            # ナンダーラガンダーラを探すのら！
      110: 'Introdução à arte de levantar espíritos',     # こうれいじゅつ入門
      111: 'O espírito vivo da tristeza',                 # 悲しみの生霊
      112: 'Camuflagem óptica ultratecnológica',          # 超ハイテク光学ステルス迷彩
      113: 'Ataque do invasor!',                          # インベーダーしゅうらい！
      114: 'O caso do "Aconteceu com a Meika"',           # 明香できちゃった事件
      115: 'Listras possessivas',                         # 取り憑くシマ模様
      116: 'O Korai-kan da tristeza',                     # 悲しみの古来館
      117: 'Muhi e o presente',                           # ムヒとプレゼント
      118: 'Ito',                                         # 愛
      119: 'Dê uma surra no Kameo!',                      # 亀男をぶっ飛ばせ！
      120: 'É véspera de Ano-Novo, Meikaemon',            # 大晦日だよ明香えもん
      121: 'Plano de Preservação da Humanidade',          # 人類保存計画
      122: 'Três pequenas almas',                         # ３つの小さな魂
      123: 'Rabura e Gliese',                             # ラブラとグリーゼ
      124: 'Lute, Miyazawa Kenji!',                       # 戦え、宮沢賢治！
      126: 'Queda',                                       # 墜落
      127: 'A música mágica',                             # おまじないの歌
      128: 'Nasce a Justice Punch!',                      # 結成ジャスティスパンチ
      129: 'Operação Pacificadora'}                       # ピースメイカー作戦
BANCO_DE = [109, 113, 116, 118, 119, 120, 121, 123, 124, 126, 128, 129, 110, 115, 112, 111]
ZONA = (0, 985, 1920, 1078)
CONTORNO = 7

def caminho(n): return os.path.join(R, 'extraido/steam/_data/image', f'pcl2dimage{n}.txp')

def carrega(n):
    _, o = txp.abre(caminho(n)); t = txp.texturas(o)[0]
    return np.asarray(txp.imagem(o, t).convert('RGBA')).copy(), t['nome']

def caixa(A):
    x0, y0, x1, y1 = ZONA; r = A[y0:y1, x0:x1, :3].astype(int)
    w = r.min(-1) > 235; pr = r.max(-1) < 30
    # branco cercado de preto: linhas/colunas com os dois
    ys = np.where((w & ndimage.binary_dilation(pr, iterations=8)).sum(1) > 3)[0]
    cols = np.where((w & ndimage.binary_dilation(pr, iterations=8)).sum(0) > 0)[0]
    return x0 + cols.min(), y0 + ys.min(), x0 + cols.max() + 1, y0 + ys.max() + 1

def mascara_texto(A, box):
    """texto + contorno (para apagar)"""
    x0, y0, x1, y1 = box; X0, Y0, X1, Y1 = x0 - 14, y0 - 14, x1 + 14, y1 + 14
    r = A[Y0:Y1, X0:X1, :3].astype(int)
    pr = r.max(-1) < 40; br = r.min(-1) > 225
    borda = np.concatenate([r[:3].reshape(-1, 3), r[-3:].reshape(-1, 3)])
    if np.median(borda.min(-1)) > 150:                                   # fundo claro: o que o contorno preto cerca
        m = ndimage.binary_fill_holes(ndimage.binary_closing(pr, iterations=2))
    else:
        m = ndimage.binary_dilation(br & ndimage.binary_dilation(pr, iterations=9), iterations=CONTORNO + 2)
        m |= pr & ndimage.binary_dilation(br, iterations=CONTORNO + 2)
    m = ndimage.binary_dilation(m, iterations=2)
    full = np.zeros(A.shape[:2], bool); full[Y0:Y1, X0:X1] = m
    return full

def miolos(A, box):
    """máscara do branco das letras: componentes claras cercadas de preto (o contorno)"""
    x0, y0, x1, y1 = box; r = A[y0:y1, x0:x1, :3].astype(int)
    cl = r.min(-1) > 150; esc = r.max(-1) < 70
    lab, n = ndimage.label(cl); out = np.zeros(A.shape[:2], bool)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None: continue
        m = lab[sl] == i + 1
        if m.sum() < 4: continue
        y_, x_ = sl; Y = slice(max(0, y_.start - 3), y_.stop + 3); X = slice(max(0, x_.start - 3), x_.stop + 3)
        mm = lab[Y, X] == i + 1; anel = ndimage.binary_dilation(mm, iterations=2) & ~mm
        if esc[Y, X][anel].mean() > 0.55 and m.sum() >= 25: out[y0:y1, x0:x1][Y, X] |= mm
    # ponto do "!" (embaixo da haste): liga com 1 coluna para virar uma peça só (a ponte sai depois)
    sub = out[y0:y1, x0:x1]; lab, n = ndimage.label(sub); ob = ndimage.find_objects(lab)
    for i, a in enumerate(ob):
        if a is None or (a[0].stop - a[0].start) > 14: continue
        for j, c in enumerate(ob):
            if c is None or j == i: continue
            if 0 <= a[0].start - c[0].stop <= 16 and c[1].start <= (a[1].start + a[1].stop) // 2 < c[1].stop and (c[0].stop - c[0].start) > 25:
                xm = (a[1].start + a[1].stop) // 2; sub[c[0].stop - 1:a[0].start + 1, xm] = True
    return out

def monta_i_agudo(b):
    """í: haste do i (sem o pingo) + agudo"""
    it = b.glifo('i'); g = it['g']; lab, n = ndimage.label(g > 0.3)
    objs = ndimage.find_objects(lab); k = max(range(n), key=lambda j: (objs[j][0].stop - objs[j][0].start))
    haste = objs[k]; y0 = haste[0].start
    b.g['ı'] = [dict(it, g=g[y0:].copy(), sobe=it['sobe'] - y0, origem='i sem pingo')]
    G.monta_acento(b, 'í', 'ı', 'agudo')

ALTAS = set('ABCDEFGHIJKLMNOPQRSTUVWXYZbdfhklt0123456789!/')
BAIXAS = set('acemnorsuvwxz')
def confere(t):
    """cada letra com a altura do tipo dela (maiúscula/ascendente x minúscula)"""
    hs = {ch: l[0]['g'].shape[0] for ch, l in t.g.items()}
    alta = [h for c, h in hs.items() if c in ALTAS]; baixa = [h for c, h in hs.items() if c in BAIXAS]
    if not alta or not baixa: return True
    ha, hb = np.median(alta), np.median(baixa)
    ruins = [c for c, h in hs.items() if (c in ALTAS and h < (ha + hb) / 2) or (c in BAIXAS and h > (ha + hb) / 2)]
    return not ruins

def banco():
    import pickle
    cache = os.path.join(R, 'saida', '_banco_cartoes.pkl')
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(__file__):
        return pickle.load(open(cache, 'rb'))
    b = _banco(); pickle.dump(b, open(cache, 'wb')); return b

def _banco():
    b = G.Banco('cartoes')
    for n in BANCO_DE:
        A, _ = carrega(n); x0, y0, x1, y1 = caixa(A)
        R_ = A.copy(); mm = miolos(A, (x0 - 4, y0 - 4, x1 + 4, y1 + 4)); R_[..., 3] = (mm * 255).astype(np.uint8)
        ponte = mm & (A[..., :3].min(-1) < 120); R_[ponte, :3] = 255        # ponte do "!" (tirada depois)
        t = G.Banco('t')
        try: t.amostra(R_, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), EN[n], 'claro', origem=str(n))
        except Exception as e: print('banco: pulei', n, e); continue
        if not confere(t): print('banco: pulei', n, '(letras desalinhadas)'); continue
        for ch, l in t.g.items(): b.g.setdefault(ch, []).extend(l)
        b.gaps += t.gaps; b.esps += t.esps; b.caps += t.caps; b.xs += t.xs
    for ch, l in b.g.items():                     # amostra de largura mediana primeiro (descarta cortes errados)
        if len(l) > 2:
            ws = np.array([it['g'].shape[1] for it in l]); med = np.median(ws)
            l.sort(key=lambda it: abs(it['g'].shape[1] - med))
        elif len(l) == 2 and ch in 'y':
            l.sort(key=lambda it: it['g'].shape[1])
    if 'L' not in b.g: G.monta_L(b, 'E', 'I')
    if 'D' not in b.g:                                   # D = haste do I + metade direita do O
        I = b.glifo('I'); O = b.glifo('O'); gi, go = I['g'], O['g']; h = go.shape[0]
        gi2 = np.asarray(Image.fromarray(gi).resize((gi.shape[1], h), Image.LANCZOS)).clip(0, 1) if gi.shape[0] != h else gi
        meio = go.shape[1] // 2; dir_ = go[:, meio - 2:]
        D = np.zeros((h, gi2.shape[1] + dir_.shape[1] + 2), np.float32); D[:, :gi2.shape[1]] = gi2
        D[:, gi2.shape[1] + 2:] = dir_
        # barras de cima e de baixo ligando a haste à curva
        T = gi2.shape[1]; topo = np.where(go[:, meio] > 0.5)[0]
        t0 = topo[topo < h // 2]; t1 = topo[topo > h // 2]
        if len(t0): D[t0.min():t0.max() + 1, T - 1:gi2.shape[1] + 4] = 1
        if len(t1): D[t1.min():t1.max() + 1, T - 1:gi2.shape[1] + 4] = 1
        b.g['D'] = [dict(O, g=D, origem='I + metade do O')]
    if '!' in b.g:
        for it in b.g['!']:
            g = it['g']; larg = (g > 0.3).sum(1); g[(larg <= 1)] = 0
    G.monta_acento(b, 'ç', 'c', 'cedilha'); G.monta_acento(b, 'ã', 'a', 'til'); G.monta_acento(b, 'à', 'a', 'grave')
    G.monta_acento(b, 'á', 'a', 'agudo'); G.monta_acento(b, 'é', 'e', 'agudo'); G.monta_acento(b, 'ê', 'e', 'circ')
    G.monta_acento(b, 'ó', 'o', 'agudo'); G.monta_acento(b, 'ú', 'u', 'agudo'); monta_i_agudo(b)
    G.monta_acento(b, 'É', 'E', 'agudo', haste='I')
    # q = p espelhado; Q = O + perna; aspas = 2 apóstrofos
    p = b.glifo('p'); b.g['q'] = [dict(p, g=np.fliplr(p['g']).copy(), origem='p espelhado')]
    o = b.glifo('O'); g = o['g']; T = G._traco_de(b, 'l'); h, w = g.shape
    from PIL import ImageDraw
    U = Image.new('F', ((w + 4) * 4, (h + int(T * 1.2)) * 4), 0); d = ImageDraw.Draw(U); s = 4
    d.line([(w * 0.58 * s, h * 0.68 * s), ((w + 1) * s, (h + T * 0.9) * s)], fill=1.0, width=int(T * 1.05 * s))
    Q = np.zeros(((h + int(T * 1.2)), w + 4), np.float32); Q[:h, :w] = g
    Q = np.maximum(Q, G._down(np.asarray(U, np.float32), w + 4, h + int(T * 1.2)))
    b.g['Q'] = [dict(o, g=Q, origem='O + perna')]
    ap = b.glifo("'"); g = ap['g']; esp = max(2, int(round(g.shape[1] * 0.6)))
    A2 = np.zeros((g.shape[0], g.shape[1] * 2 + esp), np.float32); A2[:, :g.shape[1]] = g; A2[:, g.shape[1] + esp:] = g
    b.g['"'] = [dict(ap, g=A2, origem="2 apóstrofos")]
    return b

def disco(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return (x * x + y * y) <= r * r + 0.5

def escreve(A, b, pt, box, cap, base):
    M, s = b.render(pt, cap=cap)
    maxw = 1840 - 2 * CONTORNO
    if M.shape[1] > maxw: M, s = b.render(pt, cap=cap, sx=maxw / M.shape[1])
    P = CONTORNO + 2; Mp = np.pad(M, P)
    ct = ndimage.grey_dilation(Mp, footprint=disco(CONTORNO)); ct = ndimage.gaussian_filter(ct, 0.5).clip(0, 1)
    cx = (box[0] + box[2]) / 2; x0 = int(round(cx - M.shape[1] / 2)) - P; y0 = base - s - P
    G.pinta(A, ct, 0, x0, y0, (0, 0, 0)); G.pinta(A, Mp, 0, x0, y0, (255, 255, 255))
    return M.shape[1]

def fundo_vita(A, n, mk):
    """fundo limpo: a mesma arte na versão japonesa (sem legenda, 960x544, paleta), com cor e grão acertados pela da Steam;
    só entra debaixo das letras inglesas"""
    import cv2
    _, o = txp.abre(os.path.join(R, 'originais_vita', 'cartoes', f'{n}.txp')); d = np.frombuffer(bytes(o[128:]), np.uint8)
    pal = d[:1024].reshape(256, 4)[:, :3]; v = pal[d[1024:1024 + 960 * 544].reshape(544, 960)].astype(np.float32)
    a = A[..., :3].astype(np.float32); ok = ~mk; ok[1076:] &= True; melhor = None
    g = ndimage.binary_dilation(mk, iterations=60) & ok
    for bgr in (0, 1):
        w = v[..., ::-1] if bgr else v
        for h in (1080, 1088):
            for dy in range(-10, 5):
                M = np.float32([[2, 0, 0.5], [0, h / 544, dy + 0.5]]); u = cv2.warpAffine(w, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                e = np.abs(u - a)[g].mean()
                if melhor is None or e < melhor[0]: melhor = (e, u, bgr, h, dy)
    e, u, *info = melhor
    pes = cv2.GaussianBlur(ok.astype(np.float32), (0, 0), 12) + 1e-4
    u = u + cv2.GaussianBlur((a - u) * ok[..., None], (0, 0), 12) / pes[..., None]
    # grão da Steam que a imagem menor não tem: copiado da faixa vizinha de cima
    res = a - cv2.GaussianBlur(a, (0, 0), 1.6); ur = u - cv2.GaussianBlur(u, (0, 0), 1.6)
    liso = ndimage.uniform_filter(np.abs(ur).max(-1), 9) < np.percentile(np.abs(ur).max(-1)[g], 90) + 1
    ys = np.where(mk.any(1))[0]; H = ys.max() - ys.min() + 1; grao = np.zeros_like(a); y0 = ys.min() - H - 4
    grao[ys.min():ys.max() + 1] = res[y0:y0 + H]
    lim = np.percentile(np.abs(res[g]), 97); falta = max(0.0, float(res[g].std()) ** 2 - float(ur[mk].std()) ** 2) ** 0.5 / (float(res[g].std()) + 1e-3)
    if n in (122, 123, 127): falta = 0.0                       # arte de traço liso, sem grão
    ag = ndimage.uniform_filter(np.abs(grao).max(-1), 11); med = np.median(ag[mk]); liso &= ~ndimage.binary_dilation(ag > 1.7 * med + 0.3, iterations=4)
    u = u + np.clip(grao, -lim, lim) * falta * cv2.GaussianBlur(liso.astype(np.float32), (0, 0), 2)[..., None]
    s = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 1.0); s = np.maximum(s, mk)[..., None]
    A[..., :3] = np.clip(a * (1 - s) + u * s + 0.5, 0, 255).astype(np.uint8)
    print('   fundo', n, 'dif %.1f' % e, info, 'grão %.2f' % falta)

def main(prev=None, grava=False, so=None):
    b = banco(); faltam = sorted({c for t in PT.values() for c in t if c != ' ' and c not in b.g})
    if faltam: raise SystemExit(f'faltam letras: {faltam}')
    for n, pt in PT.items():
        if so and n not in so: continue
        A, tga = carrega(n); orig = A.copy(); box = caixa(A)
        r = A[box[1]:box[3], box[0]:box[2], :3].astype(int)
        w = (r.min(-1) > 235).any(1); base = box[1] + np.where(w)[0].max() + 1
        # base pela maioria das letras (ignora descendentes): linha com mais branco perto do fundo
        perfil = (r.min(-1) > 235).sum(1); lim = perfil.max() * 0.25
        base = box[1] + np.where(perfil > lim)[0].max() + 1
        cap = b.metricas()['cap']
        cap_orig = None
        # altura da 1ª maiúscula da legenda original
        lab, nl = ndimage.label(r.min(-1) > 235)
        objs = sorted([o for o in ndimage.find_objects(lab) if o], key=lambda o: o[1].start)
        if objs: cap_orig = objs[0][0].stop - objs[0][0].start
        if not cap_orig or not 40 <= cap_orig <= 50 or not 1050 <= base <= 1062:   # fundo claro confunde a medida
            cap_orig, base = 45, 1058
        mk = mascara_texto(A, box)
        mk = ndimage.binary_dilation(mk, iterations=3); mk[:box[1] - 20] = False
        fundo_vita(A, n, mk)
        W = escreve(A, b, pt, box, cap_orig or cap, base)
        print(n, EN[n], '->', pt, '| cap', cap_orig, 'larg', W)
        if grava:
            os.makedirs(os.path.join(R, 'saida/_data/image'), exist_ok=True)
            txp.troca(caminho(n), os.path.join(R, 'saida/_data/image', f'pcl2dimage{n}.txp'), {tga: Image.fromarray(A)})
        if prev:
            o = Image.new('RGB', (1920, 220)); o.paste(Image.fromarray(orig[960:1070, :, :3]), (0, 0)); o.paste(Image.fromarray(A[960:1070, :, :3]), (0, 110))
            o.save(os.path.join(prev, f'cartao_{n}.png'))
    if prev: b.folha(os.path.join(prev, 'banco_cartoes.png'))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    so = [int(x) for x in os.environ.get('SO', '').split(',') if x]
    main(args[0] if args else None, '--grava' in sys.argv, so)
