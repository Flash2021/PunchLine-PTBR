"""Aplica traducao\\*.tsv (indice<TAB>texto PT, \\n = quebra) nos .lua originais da Steam.
Troca so o campo 17 (texto) de cada registro de g_MsgData; o resto do arquivo fica byte a byte igual.
Saida: saida\\_data\\script\\<arquivo>.lua"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__)); from l7c import L7C
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO = r'C:\Program Files (x86)\Steam\steamapps\common\PunchLine\app\data.l7c'
TOK = re.compile(r'"((?:[^"\\]|\\.)*)"|(-?\d+(?:\.\d+)?)|([{}])', re.S)

def campos_texto(txt):
    """posicoes (inicio, fim) do conteudo do campo 17 de cada registro de g_MsgData"""
    m = re.search(r'g_MsgData\s*=\s*\{', txt); out = []
    if not m: return out
    prof = 0; k = None; pos = None
    for t in TOK.finditer(txt, txt.index('{', m.start())):
        s, n, c = t.groups()
        if c == '{':
            prof += 1
            if prof == 2: k = 0; pos = None
        elif c == '}':
            if prof == 2: out.append(pos)
            prof -= 1
            if prof == 0: break
        elif prof == 2:
            if k == 17: pos = t.span(1)
            k += 1
    return out

def esc(s):
    s = s.replace('\\n', '\n')
    assert '\\' not in s, 'barra invertida no texto: ' + s
    return s.replace('"', '\\"').replace('\n', '\\n')

def aplica(a, nome, trad):
    orig = open(os.path.join(P, 'extraido', 'steam', '_data', 'script', nome), 'rb').read(); txt = orig.decode('utf-8')   # sempre do original
    pos = campos_texto(txt); novo = []; ult = 0
    for i, (ini, fim) in sorted((i, pos[i]) for i in trad):
        novo += [txt[ult:ini], esc(trad[i])]; ult = fim
    novo.append(txt[ult:]); res = ''.join(novo)
    assert len(campos_texto(res)) == len(pos)
    return res.encode('utf-8')

if __name__ == '__main__':
    a = L7C(JOGO); dst = os.path.join(P, 'saida', '_data', 'script'); os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(os.path.join(P, 'traducao', 'cenas'))):
        if not f.endswith('.tsv'): continue
        trad = {}
        for l in open(os.path.join(P, 'traducao', 'cenas', f), encoding='utf-8'):
            if l.strip(): i, t = l.rstrip('\n').split('\t', 1); trad[int(i)] = t
        nome = f[:-4] + '.lua'; d = aplica(a, nome, trad)
        open(os.path.join(dst, nome), 'wb').write(d); print(nome, len(trad), 'falas,', len(d), 'bytes')
