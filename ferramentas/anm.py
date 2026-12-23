"""Leitor dos layouts de UI (IANM; big ou little-endian conforme o byte 4) do Punch Line.
Cada peça (sprite) é um registro de 32 bytes:
  8 x int16  vértices  x0 x0 x1 x1  y0 y1 y0 y1   (centro = 0)
  4 x int16  UV em pixels  u0 v0 u1 v1
  u32 índice da textura (na tabela de nomes .tga)   u32 0xFFFFFFFF
Uso: anm.py lista <arq.anm>            -> peças únicas por textura
     anm.py desenha <arq.anm> <pasta png> <saida> -> retângulos sobre as texturas"""
import sys, struct, re, os, collections

def texturas(d):
    return [m.group().decode() for m in re.finditer(rb'[\w\-]+\.tga', d)]

def pecas(d):
    """devolve lista de (offset, tex, (u0,v0,u1,v1), (x0,x1,y0,y1))"""
    out = []; E = '>' if d[4] == 1 else '<'     # byte 4 = 1: big-endian (ui_title); 0: little-endian
    for o in range(0, len(d) - 31, 2):
        if d[o + 28:o + 32] != b'\xff\xff\xff\xff': continue
        v = struct.unpack_from(E + '8h4hI', d, o)
        x0, x0b, x1, x1b, y0, y1, y0b, y1b = v[:8]; u0, v0, u1, v1 = v[8:12]; t = v[12]
        if x0 != x0b or x1 != x1b or y0 != y0b or y1 != y1b: continue
        if not (0 <= u0 < u1 and 0 <= v0 < v1 and t < 64): continue
        out.append((o, t, (u0, v0, u1, v1), (x0, x1, y0, y1)))
    return out

if __name__ == '__main__':
    d = open(sys.argv[2], 'rb').read(); tx = texturas(d); ps = pecas(d)
    uni = collections.OrderedDict()
    for o, t, uv, xy in ps: uni.setdefault((t, uv), []).append((o, xy))
    if sys.argv[1] == 'lista':
        for (t, uv), l in uni.items():
            print(tx[t] if t < len(tx) else t, uv, 'w=%d h=%d' % (uv[2] - uv[0], uv[3] - uv[1]), 'usos=%d' % len(l),
                  'tam=%s' % sorted({(xy[1] - xy[0], xy[3] - xy[2]) for _, xy in l}))
    elif sys.argv[1] == 'desenha':
        from PIL import Image, ImageDraw
        src, dst = sys.argv[3], sys.argv[4]; os.makedirs(dst, exist_ok=True)
        base = os.path.basename(sys.argv[2])[:-4]
        for ti, nome in enumerate(tx):
            p = os.path.join(src, f'{base}__{nome[:-4]}.png')
            if not os.path.exists(p): continue
            im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (60, 60, 90, 255)); bg.alpha_composite(im)
            dr = ImageDraw.Draw(bg)
            for i, ((t, uv), l) in enumerate(uni.items()):
                if t != ti: continue
                dr.rectangle(uv, outline=(255, 0, 0, 255), width=2); dr.text((uv[0] + 3, uv[1] + 2), str(i), fill=(255, 255, 0, 255))
            bg.convert('RGB').save(os.path.join(dst, f'{base}__{nome[:-4]}.jpg'), quality=85)

def pecas2(d):
    """como pecas(), mas aceita peças com cor/alfa (último u32 = RGBA, não só 0xFFFFFFFF) e bits altos no índice
    de textura; vértices podem não ser alinhados (rotação). Devolve (offset, tex, uv, vértices8, alfa)."""
    out = []; E = '>' if d[4] == 1 else '<'
    for o in range(0, len(d) - 31, 2):
        v = struct.unpack_from(E + '8h4hII', d, o)
        u0, v0, u1, v1 = v[8:12]; t = v[12] & 0xFFFF; cor = v[13]
        if not (0 <= u0 < u1 <= 4096 and 0 <= v0 < v1 <= 4096 and t < 64): continue
        if (cor >> 8) != 0xFFFFFF and (cor & 0xFFFFFF) != 0xFFFFFF: continue
        if (v[12] & 0xFFFF0000) not in (0, 0xC5000000, 0x0000C500) and v[12] >> 16 != 0: continue
        out.append((o, t, (u0, v0, u1, v1), v[:8], cor))
    return out
