"""Leitor do arquivo L7CA (MAGES) usado por Punch Line (Steam data.l7c e Vita data_release.l7c).
Uso: l7c.py lista <arquivo.l7c>
     l7c.py extrai <arquivo.l7c> <pasta saida> [ext,ext...]   (padrao: lua,csv,bin)"""
import os, sys, struct, collections

class L7C:
    def __init__(self, caminho):
        self.f = open(caminho, 'rb')
        h = struct.unpack('<4s15I', self.f.read(64))
        assert h[0] == b'L7CA', 'nao e L7CA'
        self.cab = h
        toff, tsize, (nent, ndir, nfile, nchunk, strsz) = h[3], h[4], h[6:11]
        self.f.seek(toff); t = self.f.read(tsize); s = t[-strsz:]
        nm = lambda o: s[o + 1:o + 1 + s[o]].decode('utf-8')
        self.paths = {}
        for i in range(nent):
            e = struct.unpack_from('<iIIIQ', t, i * 24)
            if e[0] >= 0: self.paths[nm(e[2]) + '/' + nm(e[3])] = e[0]
        fb = nent * 24; cb = fb + nfile * 24
        self.arq = [struct.unpack_from('<6I', t, fb + i * 24) for i in range(nfile)]
        self.ch = [struct.unpack_from('<2I', t, cb + i * 8) for i in range(nchunk)]

    @staticmethod
    def dec(d, r=1 << 30, o=None):
        """LZ da MAGES (lido do Game.exe, 0x543f80). 00 = literal estendido; 00 00 00 = fim.
        o = saida anterior, quando a janela continua de um bloco para o outro."""
        o = bytearray() if o is None else o; base = len(o); i = 0
        while i < len(d) and len(o) - base < r:
            b = d[i]; i += 1
            if b < 0x40:
                if b == 0:
                    c = d[i]; i += 1
                    if c >= 0x80: b = c - 0x40
                    else:
                        c2 = d[i]; i += 1
                        if c == 0 and c2 == 0: break
                        b = (c << 8) + c2 + 0xBF
                o += d[i:i + b]; i += b; continue
            if b < 0x80: L = ((b >> 4) & 3) + 2; D = (b & 15) + 1
            elif b < 0xC0: L = ((b >> 2) & 15) + 3; D = ((b & 3) << 8 | d[i]) + 1; i += 1
            else: L = ((b & 0x3F) << 1 | d[i] >> 7) + 4; D = ((d[i] & 0x7F) << 8 | d[i + 1]) + 1; i += 2
            if D > len(o): raise ValueError(f'distancia invalida em {i}')
            for _ in range(L): o.append(o[-D])
        return o

    def le(self, p):
        c, r, c0, cn, off, crc = self.arq[self.paths[p]]
        self.f.seek(off)
        if cn == 0: return self.f.read(r)
        out = bytearray()
        for k in range(cn):
            sz = self.ch[c0 + k][0]; d = self.f.read(sz & 0x7FFFFFFF)
            if sz >> 31: out += self.dec(d, min(65536, r - len(out)))
            else: out += d
        if len(out) != r: raise ValueError(f'tamanho {len(out)} != {r}')
        return bytes(out)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = L7C(sys.argv[2])
    if sys.argv[1] == 'lista':
        print('cabecalho', a.cab); print(len(a.paths), 'arquivos')
        print(collections.Counter(p.rsplit('.', 1)[-1] for p in a.paths).most_common(30))
        print(collections.Counter('/'.join(p.split('/')[:3]) for p in a.paths if '/' in p).most_common(30))
    else:
        raiz = os.path.abspath(sys.argv[3]); exts = tuple('.' + e for e in (sys.argv[4] if len(sys.argv) > 4 else 'lua,csv,bin').split(','))
        ok = falha = 0
        for p in sorted(a.paths):
            if not p.endswith(exts): continue
            dst = os.path.abspath(os.path.join(raiz, p))
            if not dst.startswith(raiz + os.sep): print('caminho suspeito', p); continue
            try: d = a.le(p)
            except Exception as e: falha += 1; print('falhou', p, e); continue
            os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(d); ok += 1
        print('extraidos', ok, 'falhas', falha)
