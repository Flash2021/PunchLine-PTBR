"""Telas de celular/e-mail (_data/image 032..097): linhas brancas com contorno preto à esquerda -> PT-BR do japonês
da tela (falas já ditas nos diálogos mantêm a mesma tradução). Mesma fonte dos cartões (banco tex_cartoes +
amostras das próprias linhas, que trazem @ . : e números).
052 = enigma da bomba: no JP わ=2 が=9 い=6 の=7 ち=4 (わがいのち); em PT as letras de "minha" (m=2 i=9 n=6 h=7 a=4),
resposta 29674, dica 5148 "[minha vida]"."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, tex_cartoes as T, tex_jornais as TJ

FH = 'From:frontier-headman@egweb.ne.jp'; DH = 'De: frontier-headman@egweb.ne.jp'
EN = {
 '032': ['Gliese', 'Hello, Rabura', 'Gliese', 'Thank you for responding to my message.', 'Gliese', 'Are you really a medium?',
         'Gliese', 'To tell you the truth, that surprised me.'],
 '036': ['Gliese', 'Rabura, thank you for responding to my message.', 'Gliese', "I'll be waiting there for you tomorrow at 5:00 PM."],
 '039': ['Inbox', FH, 'To:Ito Hikiotani', "It's okay. Don't worry. I'll kill them for you."],
 '052': ['Inbox', FH, 'To:Ito Hikiotani', '2id you find the pr9sent I sent you?', 'I guess not.', 'A s4ame, be1ause Chris7mas is long over.',
         'You might find this one 6 little less to your liki3g.', "This time, you're getting... DEATH."],
 '056': ['Inbox', FH, 'To:Ito Hikiotani', "There's been a third victim. Mashiyo Sakazumi.", "If you don't want to lose any more classmates,",
         'come to Ishinogari Shrine inside the park tomorrow night at 11:00 PM.', "Let's talk about things. I'm sure we can work things out."],
 '060': ['Inbox', FH, 'To:Ito Hikiotani', "Why aren't you here? Are you going to betray me?", 'This is your last chance. Come to Ishinogari Shrine now.',
         "If you're not here in 10 minutes, I kill the bear."],
 '061': ['Inbox', 'From:Ito Hikiotani', 'To:frontier-headman@egweb.ne.jp', "I'm not going to betray you. So please don't hurt Muhi, the baby bear.",
         'I want to give you something important,', 'so can you come to the roof of Korai House in 1 hour?',
         "There's nobody here right now. I think we can have a nice long chat.", "But if something happens to Muhi, on the other hand... I'll say it again.",
         "I'm not going to betray you. So please, don't betray me, either."],
 '062': ['Inbox', FH, 'To:Ito Hikiotani', "All right. I'll come to Korai House.", 'But only if there really is no one else there.',
         "If I find out you're lying, the bear dies on the spot.", "I'll say the same thing you just told me.",
         "I won't betray you, so please, don't betray me.", 'Got it?'],
 '097': ['Inbox', 'From:eggs-lie@egweb.ne.jp', 'To:Mikatan Narugino', 'Chiyoko', "I've got Ito.", 'Come to Ishinogari Shrine, now.', 'Bring Pine...'],
}
PT = {
 '032': ['Gliese', 'Boa noite, Rabura-san.', 'Gliese', 'Obrigado pela resposta.', 'Gliese', 'É verdade que a senhorita é médium?',
         'Gliese', 'Para ser sincero, fiquei surpreso.'],
 '036': ['Gliese', 'Rabura-san, obrigado pela resposta.', 'Gliese', 'Então, amanhã às 17h, estarei esperando no local que a senhorita indicou.'],
 '039': ['Caixa de entrada', DH, 'Para: Hikiotani Ito', 'Está tudo bem, não se preocupe. Eu vou matar, com certeza.'],
 '052': ['Caixa de entrada', DH, 'Para: Hikiotani Ito', 'Você 4inda não percebeu o presente que eu te 2andei?', 'O Natal já passou faz te2po...',
         'Que pe6a, mas fazer o quê. Ac7o que, e2 troca,', 'vou te d4r 4lgo u2 pouco m9is importante.', 'Agora você vai ganhar... "minha vida".'],
 '056': ['Caixa de entrada', DH, 'Para: Hikiotani Ito', 'Surgiu a terceira vítima: Sakazumi Mashiyo.', 'Se não quer perder mais colegas de classe,',
         'venha ao Santuário Ishinogari, dentro do parque, amanhã às 23h.', 'Conversando, com certeza vamos nos entender.'],
 '060': ['Caixa de entrada', DH, 'Para: Hikiotani Ito', 'Por que não veio? Pretende me trair?', 'Esta é a última chance. Venha agora ao Santuário Ishinogari.',
         'Se não vier em 10 minutos, eu mato o filhote de urso.'],
 '061': ['Enviados', 'De: Hikiotani Ito', 'Para: frontier-headman@egweb.ne.jp', 'Não pretendo trair você. Por isso, por favor, poupe o Muhi, o filhote.',
         'Quero te entregar uma coisa importante,', 'então pode vir ao terraço do Korai-kan daqui a 1 hora?',
         'Agora não tem ninguém aqui. Acho que dá para conversarmos com calma.', 'Mas, se acontecer alguma coisa com o Muhi... Vou repetir:',
         'Não pretendo trair você. Então, por favor, não me traia também.'],
 '062': ['Caixa de entrada', DH, 'Para: Hikiotani Ito', 'Certo. Vou ao Korai-kan.', 'Mas só se for verdade que não tem ninguém lá.',
         'Se eu descobrir que é mentira, mato o filhote na mesma hora.', 'Devolvo a sua mensagem tal e qual:', 'não me traia.', 'Entendeu?'],
 '097': ['Caixa de entrada', 'De: eggs-lie@egweb.ne.jp', 'Para: Narugino Mikatan', 'Chiyoko', 'A Ito está comigo.', 'Venha agora ao Santuário Ishinogari.',
         'Junto com o Pine...'],
}

def caminho(n):
    return os.path.join(R, 'extraido/steam/_data/image', n + '.txp' if not n[0].isdigit() else f'pcl2dimage{n}.txp')
def carrega(n):
    _, o = txp.abre(caminho(n)); t = txp.texturas(o)[0]
    return np.asarray(txp.imagem(o, t).convert('RGBA')).copy(), t['nome']

SEG = {}          # imagem -> vão mínimo (px) que separa rótulos na mesma faixa

def linhas(A, seg=None):
    """caixas das linhas de texto (branco contornado); com seg, cada faixa é dividida nos vãos > seg px"""
    m = T.miolos(A, (0, 0, A.shape[1], A.shape[0]))
    perfil = m.sum(1) > 0
    lab, n = ndimage.label(perfil)
    out = []
    for sl, in ndimage.find_objects(lab):
        y0, y1 = sl.start, sl.stop
        if y1 - y0 < 12: continue
        cols = np.where(m[y0:y1].any(0))[0]
        if seg:
            for g in np.split(cols, np.where(np.diff(cols) > seg)[0] + 1):
                yy = np.where(m[y0:y1, g.min():g.max() + 1].any(1))[0]
                out.append((int(g.min()), y0 + int(yy.min()), int(g.max()) + 1, y0 + int(yy.max()) + 1))
        else: out.append((int(cols.min()), y0, int(cols.max()) + 1, y1))
    # junta pingos/acentos soltos acima da linha (faixas finas coladas)
    return out, m

def monta_V(b):
    A = b.glifo('A'); g = A['g'].copy(); h, w = g.shape
    # tira a barra: nas linhas com 1 trecho só (barra), mantém só as bordas das diagonais (interpola)
    runs = []
    for y in range(h):
        xs = np.where(g[y] > 0.5)[0]; segs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1) if len(xs) else []
        runs.append(segs)
    larg = [len(r) for r in runs]
    zona = [y for y in range(int(h * 0.45), int(h * 0.9)) if larg[y] == 1]
    if zona:
        ya, yb = min(zona) - 1, max(zona) + 1
        for y in range(ya + 1, yb):
            t = (y - ya) / (yb - ya); g[y] = g[ya] * (1 - t) + g[yb] * t
    V = np.flipud(g).copy()
    b.g['V'] = [dict(A, g=V, origem='A de cabeça para baixo, sem barra')]

def banco():
    b = TJ.banco(); T.ZONA = (0, 0, 1920, 1080)
    for n, ens in EN.items():
        A, _ = carrega(n); bx, m = linhas(A, SEG.get(n))
        if len(bx) != len(ens): print('banco celular: linhas', n, len(bx), '!=', len(ens)); continue
        R_ = A.copy(); R_[..., 3] = (m * 255).astype(np.uint8); R_[m & (A[..., :3].min(-1) < 120), :3] = 255
        for (x0, y0, x1, y1), en in zip(bx, ens):
            if not en: continue
            t = G.Banco('c')
            try: t.amostra(R_, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), en, 'claro', origem=n)
            except Exception: continue
            if not T.confere(t):
                if n == '052' and '3' in t.g and '3' not in b.g: b.g['3'] = t.g['3']   # conferido à vista (liki3g)
                continue
            for ch, l in t.g.items():
                if ch not in b.g and ch not in '@6': b.g[ch] = l
    if 'V' not in b.g: monta_V(b)
    if 'Ó' not in b.g: G.monta_acento(b, 'Ó', 'O', 'agudo', haste='I')
    if '6' not in b.g and '9' in b.g:                      # 6 = 9 girado (mesmo desenho na fonte)
        n9 = b.glifo('9'); b.g['6'] = [dict(n9, g=np.rot90(n9['g'], 2).copy(), origem='9 girado')]
    for ch in 'Ú':
        pass
    return b

def main(prev=None, grava=False, so=None):
    b = banco()
    falt = sorted({c for ls in PT.values() for t in ls for c in (t.split(' ', 1)[0] if '@' in t else t) if c != ' ' and c not in b.g})
    if falt: raise SystemExit(f'faltam letras: {[hex(ord(c)) for c in falt]} {falt}')
    for n, pts in PT.items():
        if so and n not in so: continue
        A, tga = carrega(n); orig = A.copy(); bx, m = linhas(A, SEG.get(n))
        if len(bx) != len(pts): print('PULEI', n, 'linhas', len(bx), 'esperava', len(pts)); continue
        # altura de maiúscula: 1ª letra da 1ª linha
        x0, y0, x1, y1 = bx[0]; lab, k = ndimage.label(m[y0:y1, x0:x1])
        ob = sorted([q for q in ndimage.find_objects(lab) if q], key=lambda q: q[1].start)
        o1 = ob[1] if pts[0][:1] in '["(' and len(ob) > 1 else ob[0]; cap = o1[0].stop - o1[0].start
        T.CONTORNO = 4
        for box in bx:
            mk = ndimage.binary_dilation(T.mascara_texto(A, box), iterations=3); ya, yb = max(0, box[1] - 30), min(A.shape[0], box[3] + 30)
            G.inpinta(A, (0, ya, A.shape[1], yb), mk[ya:yb], raio=5)
        for i_, ((x0, y0, x1, y1), pt, en) in enumerate(zip(bx, pts, EN[n])):
            lim = None
            if SEG.get(n):                                  # rótulos lado a lado: até o próximo da mesma faixa
                prox = [b_[0] for b_ in bx if b_[0] > x1 and abs(b_[1] - y0) < 20]
                lim = (min(prox) - x0 - 24) if prox else int((x1 - x0) * 1.5)
            r = m[y0:y1, x0:x1]; perfil = r.sum(1); base = y0 + np.where(perfil > perfil.max() * 0.25)[0].max() + 1
            cola = None
            if '@' in pt:                                   # endereço de e-mail: pixels originais, só o prefixo muda
                pref, mail = pt.split(' ', 1); npref = en.index(':') + 1
                cols = np.where(r.any(0))[0]; grupos = np.split(cols, np.where(np.diff(cols) > 1)[0] + 1)
                def dois_pontos(gr):
                    if len(gr) > 14: return False
                    lin = np.where(r[:, gr].any(1))[0]; return len(lin) and (np.diff(lin) > 3).any()
                k = next(i for i, gr in enumerate(grupos) if dois_pontos(gr))
                xs = grupos[k + 1][0] + x0            # 1ª coluna do endereço
                mk = T.mascara_texto(orig, (xs, y0, x1, y1)); mk[:, :xs - T.CONTORNO - 2] = False
                dp = np.zeros_like(mk); dp[y0:y1, x0:xs] = m[y0:y1, x0:xs]                  # pingos do ':' e antes
                mk &= ~ndimage.binary_dilation(dp, iterations=T.CONTORNO + 2)
                cola = (mk, xs); pt = pref
            M, s = b.render(pt, cap=cap); maxw = min(1900 - x0, lim or 10 ** 6)
            if M.shape[1] > maxw: M, s = b.render(pt, cap=cap, sx=maxw / M.shape[1])
            P = T.CONTORNO + 2; Mp = np.pad(M, P)
            ct = ndimage.grey_dilation(Mp, footprint=T.disco(T.CONTORNO)); ct = ndimage.gaussian_filter(ct, 0.5).clip(0, 1)
            G.pinta(A, ct, 0, x0 - P, base - s - P, (0, 0, 0)); G.pinta(A, Mp, 0, x0 - P, base - s - P, (255, 255, 255))
            if cola:
                mk, xs = cola; dx = x0 + M.shape[1] + int(round(b.metricas()['esp'] * cap / b.metricas()['cap'])) - xs
                ys_, xs_ = np.where(mk); ok = (xs_ + dx >= 0) & (xs_ + dx < A.shape[1])
                A[ys_[ok], xs_[ok] + dx] = orig[ys_[ok], xs_[ok]]
        print(n, 'ok, linhas', len(bx), 'cap', cap)
        if grava:
            os.makedirs(os.path.join(R, 'saida/_data/image'), exist_ok=True)
            txp.troca(caminho(n), os.path.join(R, 'saida/_data/image', os.path.basename(caminho(n))), {tga: Image.fromarray(A)})
        if prev:
            Image.fromarray(np.concatenate([orig[:, :1500, :3], A[:, :1500, :3]], 1)).resize((1500, 540 * A.shape[0] // 1080)).save(os.path.join(prev, f'cel_{n}.png'))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    so = [x for x in os.environ.get('SO', '').split(',') if x]
    main(args[0] if args else None, '--grava' in sys.argv, so)
