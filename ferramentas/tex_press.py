"""PRESS ANY BUTTON (title_001) -> APERTE UM BOTÃO, com as letras creme originais; M vem da silhueta dos botões."""
import os, sys
import numpy as np
F = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, F)
import cabecalho as C, titulos_tela as TT

BOX = (1700, 1190, 2462, 1262)
creme = lambda A: (A[..., 3] > 200) & (A[..., 0].astype(int) > 230) & (A[..., 2].astype(int) < 235) & (A[..., 1].astype(int) > 200)

def aplica(im, orig):
    f = C.Fonte(); f.amostra(orig, BOX, 'PRESS ANY BUTTON', corpo=creme); f.tabela(); f.sombra()
    _, Gb = TT.fonte_lilas()
    H = f.H(); x0, y0, x1, y1 = BOX
    return TT.escreve(im, f, Gb, 'APERTE UM BOTÃO', BOX, H, gap=2, esp=24, alinha='centro', base=1245, maxw=x1 - x0 - 30)

if __name__ == '__main__':
    import txp; from PIL import Image
    R = os.path.dirname(F); _, o = txp.abre(os.path.join(R, 'extraido/steam/_data/ui/ui_title.txp')); tx = {t['nome']: t for t in txp.texturas(o)}
    im = np.asarray(txp.imagem(o, tx['title_001.tga']).convert('RGBA')).copy(); orig = im.copy(); print('largura', aplica(im, orig))
    out = Image.new('RGB', (800, 200))
    for k, a in enumerate((orig, im)):
        b = Image.new('RGBA', (3072, 1488), (60, 60, 90, 255)); b.alpha_composite(Image.fromarray(a)); out.paste(b.crop((1680, 1180, 2480, 1280)).convert('RGB'), (0, 100 * k))
    out.save(os.path.join(sys.argv[1], 'press.png'))
