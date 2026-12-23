"""Barras de ajuda e mensagens curtas na fonte grotesca (branco sobre preto): salvamento rápido, F1 Ajuda,
manual, galeria."""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import grotesca as G, txp, ajuda, tex_opcoes as TO

def P(f): return np.asarray(Image.open(os.path.join(R, 'extraido/png/ui', f + '.png')).convert('RGBA'))

def banco():
    b = TO.banco(P('ui_config__config_001'))
    b.amostra(P('ui_autosave__autosave_001'), (110, 40, 640, 120), 'Quicksave complete.', 'claro')
    G.monta_j(b)
    return b

# txp, tga, caixa, textos PT, ícones forçados
JOBS = [('ui_autosave', 'autosave_001.tga', (0, 40, 640, 120), ['Salva rápida feita.'], [(58, 94)]),
        ('ui_title_help', 'Title_Help.tga', (0, 0, 272, 72), ['Ajuda'], None),
        ('ui_manual', 'manual_001.tga', (0, 0, 624, 64), ['Virar Página', 'Voltar'], [(142, 182)]),
        ('ui_gallery', 'gallery_001.tga', (100, 400, 870, 464), ['Mudar Página', 'Trocar Exibição', 'Voltar'], None)]

def aplica(nome, tga, box, pts, forc, b, log, im=None):
    orig_txp = os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp')
    _, o = txp.abre(orig_txp); tx = {t['nome']: t for t in txp.texturas(o)}
    if im is None: im = np.asarray(txp.imagem(o, tx[tga]).convert('RGBA')).copy()
    orig = np.asarray(txp.imagem(o, tx[tga]).convert('RGBA')).copy()
    ajuda.refaz(im, orig, box, pts, b, log, nome=f'{nome}:{pts[0]}', forcados=forc)
    return im, orig

def main(prev=None):
    b = banco(); log = []; prontos = {}
    for nome, tga, box, pts, forc in JOBS:
        im, orig = aplica(nome, tga, box, pts, forc, b, log, prontos.get((nome, tga)))
        prontos[(nome, tga)] = im
        if prev:
            x0, y0, x1, y1 = box
            l = np.concatenate([orig[y0:y1, x0:x1], im[y0:y1, x0:x1]], 0)
            i = Image.fromarray(l); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); c.convert('RGB').save(os.path.join(prev, f'ajuda_{nome}.png'))
    print('\n'.join(log) if log else 'sem avisos')
    return prontos

def grava(prontos):
    por = {}
    for (nome, tga), im in prontos.items(): por.setdefault(nome, {})[tga] = Image.fromarray(im)
    for nome, imgs in por.items():
        txp.troca(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp'), os.path.join(R, 'saida/_data/ui', nome + '.txp'), imgs)
        print('ok:', nome)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = main(sys.argv[1] if len(sys.argv) > 1 else None)
    if '--grava' in sys.argv: grava(p)
