"""recomprime todos os .txp de saida/ com o LZ de verdade (txp.comprime) e confere a releitura byte a byte"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import txp
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
antes = depois = 0
for p in sorted(glob.glob(os.path.join(R, 'saida/_data/**/*.txp'), recursive=True)):
    a = os.path.getsize(p); tipo, o = txp.abre(p); tmp = p + '.tmp'
    txp.grava(tmp, tipo, o); t2, o2 = txp.abre(tmp)
    assert t2 == tipo and o2 == o, 'releitura diferente: ' + p
    os.replace(tmp, p); b = os.path.getsize(p); antes += a; depois += b
    print(f'{os.path.relpath(p, R)}: {a / 1e6:.1f} -> {b / 1e6:.1f} MB', flush=True)
print(f'TOTAL {antes / 1e6:.0f} -> {depois / 1e6:.0f} MB')
