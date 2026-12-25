"""Menu do jogo (ui_advmenu.txp / advmenu_001.tga): botões em 3 cores com a fonte dos botões (botoes.py).
MENU fica igual (mesma palavra em PT)."""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F)
import botoes as B, txp
ORIG = os.path.join(R, 'extraido/steam/_data/ui/ui_advmenu.txp'); SAI = os.path.join(R, 'saida/_data/ui/ui_advmenu.txp')
PT = ['VOLTAR', 'TÍTULO', 'OPÇÕES', 'HISTÓRICO', 'CARREGAR RÁPIDO', 'SALVAR RÁPIDO', 'CARREGAR', 'SALVAR']

def main(prev=None):
    _, o = txp.abre(ORIG); tx = {t['nome']: t for t in txp.texturas(o)}
    A = np.asarray(txp.imagem(o, tx['advmenu_001.tga']).convert('RGBA')).copy(); orig = A.copy()
    masks = [B.silhueta(orig, r)[0] for r in range(8)]
    for v in range(3):
        Fv = B.fonte(orig, v, masks)
        for r, pt in enumerate(PT):
            cel, W = B.palavra2(Fv, pt)
            A[B.CH * r:B.CH * r + B.CH, B.CW * v:B.CW * v + B.CW] = cel
    txp.troca(ORIG, SAI, {'advmenu_001.tga': Image.fromarray(A)})
    if prev:
        lado = np.concatenate([orig[:1152], A[:1152]], 1); Image.fromarray(lado).convert('RGB').resize((lado.shape[1] // 3, 1152 // 3)).save(os.path.join(prev, 'advmenu_lado.jpg'))
    print('ok:', SAI)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1] if len(sys.argv) > 1 else None)
