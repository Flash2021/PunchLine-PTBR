"""Grava arquivos novos no data.l7c sem tocar nos dados originais: acrescenta os arquivos e uma tabela nova
no fim e atualiza o cabecalho (64 bytes). Desfazer = restaurar o cabecalho e cortar o arquivo no tamanho original.
Uso: grava_l7c.py aplica <data.l7c> <pasta com _data\\...>
     grava_l7c.py desfaz <data.l7c>
O estado original fica em <data.l7c>.ptbr_original (cabecalho + tamanho), criado na primeira vez."""
import os, sys, struct, zlib
sys.path.insert(0, os.path.dirname(__file__)); from l7c import L7C

def le_estado(arq):
    b = arq + '.ptbr_original'
    if not os.path.exists(b):
        with open(arq, 'rb') as f: cab = f.read(64)
        assert cab[:4] == b'L7CA'
        assert struct.unpack_from('<I', cab, 8)[0] == os.path.getsize(arq), 'tamanho != cabecalho: pacote ja mexido?'
        open(b, 'wb').write(cab + struct.pack('<Q', os.path.getsize(arq)))
    d = open(b, 'rb').read(); return d[:64], struct.unpack('<Q', d[64:72])[0]

def desfaz(arq):
    cab, tam = le_estado(arq)
    with open(arq, 'r+b') as f: f.seek(0); f.write(cab); f.truncate(tam)

def aplica(arq, pasta):
    # confere tudo ANTES de mexer no jogo: arquivos conhecidos e pacote final abaixo de 2 GiB (o jogo lê offsets com sinal)
    lista = []
    for raiz, _, fs in os.walk(pasta):
        for n in fs:
            if n.endswith('.pkl') or n.endswith('.tmp'): continue
            lista.append(os.path.join(raiz, n))
    import struct as _s
    orig = os.path.join(os.path.dirname(arq), os.path.basename(arq) + '.ptbr_original')
    tam0 = _s.unpack('<4s15I', open(orig, 'rb').read()[:64])[2] if os.path.exists(orig) else os.path.getsize(arq)
    extra = sum(os.path.getsize(f) + 0x800 for f in lista) + 2_000_000
    if tam0 + extra >= 2 ** 31: raise SystemExit(f'pacote ficaria com {(tam0 + extra) / 2**30:.2f} GiB (limite 2 GiB): comprima os arquivos')
    a0 = L7C(arq); nomes = set(a0.paths); a0.f.close()
    for f in lista:
        p = os.path.relpath(f, pasta).replace('\\', '/')
        if p not in nomes: raise SystemExit('nao existe no pacote: ' + p + ' (nada foi mexido no jogo)')
    desfaz(arq)                                    # sempre parte do original
    a = L7C(arq); h = list(a.cab)
    toff, tsize, nent, ndir, nfile, nchunk, strsz = h[3], h[4], *h[6:11]
    a.f.seek(toff); t = a.f.read(tsize); a.f.close()
    ent = t[:nent * 24]; arq_r = [list(r) for r in a.arq]; ch = [list(c) for c in a.ch]; strs = t[-strsz:]
    novos = []
    for raiz, _, fs in os.walk(pasta):
        for n in fs:
            p = os.path.relpath(os.path.join(raiz, n), pasta).replace('\\', '/')
            if n.endswith('.pkl') or n.endswith('.tmp'): continue   # caches das ferramentas, não são do jogo
            if p not in a.paths: raise SystemExit('nao existe no pacote: ' + p)
            novos.append((p, open(os.path.join(raiz, n), 'rb').read()))
    with open(arq, 'r+b') as f:
        f.seek(0, 2); fim = f.tell()
        for p, d in sorted(novos):
            fim = (fim + 0x7FF) & ~0x7FF; f.seek(fim); f.write(d)
            c0 = len(ch)
            for k in range(0, len(d), 65536): ch.append([min(65536, len(d) - k), k])   # blocos sem compressao
            arq_r[a.paths[p]] = [len(d), len(d), c0, len(ch) - c0, fim, zlib.crc32(d)]
            fim += len(d); print(' gravado', p, len(d))
        nt = ent + b''.join(struct.pack('<6I', *r) for r in arq_r) + b''.join(struct.pack('<2I', *c) for c in ch) + strs
        f.seek(fim); f.write(nt); f.truncate()
        h[2] = fim + len(nt); h[3] = fim; h[4] = len(nt); h[9] = len(ch)
        f.seek(0); f.write(struct.pack('<4s15I', *h))
    b = L7C(arq)                                   # confere lendo de volta
    for p, d in novos: assert b.le(p) == d, p
    print('ok:', len(novos), 'arquivos; pacote', h[2], 'bytes')

if __name__ == '__main__':
    if sys.argv[1] == 'desfaz': desfaz(sys.argv[2]); print('pacote restaurado')
    else: aplica(sys.argv[2], sys.argv[3])
