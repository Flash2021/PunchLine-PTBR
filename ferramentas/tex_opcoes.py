"""Tela de opções (ui_config.txp / config_001.tga): textos da fonte grotesca (branco e preto).
Banco de letras = as palavras brancas originais da própria textura (f, z, í, ú montadas).
Uso: tex_opcoes.py [pasta_previa] -> saida/_data/ui/ui_config.txp"""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F)
sys.path.insert(0, F)
import grotesca as G, txp, ajuda
from scipy import ndimage

ORIG = os.path.join(R, 'extraido/steam/_data/ui/ui_config.txp')
SAI = os.path.join(R, 'saida/_data/ui/ui_config.txp')

# (caixa da tinta original, inglês, PT, largura máxima)  — coluna esquerda 640 px, nomes 544 px
ESQ = [('BGM Volume', 'Volume da Música'), ('SE Volume', 'Volume dos Efeitos'), ('Movie Volume', 'Volume dos Vídeos'),
       ('System Volume', 'Volume do Sistema'), ('Text Speed', 'Velocidade'), ('Synch Text To Audio', 'Sincronizar Texto e Voz'),
       ('Skip Setting', 'Pular Texto'), (None, None), ('Display Hints', 'Mostrar Dicas')]
NOMES = [('Other Female Characters', 'Outras Mulheres'), ('Other Male Characters', 'Outros Homens'), ('Ryuto Teraoka', 'Teraoka Ryuto'),
         ('Chiranosuke', 'Chiranosuke'), ('Rabura Chichibu', 'Chichibu Rabura'), ('Meika Daihatsu', 'Daihatsu Meika'),
         ('Ito Hikiotani', 'Hikiotani Ito'), ('Mikatan Narugino', 'Narugino Mikatan'), ('Yuta Iridatsu', 'Iridatsu Yuta')]
SEGURA = ('Hold', 'Segurar'); APERTA = ('Press', 'Apertar')
BOTAO_X = (390, 490); DESLOCA = 70     # botões L1/R1 vão 70 px para a esquerda ("Pular Texto" é mais curto)

def move_botoes(im):
    for y in (192 + 64 * 6, 192 + 64 * 7, 768 + 64 * 6, 768 + 64 * 7):
        reg = im[y:y + 64, BOTAO_X[0]:BOTAO_X[1]].copy(); im[y:y + 64, BOTAO_X[0]:BOTAO_X[1]] = 0
        im[y:y + 64, BOTAO_X[0] - DESLOCA:BOTAO_X[1] - DESLOCA] = reg

def trabalhos():
    """(caixa de busca, inglês, PT, limite direito) para as versões branca (y 192) e preta (y 768)"""
    out = []
    for y0, modo in ((192, 'claro'), (768, 'escuro')):
        for k, (en, pt) in enumerate(ESQ):
            if not en: continue
            y = y0 + 64 * k
            box = (0, y, 390 if en == 'Skip Setting' else 640, y + 64)
            out.append((box, en, pt, (BOTAO_X[0] - DESLOCA - 12) if en == 'Skip Setting' else box[2] - 6, modo, ''))
        y = y0 + 64 * 6; out.append(((490, y, 640, y + 64), *SEGURA, 636, modo, 'botao'))
        y = y0 + 64 * 7; out.append(((490, y, 640, y + 64), *APERTA, 636, modo, 'botao'))
        for k, (en, pt) in enumerate(NOMES):
            y = y0 + 64 * k; out.append(((640, y, 1184, y + 64), en, pt, 1178, modo, ''))
    return out

def banco(im):
    b = G.Banco('opcoes')
    for box, en, pt, lim, modo, _ in trabalhos():
        if modo == 'claro': b.amostra(im, box, en, 'claro')
    for (y0, y1), ens in AJUDA_EN:
        ic, tx, _ = ajuda.analisa(im, (0, y0, 1100, y1))
        for (a, c), en in zip(tx, ens): b.amostra(im, (a, y0, c, y1), en, 'claro')
    G.monta_f(b); G.monta_z(b); G.monta_agudo(b, 'í', 'i', sem_pingo=True); G.monta_agudo(b, 'ú', 'u')
    G.monta_L(b); G.monta_z2(b, 'Z', 'E', 'I')
    for ch, base, tipo in (('á', 'a', 'agudo'), ('ó', 'o', 'agudo'), ('ã', 'a', 'til'), ('ç', 'c', 'cedilha'), ('Ã', 'A', 'til'),
                           ('õ', 'o', 'til'), ('é', 'e', 'agudo'), ('ê', 'e', 'circ'), ('â', 'a', 'circ'), ('ô', 'o', 'circ')):
        G.monta_acento(b, ch, base, tipo)
    return b

AJUDA_EN = [((1356, 1400), ['Previous Page', 'Reset to Default', 'Switch Display']),
            ((1420, 1464), ['Next Page', 'Reset to Default', 'Switch Display']),
            ((1484, 1528), ['Play Sample', 'Back'])]
AJUDA_PT = [['Página Anterior', 'Restaurar Padrão', 'Trocar Exibição'],
            ['Próxima Página', 'Restaurar Padrão', 'Trocar Exibição'],
            ['Ouvir Amostra', 'Voltar']]
SECOES = [((0, 0, 1744, 64), 'VOICE', 'VOZ'), ((0, 64, 1744, 128), 'SOUND', 'SOM'), ((0, 128, 1744, 192), 'TEXT', 'TEXTO')]
# pílulas: (y0, y1, [texto esquerda, texto direita])
PILULAS = [((838, 888), ['Lidas', 'Tudo']), ((902, 952), ['Lidas', 'Tudo']), ((966, 1016), ['SIM', 'NÃO']), ((1030, 1080), ['SIM', 'NÃO'])]
PIL_X = (1656, 1759, 1864)

def banco_cond():
    P = lambda f: np.asarray(Image.open(os.path.join(R, 'extraido/png/ui', f + '.png')).convert('RGBA'))
    cfg = P('ui_config__config_001'); adv = P('ui_adv__ui_adv_001'); txt = P('ui_adv__ui_adv_text')
    b = G.Banco('condensada')
    b.amostra(cfg, (58, 0, 200, 64), 'VOICE', 'escuro'); b.amostra(cfg, (57, 64, 200, 128), 'SOUND', 'escuro'); b.amostra(cfg, (57, 128, 200, 192), 'TEXT', 'escuro')
    b.amostra(txt, (0, 0, 140, 64), 'SELECT', 'escuro')
    for i, d in enumerate(['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']): b.amostra(adv, (320 + 80 * i, 0, 400 + 80 * i, 64), d, 'alfa')
    G.monta_z2(b)
    return b

def secoes(im, orig, log):
    bc = banco_cond()
    for box, en, pt in SECOES:
        md = G.medida(orig, (58, box[1], 400, box[3]), 'escuro')
        G.preenche(im, (md['x0'] - 3, md['y0'] - 2, md['x1'] + 3, md['y1'] + 2))
        M, sobe = bc.render(pt, cap=md['base'] - md['y0'])
        G.pinta(im, M, sobe, md['x0'], md['base'], tuple(int(c) for c in md['cor']))

def pilulas(im, orig, b, log):
    A = orig.astype(np.int32)
    for (y0, y1), pts in PILULAS:
        for k in (1, 0):
            pt = pts[k]
            xa, xb = PIL_X[k], PIL_X[k + 1]; R_ = A[y0:y1, xa:xb]
            rosa = (R_[..., 1] < 200) & (R_[..., 2] > 225) & (R_[..., 0] > 195) & (R_[..., 3] > 200)
            zona = ndimage.binary_fill_holes(ndimage.binary_closing(rosa, iterations=4))
            if zona.sum() > 0.3 * zona.size:     # metade destacada: texto branco sobre rosa
                txt = zona & ~rosa & (R_[..., 1] > 170); cor = (255, 255, 255)
            else:
                txt = (np.abs(R_[..., 0] - R_[..., 2]) < 12) & (R_[..., 0] < 170) & (R_[..., 3] > 200); cor = (80, 80, 80)
            lab, n = ndimage.label(txt); objs = [o for o in ndimage.find_objects(lab) if o and (o[0].stop - o[0].start) > 6]
            ty0 = min(o[0].start for o in objs); ty1 = max(o[0].stop for o in objs)
            tx0 = min(o[1].start for o in objs); tx1 = max(o[1].stop for o in objs)
            if cor == (255, 255, 255): forte = zona & (R_[..., 1] > 172)
            else: forte = (np.abs(R_[..., 0] - R_[..., 2]) < 14) & (R_[..., 0] < 215) & (R_[..., 3] > 200)
            lab2, _ = ndimage.label(forte); bom = np.zeros_like(forte)
            for i, o in enumerate(ndimage.find_objects(lab2)):
                if o and o[0].start >= ty0 - 3 and o[0].stop <= ty1 + 3 and o[1].start >= tx0 - 4 and o[1].stop <= tx1 + 4: bom |= lab2 == i + 1
            G.inpinta(im, (xa, y0, xb, y1), ndimage.binary_dilation(bom, iterations=2))
            # cap: 'Force'/'ON'/'OFF' = altura da linha (uma linha); 'Already Read' (duas) usa o do lado direito
            uma = pts[0] != 'Lidas' or k == 1
            cap = (ty1 - ty0) if uma else None
            if cap is None: cap = PIL_CAP.get((y0, 1 - k)) or 24
            PIL_CAP[(y0, k)] = cap
            M, sobe = b.render(pt, cap=int(cap * 0.88) if 'Ã' in pt else cap)
            cx = xa + (tx0 + tx1) / 2
            ys_ = np.where(M.max(1) > 0.3)[0]; meio_tinta = (ys_.min() + ys_.max()) / 2   # centra a tinta (acentos inclusos)
            base = int(round(y0 + (ty0 + ty1) / 2 - meio_tinta + sobe))
            G.pinta(im, M, sobe, int(round(cx - M.shape[1] / 2)), base, cor)
PIL_CAP = {}

def titulo_verde(im, orig):
    """CONFIG verde -> OPÇÕES (letras C/O do original; P, E, S e acentos da mesma família)"""
    import cabecalho as C, titulos_tela as TT, botoes as B
    verde = lambda A: (A[..., 3] > 200) & (A[..., 1].astype(int) > 200) & (A[..., 0].astype(int) < 150)
    f = C.Fonte(); f.amostra(orig, (1184, 1200, 1645, 1328), 'CONFIG', corpo=verde); f.tabela(); f.sombra()
    _, Gb = TT.fonte_lilas()
    TT.escreve(im, f, Gb, 'OPÇÕES', (1184, 1196, 1645, 1328), 74, x_ini=1199, base=1313, maxw=440)

def barras(im, orig, b, log):
    cols = None
    for ((y0, y1), en), pt in zip(AJUDA_EN, AJUDA_PT):
        x1 = 1090 if len(pt) == 3 else 486
        pos = ajuda.refaz(im, orig, (0, y0, x1, y1), pt, b, log, colunas=None, nome=pt[0])
        if cols is None and len(pt) == 3: cols = pos


def main(prev=None):
    _, o = txp.abre(ORIG); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['config_001.tga']).convert('RGBA')).copy(); orig = im.copy()
    b = banco(orig); log = []
    move_botoes(im)
    for box, en, pt, lim, modo, tipo in trabalhos():
        md = G.medida(orig, box, modo)
        M, sobe = b.render(pt)
        if tipo == 'botao':   # texto logo depois do botão já movido (mesmo vão do original)
            vao = md['x0'] - 487; md = dict(md); x0 = BOTAO_X[0] + 97 - DESLOCA + vao
            box = (BOTAO_X[1] - DESLOCA, box[1], box[2], box[3])
            md['x0'] = max(md['x0'], box[0])
        else: x0 = md['x0']
        disp = lim - x0
        if M.shape[1] > disp:   # comprime de leve; se ainda não couber, puxa para a esquerda (até o começo da caixa)
            sx = max(0.85, disp / M.shape[1]); M, sobe = b.render(pt, sx=sx)
            if M.shape[1] > disp: x0 = max(box[0] + 2, lim - M.shape[1])
            log.append(f'{pt}: comprimido {sx:.2f}')
        cor = (255, 255, 255) if modo == 'claro' else tuple(int(c) for c in md['cor'])
        G.escreve(im, box, M, sobe, x0, md['base'], cor,
                  apaga_box=(max(box[0], md['x0'] - 3), md['y0'] - 3, min(box[2], md['x1'] + 3), md['y1'] + 3), maxw=disp, log=log, nome=pt)
    secoes(im, orig, log); pilulas(im, orig, b, log); barras(im, orig, b, log); titulo_verde(im, orig)
    print('\n'.join(log) if log else 'sem avisos')
    novo = Image.fromarray(im)
    os.makedirs(os.path.dirname(SAI), exist_ok=True)
    txp.troca(ORIG, SAI, {'config_001.tga': novo})
    if prev:
        def bg(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        lado = Image.new('RGB', (2 * 2000 + 10, 1728))
        lado.paste(bg(orig), (0, 0)); lado.paste(bg(im), (2010, 0))
        lado.save(os.path.join(prev, 'opcoes_lado.png'))
    print('ok:', SAI)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1] if len(sys.argv) > 1 else None)
