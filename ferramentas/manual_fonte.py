"""Fonte do corpo do manual (_data/image/win_manual.txp): letras recortadas das linhas da página STORY (02),
texto preto em fundo branco, corpo grande (as outras páginas usam a mesma letra reduzida)."""
import os, sys, pickle
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G
from scipy import ndimage
def pagina(n): return np.array(Image.open(os.path.join(R, f'extraido/png/image/win_manual__win_punchiline{n:02d}.png')).convert('RGBA'))
STORY = ["Yuta Iridatsu is a high school boy whose soul has been forced out of his body after a", "certain incident.",
 "He wakes up in Korai House, the apartment building he lives in,", "where he is suddenly confronted by a mysterious cat spirit named Chiranosuke,",
 "who tells him that if he wants his body back, he needs to find a holy book hidden", "somewhere in Korai House.",
 "Yuta begins his search of Korai House,", "but when he happens to see one of the female residents\u2019 panties, something terrible",
 "happens to Earth!", "Yuta must use his spirit powers to meddle with the lives of the girls in Korai House,",
 "and solve the mysteries behind humanity's extinction.", "Will he be able to reach the happiest, most peaceful future?!"]

START = ["Punch Line is an adventure game where you see the story from the view of Yuta, the", "protagonist.",
 "You'll play the game by reading the text, making choices, and playing tricks and", "setting up Trick Chains.",
 "If you pick the wrong choice, you might run into a game over where humanity goes extinct.",
 "The goal of this game is to avoid getting a game over and reach the happy ending", "(the happiest, most peaceful future).",
 "It's up to Yuta whether the story ends with a game over or a happy ending.",
 "History will change depending on whether or not Yuta sees the heroines\u2019 panties.",
 "Will he give in to his lusts and cause humanity to go extinct?",
 "Or can he control himself and reach the happiest, most peaceful future?", "It's the ultimate choice. Which will you pick?"]
TITULO_TAB = [((52, 686, 294, 744), 'NEW GAME'), ((52, 748, 294, 802), 'LOAD'), ((52, 806, 294, 868), 'CONFIG'),
              ((52, 872, 294, 920), 'SPECIAL'), ((52, 968, 294, 1026), 'MANUAL'),
              ((298, 686, 1205, 744), 'Start the game from the beginning.'), ((298, 748, 1205, 802), 'Resume the game from a save.'),
              ((298, 806, 1205, 868), 'Configure various settings.'), ((298, 872, 1205, 920), 'Start the game from a later point, or enjoy various'),
              ((298, 920, 1205, 966), 'bonus materials.'), ((298, 968, 1205, 1026), 'Bring up the game manual (This screen).')]

EXTRAS = [  # (página, caixa exata de UMA palavra/linha, texto, claro)
 (11, (300, 527, 1205, 575), 'Adjust the BGM volume.', True),
 (13, (340, 306, 404, 352), 'just', True),
 (11, (54, 570, 240, 610), 'Volume', True),
 (18, (55, 374, 128, 406), 'out-of-', False),
 (18, (1606, 374, 1668, 404), '101.', False),
 (9, (300, 818, 1195, 868), 'Loads your quick save data.', True),
]

def linhas_cl(A, y0, y1, x0, x1, claro):
    sub = A[:, x0:x1]; L = sub[y0:y1, :, :3].astype(int)
    m = (L.min(-1) > 150) if claro else (L.max(-1) < 110)
    rows = m.mean(1) > 0.004; out = []; i = 0
    while i < len(rows):
        if rows[i]:
            j = i
            while j < len(rows) and rows[j]: j += 1
            if j - i > 8:
                cols = np.where(m[i:j].any(0))[0]; out.append((x0 + int(cols.min()) - 2, y0 + i - 2, x0 + int(cols.max()) + 3, y0 + j + 2))
            i = j
        else: i += 1
    return out

def linhas(A, y0, y1, escuro=True, lim=0.004):
    L = A[y0:y1, :, :3].astype(int).max(-1); m = (L < 110) if escuro else (L > 150)
    rows = m.mean(1) > lim; out = []; i = 0
    while i < len(rows):
        if rows[i]:
            j = i
            while j < len(rows) and rows[j]: j += 1
            if j - i > 8:
                cols = np.where(m[i:j].any(0))[0]; out.append((int(cols.min()) - 2, y0 + i - 2, int(cols.max()) + 3, y0 + j + 2))
            i = j
        else: i += 1
    return out

XH = set('acemnorsuvwxz'); ASC = set('bdfhkl'); DESC = set('gpqy')

def ok_letra(ch, it, cap=None):
    g = it['g']; cap = cap or it.get('cap') or 40; r = it['sobe'] / cap; prof = (g.shape[0] - it['sobe']) / cap; w = g.shape[1] / cap
    if ch in 'xvz': return 0.62 < r < 0.80 and prof < 0.12 and w < 0.62
    if ch in 'wm': return 0.62 < r < 0.80 and prof < 0.12
    if ch in XH: return 0.62 < r < 0.80 and prof < 0.12 and w < 0.66
    if ch == '-': return 0.25 < r < 0.55 and g.shape[0] / cap < 0.18
    if ch in "'’": return r > 0.85 and g.shape[0] / cap < 0.45
    if ch in ASC: return 0.92 < r < 1.18 and prof < 0.12
    if ch == 't': return 0.78 < r < 1.05 and prof < 0.12
    if ch in 'ij': return 0.85 < r < 1.18
    if ch in DESC: return 0.58 < r < 0.86 and 0.14 < prof < 0.45
    if ch.isupper() or ch.isdigit(): return 0.88 < r < 1.14 and (prof < 0.12 or ch in 'Q')
    if ch == '!': return 0.85 < r < 1.15 and w < 0.32
    if ch == '?': return 0.85 < r < 1.15 and 0.3 < w < 0.7
    if ch in '.,': return r < 0.32
    return True

def _monta(fontes, log):
    b = G.Banco('manual')
    for A, bx, t, modo, org in fontes:
        try: b.amostra(A, bx, t, modo, origem=org)
        except ValueError as e: log('  pulei:', e)
    ruins = set(); caps = {}
    for ch, its in b.g.items():                    # altura de referência de cada linha: hastes (b d h k l) e maiúsculas
        if ch in 'bdhklBDEFHIKLNPRT0123456789':
            for it in its: caps.setdefault(it['origem'], []).append(it['sobe'])
    caps = {o: float(np.median(v)) for o, v in caps.items()}
    xs = {}
    for ch, its in b.g.items():
        if ch in 'acemnorsuvwxz':
            for it in its: xs.setdefault(it['origem'], []).append(it['sobe'])
    for o, v in xs.items():
        if o not in caps: caps[o] = float(np.median(v)) / 0.72
    from collections import Counter
    tot = Counter(); mal = Counter(); ruim_it = set()
    for ch, its in b.g.items():
        for it in its:
            c = caps.get(it['origem']); tot[it['origem']] += 1
            if c and not ok_letra(ch, it, c): mal[it['origem']] += 1; ruim_it.add(id(it))
    ruins = {o for o in tot if mal[o] > 0.12 * tot[o]}
    for ch in list(b.g):
        b.g[ch] = [it for it in b.g[ch] if id(it) not in ruim_it]
    for ch, its in b.g.items():
        for it in its:
            if it['origem'] in caps: it['cap'] = int(round(caps[it['origem']]))
    log('  linhas descartadas:', len(ruins))
    for ch in list(b.g):
        b.g[ch] = [it for it in b.g[ch] if it['origem'] not in ruins]
        if not b.g[ch]: del b.g[ch]
    for ch, its in b.g.items():
        if len(its) > 2: ws = np.array([it['g'].shape[1] / (it.get('cap') or 40) for it in its]); b.g[ch] = [its[int(np.argsort(ws)[len(ws) // 2])]]
    return b

LINHAS = [  # (página, zona folgada em volta de UMA linha, texto, claro) -> a faixa da linha é achada e o resto apagado
 (18, (50, 600, 570, 638), 'He came to Korai House to live in', False),
 (18, (50, 633, 570, 671), "his sister's apartment while she was", False),
 (18, (50, 666, 570, 704), 'participating in an overseas exchange', False),
 (18, (50, 435, 570, 473), 'a strong sense of justice and truly cares', False),
 (18, (50, 402, 570, 440), 'unemotional on the surface, but he has', False),
 (18, (50, 501, 570, 539), 'hearted boy, which is why he gets a', False),
 (18, (1344, 336, 1862, 374), 'A laid-back, airheaded idol. The', False),
 (18, (1344, 402, 1862, 440), 'A member of the idol group "She\'s', False),
 (18, (1344, 501, 1862, 539), "when she's panicking or talking to", False),
 (18, (1344, 567, 1862, 605), 'from Tsugaru, the place where she', False),
 (18, (1344, 633, 1862, 671), "She's actually the super heroine", False),
 (2, (760, 800, 1160, 864), 'happens to Earth!', False),
 (8, (50, 205, 225, 275), 'Use the', False),
 (16, (50, 175, 136, 230), 'Just', False),
 (11, (300, 612, 1205, 660), 'Adjust the SE volume.', True),
 (11, (300, 700, 1205, 748), 'Adjust the volume of movies.', True),
 (11, (300, 788, 1205, 836), 'Adjust the volume of system sounds.', True),
 (11, (54, 1005, 1205, 1050), 'at the current volume.', True),
 (17, (270, 490, 1500, 535), 'Listen to the BGM that plays during the game. This option will be selectable', True),
 (17, (270, 962, 1500, 1008), 'This short anime contains the epilogue to the story. This option will be', True),
 (9, (52, 518, 290, 562), 'QUICK SAVE', True),
 (9, (300, 645, 1195, 690), '*Quick save data will be lost upon shutting down the', True),
 (19, (54, 398, 240, 442), 'Room 102.', False),
 (19, (1346, 396, 1700, 440), 'occupant of Room 102.', False),
 (4, (300, 435, 930, 480), 'selection box / Stop message skip', True),
 (4, (300, 520, 930, 565), 'movies except the opening and', True),
 (4, (1230, 297, 1860, 342), 'Hold down to skip text (Select', True),
]

def linha_limpa(A, zona, claro):
    """recorta a zona e apaga os pedaços das linhas vizinhas (fica só a faixa principal)"""
    x0, y0, x1, y1 = zona; sub = A[y0:y1, x0:x1].copy(); cov = G.cobertura(sub, 'claro' if claro else 'escuro')
    prof = cov.sum(1); pk = int(np.argmax(prof)); on = prof > prof.max() * 0.2
    t0 = pk; t1 = pk
    while t0 > 0 and on[t0 - 1]: t0 -= 1
    while t1 < len(on) - 1 and on[t1 + 1]: t1 += 1
    hb = t1 - t0 + 1; lab, n = ndimage.label(cov > 0.2)
    for i, o in enumerate(ndimage.find_objects(lab)):
        if o is None: continue
        a, b_ = o[0].start, o[0].stop
        dentro = (b_ > t0 + 0.3 * hb and a < t1 - 0.3 * hb) or (b_ >= t0 - 0.9 * hb and b_ <= t0 + 0.3 * hb and (b_ - a) < 0.6 * hb)
        if not dentro: sub[lab == i + 1, :3] = 0 if claro else 255
    return sub

def fontes():
    out = []
    A = pagina(2); bxs = linhas(A, 282, 1075)
    out += [(A, bx, t, 'escuro', f'story{i}') for i, (bx, t) in enumerate(zip(bxs, STORY))]
    A = pagina(6); bxs = linhas(A, 200, 1075)
    if len(bxs) == len(START): out += [(A, bx, t, 'escuro', f'start{i}') for i, (bx, t) in enumerate(zip(bxs, START))]
    A = pagina(7); out += [(A, bx, t, 'claro', f'titulo{i}') for i, (bx, t) in enumerate(TITULO_TAB)]
    for i, (pg, bx, t, cl) in enumerate(EXTRAS): out.append((pagina(pg), bx, t, 'claro' if cl else 'escuro', f'extra{i}'))
    for i, (pg, z, t, cl) in enumerate(LINHAS):
        sub = linha_limpa(pagina(pg), z, cl); out.append((sub, (0, 0, sub.shape[1], sub.shape[0]), t, 'claro' if cl else 'escuro', f'linha{i}'))
    return out

def banco(tipo='escuro', log=print):
    """alfabeto do texto escuro (padrão) ou claro; letras que faltam vêm do outro tipo"""
    cache = os.path.join(R, f'saida/_banco_manual_{tipo}.pkl')
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(__file__): return pickle.load(open(cache, 'rb'))
    fs = fontes(); prim = _monta([f for f in fs if f[3] == tipo], log); seg = _monta([f for f in fs if f[3] != tipo], log)
    for ch, its in seg.g.items():
        if ch not in prim.g: prim.g[ch] = its
    pickle.dump(prim, open(cache, 'wb')); return prim

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for t in ('escuro', 'claro'): b = banco(t); print(t, ''.join(sorted(b.g)))
