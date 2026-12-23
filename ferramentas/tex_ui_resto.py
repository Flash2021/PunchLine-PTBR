"""Junta, por textura, as edições de vários módulos e grava os .txp:
music_004 (MÚSICA, ESCOLHA, barras), gallery_001 (GALERIA DE CALCINHAS, ESCOLHA, barra), chapter_002 (tudo da
tela de capítulos + ESCOLHA), ui_adv (ESCOLHA, dias), autosave, F1 Ajuda, manual."""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import txp, ajuda, tex_ajudas as TA, tex_titulos as TT, tex_condensada as TC, tex_capitulos as TCAP, tex_episodios as TEP

def main(prev=None):
    texs = {}
    def pega(nome, tga):
        if (nome, tga) not in texs:
            _, o = txp.abre(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp')); tx = {t['nome']: t for t in txp.texturas(o)}
            im = np.asarray(txp.imagem(o, tx[tga]).convert('RGBA')).copy(); texs[(nome, tga)] = (im, im.copy())
        return texs[(nome, tga)]
    b = TA.banco(); bc = TC.banco(); log = []
    im, o = pega('ui_music', 'music_004.tga'); TT.musica(im)
    for box, pts in (((576, 240, 1288, 304), ['Tocar', 'Parar e Sair']), ((1296, 240, 1640, 304), ['Tocar', 'Voltar'])):
        ajuda.refaz(im, o, box, pts, b, log, nome='music:' + pts[1])
    im, o = pega('ui_gallery', 'gallery_001.tga'); TT.galeria(im)
    for nome, tga, box, pts, forc in TA.JOBS:
        im, o = pega(nome, tga); ajuda.refaz(im, o, box, pts, b, log, nome=f'{nome}:{pts[0]}', forcados=forc)
    im, o = pega('ui_chapter', 'chapter_002.tga'); TCAP.cabecalho(im, o); TCAP.pilulas(im, o, b); TCAP.barras(im, o, b, log)
    for nome, tga, box, aba in TC.SELECT:
        im, o = pega(nome, tga); TC.select(im, o, box, aba, bc)
    im, o = pega('ui_adv', 'ui_adv_001.tga'); TC.dias(im, o, bc)
    im, o = pega('ui_chapter', 'episode_001.tga'); TEP.aplica(im, o, b, bc)
    print('\n'.join(log) if log else 'sem avisos')
    por = {}
    for (nome, tga), (im, o) in texs.items(): por.setdefault(nome, {})[tga] = Image.fromarray(im)
    for nome, imgs in por.items():
        txp.troca(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp'), os.path.join(R, 'saida/_data/ui', nome + '.txp'), imgs)
        print('ok:', nome, list(imgs))
    if prev:
        os.makedirs(prev, exist_ok=True)
        for (nome, tga), (im, o) in texs.items():
            def bgc(a):
                i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
            l = Image.new('RGB', (o.shape[1] * 2 + 10, o.shape[0])); l.paste(bgc(o), (0, 0)); l.paste(bgc(im), (o.shape[1] + 10, 0))
            k = min(1, 2400 / l.width); l.resize((int(l.width * k), int(l.height * k))).save(os.path.join(prev, f'lado_{tga[:-4]}.jpg'), quality=88)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
