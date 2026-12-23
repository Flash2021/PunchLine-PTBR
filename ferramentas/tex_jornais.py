"""Legendas de jornal/TV (_data/image): texto branco com contorno preto no topo à esquerda (mesma fonte dos
cartões de episódio, banco de tex_cartoes). Tradução do letreiro japonês da própria imagem."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, tex_cartoes as T

PT = {'011': 'Interrogatório dos sequestradores do ônibus continua!',        # バスジャック犯取り調べ続く！
      '079': 'Interrogatório dos sequestradores do ônibus continua!',
      '012': 'Cerco com reféns em cinema!!',                                  # 映画館籠城事件発生！！
      '028': 'Urgente: líder do sequestro do ônibus é achado morto!',         # 速報：バスジャックの首謀者、遺体で発見！
      '030': 'Strange Juice resolve mais um caso!!',                          # またまた事件解決！！
      '043': 'Corpo do líder do sequestro seria de outra pessoa?!',           # バスジャック首謀者の遺体、別人か！？
      '048': 'Colegial de Tóquio se suicida em casa?!',                       # 都内の女子高生、自宅にて自殺か！？
      '051': 'Mais uma colegial de Tóquio se suicida?!',                      # 都内の女子高生、またもや自殺か！？
      '081': 'Urgente: líder do sequestro do ônibus continua foragido!',      # 速報：バスジャックの首謀者、依然逃亡中！
      '163': 'Urgente: líder do sequestro do ônibus continua foragido!',
      '089': 'EUA preparam em segredo operação para interceptar asteroide?',  # 米軍、小惑星の迎撃作戦秘密裏に進行中？
      '177': 'Debate acalorado! O que é a Sociedade Q-may?!',                 # 激論！Ｑｍａｙ会とは何なのか！？
      '188': 'Asteroide de 2 km de diâmetro deve cair na Terra em breve'}     # 直径2Kmの小惑星がまもなく地球に落下する模様
ZONA = (0, 40, 1920, 230)
EN = {'011': 'Investigation Into Bus Hijacking Continues', '012': 'Hostage Incident at Movie Theater!',
      '028': 'Breaking: Leader of Bus Hijackers Found Dead', '030': 'Strange Juice Does It Again!',
      '043': 'Body of Bus Hijacker Misidentified?', '048': 'Teenage Girl Kills Herself At Home?!',
      '051': 'Another Teen Girl Suicide?!', '079': 'Questioning of Bus Hijackers Continues!',
      '081': 'Breaking News: Bus Hijacking Leader Remains on the Run!', '163': 'Breaking News: Bus Hijacking Leader Still on the Run!',
      '188': 'A 2km Asteroid Appears to Be Heading Toward Earth'}

def banco():
    b = T.banco(); T.ZONA = ZONA
    for n, en in EN.items():
        _, o = txp.abre(caminho(n)); t = txp.texturas(o)[0]; A = np.asarray(txp.imagem(o, t).convert('RGBA')).copy()
        x0, y0, x1, y1 = T.caixa(A); mm = T.miolos(A, (x0 - 4, y0 - 4, x1 + 4, y1 + 4))
        R_ = A.copy(); R_[..., 3] = (mm * 255).astype(np.uint8); R_[mm & (A[..., :3].min(-1) < 120), :3] = 255
        t_ = G.Banco('j')
        try: t_.amostra(R_, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), en, 'claro', origem=n)
        except Exception as e: print('banco jornal: pulei', n, e); continue
        if not T.confere(t_): print('banco jornal: pulei', n, 'desalinhado'); continue
        for ch in ('2', ':', '?'):
            if ch in t_.g and ch not in b.g: b.g[ch] = t_.g[ch]
    for it in b.g.get('?', []):
        g = it['g']; g[(g > 0.3).sum(1) <= 1] = 0
    G.monta_acento(b, 'ô', 'o', 'circ'); G.monta_acento(b, 'â', 'a', 'circ')
    return b

def caminho(n): return os.path.join(R, 'extraido/steam/_data/image', f'pcl2dimage{n}.txp')

def main(prev=None, grava=False, so=None):
    b = banco()
    falt = sorted({c for t in PT.values() for c in t if c != ' ' and c not in b.g})
    if falt: raise SystemExit(f'faltam letras: {falt}')
    for n, pt in PT.items():
        if so and n not in so: continue
        _, o = txp.abre(caminho(n)); t = txp.texturas(o)[0]
        A = np.asarray(txp.imagem(o, t).convert('RGBA')).copy(); orig = A.copy()
        box = T.caixa(A); m = T.miolos(A, (box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4))
        r = m[box[1]:box[3], box[0]:box[2]]
        lab, k = ndimage.label(r); objs = sorted([q for q in ndimage.find_objects(lab) if q], key=lambda q: q[1].start)
        cap = objs[0][0].stop - objs[0][0].start
        perfil = r.sum(1); base = box[1] + np.where(perfil > perfil.max() * 0.25)[0].max() + 1
        # espessura do contorno: preto à esquerda da 1ª letra
        y = (objs[0][0].start + objs[0][0].stop) // 2 + box[1]; xl = box[0] + objs[0][1].start
        linha = A[y, max(0, xl - 12):xl, :3].max(-1); ct = int((linha < 60).sum()) or 4
        T.CONTORNO = 5                      # medido no 011/089/177 (fundo claro); no escuro a medida falha
        if not 36 <= cap <= 40: cap = 38
        mk = T.mascara_texto(A, box); G.inpinta(A, (0, 0, A.shape[1], A.shape[0]), mk, raio=6)
        M, s = b.render(pt, cap=cap); maxw = 1900 - box[0]
        if M.shape[1] > maxw: M, s = b.render(pt, cap=cap, sx=maxw / M.shape[1])
        P = T.CONTORNO + 2; Mp = np.pad(M, P)
        cont = ndimage.grey_dilation(Mp, footprint=T.disco(T.CONTORNO)); cont = ndimage.gaussian_filter(cont, 0.5).clip(0, 1)
        x0 = box[0] - P; y0 = base - s - P
        G.pinta(A, cont, 0, x0, y0, (0, 0, 0)); G.pinta(A, Mp, 0, x0, y0, (255, 255, 255))
        print(n, '->', pt, '| cap', cap, 'contorno', T.CONTORNO, 'larg', M.shape[1])
        if grava:
            os.makedirs(os.path.join(R, 'saida/_data/image'), exist_ok=True)
            txp.troca(caminho(n), os.path.join(R, 'saida/_data/image', f'pcl2dimage{n}.txp'), {t['nome']: Image.fromarray(A)})
        if prev:
            o2 = Image.new('RGB', (1920, 300)); o2.paste(Image.fromarray(orig[40:190, :, :3]), (0, 0)); o2.paste(Image.fromarray(A[40:190, :, :3]), (0, 150))
            o2.save(os.path.join(prev, f'jornal_{n}.png'))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    so = [x for x in os.environ.get('SO', '').split(',') if x]
    main(args[0] if args else None, '--grava' in sys.argv, so)
