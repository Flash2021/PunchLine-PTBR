"""Gera ui_ita_start / ui_achieved_lv (.txp + .anm) com as letras animadas em PT (ferramentas/letras_anim.py)."""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import letras_anim as LA, txp

ACH_PAL = [[(112, 224), (200, 248), (288, 248), (384, 248), (472, 224), (520, 224), (632, 224)],
           [(728, 224), (1208, 224), (808, 224), (1256, 224), (1320, 224), (888, 224), (1296, 576), (968, 224),
            (1048, 224), (1128, 224), (1360, 576), (1160, 224), (1424, 576)]]
ATLAS = {'ui_ita_start': 0.85, 'ui_achieved_lv': 0.85}      # <1: atlas menor que a tela (amplia um pouco)
TEXTOS = {('ui_ita_start', 0, 'TrickChain'): 'Travessugora', ('ui_ita_start', 0, 'Start!'): 'Valendo!',
          ('ui_ita_start', 1, 'Trick'): 'Travessura', ('ui_ita_start', 1, 'Start!'): 'Valendo!',
          ('ui_achieved_lv', 0, 'LevelUp'): 'Subiu de Nível', ('ui_achieved_lv', 0, 'OrderComplete'): 'Missão Cumprida'}

APERTO = {'Missão Cumprida': (1.0, 0), 'Travessugora': (1.0, 0), 'Travessura': (1.0, 545), 'Valendo!': (1.0, 0)}      # cabe na nuvem, sem passar da borda nem cobrir os enfeites
def cor(img, s):
    u0, v0, u1, v1 = s['uv']; A = img[v0:v1, u0:u1]; m = A[..., 3] > 250
    return tuple(int(c) for c in np.median(A[..., :3][m], 0))

def cap_de(img, S, chs='TSCLU'):
    hs = []
    for s in S.values():
        if s['ch'] in chs:
            u0, v0, u1, v1 = s['uv']; ys = np.where(img[v0:v1, u0:u1, 3].max(1) > 127)[0]; hs.append(ys.max() - ys.min() + 1)
    return float(np.median(hs))

def main(prev=None, grava=False):
    dados = {}
    b = LA.Banco()
    for nome, mapa, cortes in (('ui_ita_start', LA.ITA, [111536]), ('ui_achieved_lv', LA.ACH, [])):
        img, tga = LA.carrega(nome); d, S = LA.slots(nome, mapa, cortes)
        if nome == 'ui_achieved_lv':
            pal = [sorted([k for uv in grupo for k in S if k[1][:2] == uv], key=lambda k: S[k]['box'][0]) for grupo in ACH_PAL]
        else: pal = LA.palavras(S)
        caps = {}
        for p in pal:
            caps[p[0]] = cap_de(img, {k: S[k] for k in p}); b.amostra(img, S, p, caps[p[0]])
        cap = float(np.median(list(caps.values())))
        dados[nome] = dict(img=img, tga=tga, d=d, S=S, pal=pal, cap=cap, caps=caps)
    LA.constroi(b)
    for nome, D in dados.items():
        img, S = D['img'], D['S']; novos = {}; orig = img.copy()
        # 1ª passada: tamanho natural de cada palavra; textos repetidos usam o menor (mesma imagem no atlas)
        cr = {}; cores_pt = {}
        for p in D['pal']:
            en = ''.join(S[k]['ch'] for k in p); pt = TEXTOS[(nome, S[p[0]]['anim'], en)]
            o, fit = LA.compoe(b, S, p, pt, orig, D['caps'][p[0]], [cor(orig, S[k]) for k in p], *APERTO.get(pt, (1.2, 900)))
            cr[pt] = min(cr.get(pt, 1e9), D['caps'][p[0]] * fit)
        for p in D['pal']:
            en = ''.join(S[k]['ch'] for k in p); pt = TEXTOS[(nome, S[p[0]]['anim'], en)]
            cores = cores_pt.setdefault(pt, [cor(orig, S[k]) for k in p])
            o, fit = LA.compoe(b, S, p, pt, orig, D['caps'][p[0]], cores, *APERTO.get(pt, (1.2, 900)), cap_r=cr[pt] * ATLAS.get(nome, 1.0))
            print(nome, en, '->', pt, 'escala %.2f' % fit); novos.update(o)
        letras_uv = [S[k]['uv'] for k in S]
        d = D['d']; import anm
        outros = [uv for _, t, uv, v, c in anm.pecas2(d) if uv not in letras_uv]
        imgs = {}; iguais = {}
        for k, v in novos.items():
            if v is None: continue
            h = (v[0].shape, v[0].tobytes())
            if h in iguais: continue
            iguais[h] = k; imgs[k] = v[0]
        novo = orig.copy(); uvs = LA.empacota(novo, letras_uv, outros, imgs)
        for k, v in novos.items():
            if v is not None and k not in uvs: uvs[k] = uvs[iguais[(v[0].shape, v[0].tobytes())]]
        nd = LA.remapeia(d, S, novos, uvs)
        D.update(novo=novo, nd=nd, novos=novos)
        if grava:
            os.makedirs(os.path.join(R, 'saida/_data/ui'), exist_ok=True)
            txp.troca(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp'), os.path.join(R, 'saida/_data/ui', nome + '.txp'), {D['tga']: Image.fromarray(novo)})
            open(os.path.join(R, 'saida/_data/ui', nome + '.anm'), 'wb').write(nd); print('ok:', nome)
        if prev:
            # quadro de repouso: cada peça na caixa nova, lida do atlas novo pelo uv novo
            import anm
            S2 = LA.slots.__wrapped__(nd) if hasattr(LA.slots, '__wrapped__') else None
            for pi, pal_ in enumerate(D['pal']):
                tela = Image.new('RGBA', (1400, 300), (60, 60, 90, 255)); anim = pi
                for k in pal_:
                    s = S[k]
                    if novos.get(k) is None: continue
                    u0, v0, u1, v1 = uvs[k]; X0, X1, Y0, Y1 = novos[k][1]
                    pc = Image.fromarray(novo[v0:v1, u0:u1]).resize((max(1, round(X1 - X0)), max(1, round(Y1 - Y0))), Image.LANCZOS)
                    tela.alpha_composite(pc, (int(round(X0)) + 700, int(round(Y0)) + 150 - int(np.median([S[q]['box'][3] for q in pal_]))))
                tela.convert('RGB').save(os.path.join(prev, f'letras_{nome}_{anim}.png'))
            bg = Image.new('RGBA', novo.shape[1::-1], (60, 60, 90, 255)); bg.alpha_composite(Image.fromarray(novo))
            bg.convert('RGB').save(os.path.join(prev, f'atlas_{nome}.jpg'), quality=85)
    return dados

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '--grava' else None, '--grava' in sys.argv)
