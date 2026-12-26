"""Grava as imagens traduzidas (texturas/pt/<pasta>/<arquivo>__<textura>.png) nos .txp originais
(extraido/steam/_data/<pasta>/<arquivo>.txp, ver copia_originais.py) -> saida/_data/<pasta>/<arquivo>.txp.
Uso: python ferramentas/imagens.py [pasta dos png]   (padrão: texturas/pt)"""
import os, sys, glob
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import txp
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(P, 'texturas', 'pt')
grupos = {}
for f in sorted(glob.glob(os.path.join(D, '*', '*.png'))):
    pasta = os.path.basename(os.path.dirname(f)); arq, tex = os.path.basename(f)[:-4].split('__', 1)
    grupos.setdefault((pasta, arq), {})[tex + '.tga'] = f
n = 0
for (pasta, arq), imgs in sorted(grupos.items()):
    o = os.path.join(P, 'extraido', 'steam', '_data', pasta, arq + '.txp'); s = os.path.join(P, 'saida', '_data', pasta, arq + '.txp')
    os.makedirs(os.path.dirname(s), exist_ok=True)
    tipo, orig = txp.abre(o); nomes = {t['nome'] for t in txp.texturas(orig)}
    usa = {k: Image.open(v) for k, v in imgs.items() if k in nomes}
    faltam = set(imgs) - set(usa)
    assert not faltam, (arq, faltam)
    txp.troca(o, s, usa); n += 1
print('ok', n, 'arquivos .txp')
