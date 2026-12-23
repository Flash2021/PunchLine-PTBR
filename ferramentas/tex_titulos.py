"""MUSIC -> MÚSICA (ui_music/music_004), PANTS GALLERY -> GALERIA DE CALCINHAS (ui_gallery/gallery_001)."""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import titulos_tela as TT, txp

def abre(nome, tga):
    _, o = txp.abre(os.path.join(R, 'extraido/steam/_data/ui', nome + '.txp')); tx = {t['nome']: t for t in txp.texturas(o)}
    return np.asarray(txp.imagem(o, tx[tga]).convert('RGBA')).copy()

def musica(im):
    f, Gb = TT.fonte_lilas()
    TT.escreve(im, f, Gb, 'MÚSICA', (0, 192, 416, 320), 78, x_ini=23, base=297, maxw=380)

def galeria(im):
    f, Gb = TT.fonte_lilas()
    TT.escreve(im, f, Gb, 'GALERIA DE CALCINHAS', (0, 0, 970, 130), 60, x_ini=15, base=105, maxw=930)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    prev = sys.argv[1] if len(sys.argv) > 1 else None
    m = abre('ui_music', 'music_004.tga'); mo = m.copy(); musica(m)
    g = abre('ui_gallery', 'gallery_001.tga'); go = g.copy(); galeria(g)
    if prev:
        def bgc(a):
            i = Image.fromarray(a); c = Image.new('RGBA', i.size, (60, 60, 90, 255)); c.alpha_composite(i); return c.convert('RGB')
        o = Image.new('RGB', (1000, 560)); o.paste(bgc(mo).crop((0, 192, 420, 320)), (0, 0)); o.paste(bgc(m).crop((0, 192, 420, 320)), (500, 0))
        o.paste(bgc(go).crop((0, 0, 1000, 130)), (0, 140)); o.paste(bgc(g).crop((0, 0, 1000, 130)), (0, 280)); o.save(os.path.join(prev, 'titulos.png'))
    np.save(os.path.join(R, 'saida', '_tmp_music_004.npy'), m); np.save(os.path.join(R, 'saida', '_tmp_gallery_001.npy'), g)
