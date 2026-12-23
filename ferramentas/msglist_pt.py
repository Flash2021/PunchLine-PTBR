"""Traduz _data/save/msglist_us.bin (u32 n, n x u32 offset, textos UTF-8 terminados em 0).
Uso: msglist_pt.py   (lê extraido/steam, grava saida/_data/save/msglist_us.bin)"""
import os, struct, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PT = {
    'Wait a moment...': 'Aguarde um momento...',
    'No data.': 'Sem dados.',
    'Save OK?': 'Salvar?',
    'Delete OK?': 'Apagar?',
    'Load OK?': 'Carregar?',
    'Cancel?': 'Cancelar?',
    'Overwrite?': 'Sobrescrever?',
    'Progress...': 'Processando...',
    'Complete.': 'Concluído.',
    'Save failed.': 'Falha ao salvar.',
    'Delete failed.': 'Falha ao apagar.',
    'Load failed.': 'Falha ao carregar.',
}
d = open(os.path.join(RAIZ, 'extraido/steam/_data/save/msglist_us.bin'), 'rb').read()
n = struct.unpack_from('<I', d)[0]
offs = struct.unpack_from('<%dI' % n, d, 4)
txt = [d[o:d.index(b'\0', o)].decode('utf-8') for o in offs]
novo = [PT[t] for t in txt]
corpo = b''; pos = []
base = 4 + 4 * n
for t in novo:
    pos.append(base + len(corpo)); corpo += t.encode('utf-8') + b'\0'
out = struct.pack('<I', n) + struct.pack('<%dI' % n, *pos) + corpo
sai = os.path.join(RAIZ, 'saida/_data/save/msglist_us.bin')
os.makedirs(os.path.dirname(sai), exist_ok=True); open(sai, 'wb').write(out)
sys.stdout.reconfigure(encoding='utf-8')
print('\n'.join(f'{a} -> {b}' for a, b in zip(txt, novo))); print('ok:', len(out), 'bytes')
