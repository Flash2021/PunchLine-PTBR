"""Mostra o cabecalho de um pkg de PS Vita e da licenca .rif (so leitura)."""
import sys, struct, re
pkg, rif = sys.argv[1:3]
with open(pkg, 'rb') as f:
    h = f.read(0x400)
    print('magic', h[:4], 'rev/tipo', h[4:8].hex())
    meta_off, meta_cnt, meta_sz, itens = struct.unpack_from('>4I', h, 8)
    total, enc_off, enc_sz = struct.unpack_from('>3Q', h, 0x18)
    print('itens', itens, 'total', total, 'enc_off', hex(enc_off), 'enc_sz', enc_sz)
    print('content id', h[0x30:0x60].rstrip(b'\0').decode())
    print('ext magic', h[0xC0:0xC4], 'tipo de chave', h[0xE7] & 7)
    f.seek(meta_off); m = f.read(0x400); p = 0
    for _ in range(meta_cnt):
        t, s = struct.unpack_from('>2I', m, p); d = m[p + 8:p + 8 + s]; p += 8 + s
        print('  meta', hex(t), s, d[:16].hex())
        if t == 0xE:
            sfo_off, sfo_sz = struct.unpack_from('>2I', d)
            f.seek(sfo_off); sfo = f.read(sfo_sz)
            print('  SFO:', [x.decode('utf-8', 'replace') for x in re.split(rb'\0+', sfo[0x14:]) if len(x) > 3])
    f.seek(0, 2); print('tamanho real', f.tell())
r = open(rif, 'rb').read()
print('rif', len(r), 'content id', r[0x10:0x40].rstrip(b'\0').decode('ascii', 'replace'))
