"""Texturas TXP da MAGES (Punch Line).
Arquivo: 1 byte tipo (0x19) + tamanho 24 bits (se 0, tamanho em u32 a seguir) + LZ (l7c.L7C.dec).
Dentro, contêiner GLTP: cabecalho 32 bytes (magic, versao, n texturas, tam. cabecalho);
  n entradas de 32 bytes: offset do nome, tamanho dos dados, offset dos dados, formato, largura|altura<<16, mips.
  formato 7 = BGRA 8 bits, 6 = BGR 8 bits; linhas de baixo para cima.
Uso: txp.py exporta <arq.txp|pasta> <pasta png>
     txp.py troca <orig.txp> <saida.txp> <nome.tga>=<imagem.png> ...   (mesmo tamanho de imagem)"""
import os, sys, struct
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from l7c import L7C

BPP = {7: 4, 6: 3}

def abre(caminho):
    d = open(caminho, 'rb').read()
    tam, p = d[1] | d[2] << 8 | d[3] << 16, 4
    if tam == 0: tam, p = struct.unpack_from('<I', d, 4)[0], 8
    o = bytes(L7C.dec(d[p:], tam)); assert len(o) == tam
    return d[0], bytearray(o)

def texturas(o):
    n = struct.unpack_from('<I', o, 8)[0]; out = []
    for i in range(n):
        no, sz, off, fmt, wh, mips = struct.unpack_from('<6I', o, 32 + i * 32)
        nome = bytes(o[no:no + 64]).split(b'\0')[0].decode('ascii', 'replace')
        out.append(dict(nome=nome, sz=sz, off=off, fmt=fmt, w=wh & 0xFFFF, h=wh >> 16))
    return out

def imagem(o, t):
    b = BPP[t['fmt']]; a = np.frombuffer(bytes(o[t['off']:t['off'] + t['w'] * t['h'] * b]), np.uint8)
    a = a.reshape(t['h'], t['w'], b)[::-1]
    a = a[..., [2, 1, 0, 3]] if b == 4 else a[..., [2, 1, 0]]
    return Image.fromarray(a, 'RGBA' if b == 4 else 'RGB')

def poe(o, t, img):
    b = BPP[t['fmt']]; img = img.convert('RGBA' if b == 4 else 'RGB')
    assert img.size == (t['w'], t['h']), f"{t['nome']}: tamanho {img.size} != {(t['w'], t['h'])}"
    a = np.asarray(img)[::-1]; a = a[..., [2, 1, 0, 3]] if b == 4 else a[..., [2, 1, 0]]
    o[t['off']:t['off'] + t['w'] * t['h'] * b] = a.tobytes()

def _literais(out, o, i, k):
    MAX = 0x7FFF + 0xBF                  # 1o byte do tamanho < 0x80 (>= 0x80 é o formato curto)
    while k > 0:
        c = min(MAX, k)
        if c == 0xBF: c = 0xBE           # 00 00 00 seria o fim
        if c > 0xBF: v = c - 0xBF; out += bytes([0, v >> 8, v & 255])
        elif c >= 0x40: out += bytes([0, c + 0x40])
        else: out += bytes([c])
        out += o[i:i + c]; i += c; k -= c

def comprime(o, dists=(1, 2, 3, 4, 6, 8)):
    """LZ da MAGES (o mesmo que l7c.L7C.dec lê): só cópias longas 0xC0 (L 4..131, D 1..32768) + literais.
    Procura cópias só nas distâncias dadas (bytes repetidos, pixel anterior, linha de cima) — rápido com numpy."""
    a = np.frombuffer(bytes(o), np.uint8); n = len(a); out = bytearray()
    ds = sorted({d for d in dists if 0 < d <= 32768})
    BL = 1 << 22; i = 0; lit0 = 0
    while i < n:
        b0 = i; b1 = min(n, b0 + BL); e1 = min(n, b1 + 132)
        best = np.zeros(b1 - b0, np.int16); bd = np.zeros(b1 - b0, np.int32)
        for d in ds:
            if d >= e1: continue
            lo = max(b0, d); seg = a[lo:e1] == a[lo - d:e1 - d]          # seg[j]: a[lo+j] == a[lo+j-d]
            r = np.zeros(len(seg) + 1, np.int32)
            # comprimento da sequência de acertos a partir de cada posição (limitado a 131): soma de janelas
            run = np.zeros(len(seg), np.int16); cur = seg.astype(np.int16)
            alive = seg.copy(); k = 1
            run += alive
            while k < 131 and alive.any():
                nxt = np.zeros_like(alive); nxt[:-k] = seg[k:]; alive &= nxt; run += alive; k += 1
            rr = run[:b1 - lo] if lo < b1 else run[:0]
            off = lo - b0; sl = slice(off, off + len(rr)); m = rr > best[sl]
            best[sl][m] = rr[m]; bd[sl][m] = d
        cand = np.flatnonzero(best >= 4)
        j = i - b0
        while True:
            q = np.searchsorted(cand, j)
            if q >= len(cand): break
            j = int(cand[q]); L = int(best[j]); D = int(bd[j]); pos = b0 + j
            if pos - lit0 > 0: _literais(out, o, lit0, pos - lit0)
            L = min(L, n - pos); v = L - 4; w = D - 1
            out += bytes([0xC0 | v >> 1, (v & 1) << 7 | w >> 8, w & 255])
            j += L; lit0 = b0 + j
        i = max(b1, lit0)
    if n - lit0 > 0: _literais(out, o, lit0, n - lit0)
    return out

def grava(caminho, tipo, o, dists=None):
    out = bytearray([tipo]); n = len(o)
    out += bytes([n & 255, n >> 8 & 255, n >> 16 & 255]) if n < 1 << 24 else b'\0\0\0' + struct.pack('<I', n)
    if dists is None:
        try: dists = (1, 2, 3, 4, 6, 8) + tuple(t['w'] * BPP.get(t['fmt'], 4) for t in texturas(o))
        except Exception: dists = (1, 2, 3, 4, 6, 8)
    out += comprime(o, dists) + b'\0\0\0'
    open(caminho, 'wb').write(out)

def troca(orig, saida, imgs):
    """imgs: {nome.tga: PIL.Image} (mesmo tamanho); grava o .txp novo"""
    tipo, o = abre(orig); ts = {t['nome']: t for t in texturas(o)}
    for nome, im in imgs.items(): poe(o, ts[nome], im)
    grava(saida, tipo, o)
    t2, o2 = abre(saida); assert o2 == o, 'releitura diferente'

if __name__ == '__main__':
    if sys.argv[1] == 'exporta':
        src, dst = sys.argv[2], sys.argv[3]; os.makedirs(dst, exist_ok=True)
        fs = [os.path.join(src, f) for f in sorted(os.listdir(src)) if f.endswith('.txp')] if os.path.isdir(src) else [src]
        for f in fs:
            try:
                _, o = abre(f)
                for t in texturas(o):
                    if t['fmt'] not in BPP: print('formato?', f, t); continue
                    nm = os.path.basename(f)[:-4] + '__' + os.path.basename(t['nome'].replace('\\', '/'))[:-4] + '.png'
                    imagem(o, t).save(os.path.join(dst, nm))
            except Exception as e: print('falhou', f, e)
    elif sys.argv[1] == 'troca':
        tipo, o = abre(sys.argv[2]); ts = {t['nome']: t for t in texturas(o)}
        for par in sys.argv[4:]:
            nome, png = par.split('=', 1); poe(o, ts[nome], Image.open(png))
        grava(sys.argv[3], tipo, o)
