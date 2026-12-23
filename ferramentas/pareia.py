"""Cruza os textos JP (Vita) e EN (Steam): g_MsgData dos .lua, outras strings dos .lua e os .csv de texto.
Saida: dados/falas.tsv, dados/csv.tsv e relatorio na tela."""
import os, re, sys, json, collections
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP, EN = (os.path.join(P, 'extraido', x, '_data') for x in ('jp', 'steam'))
os.makedirs(os.path.join(P, 'dados'), exist_ok=True)
TOK = re.compile(r'"((?:[^"\\]|\\.)*)"|(-?\d+(?:\.\d+)?)|([{}])', re.S)
def le(p): return open(p, encoding='utf-8-sig', errors='replace', newline='').read()
def regs(txt):
    """registros de g_MsgData: lista de listas de campos (texto = str, numero = int/float)"""
    d = re.search(r'g_MsgData\s*=\s*\{', txt)
    if not d: return [], txt
    i = d.start()
    i = txt.index('{', i); prof = 0; out = []; atual = None; fim = len(txt)
    for m in TOK.finditer(txt, i):
        s, n, c = m.groups()
        if c == '{':
            prof += 1
            if prof == 2: atual = []
        elif c == '}':
            if prof == 2: out.append(atual)
            prof -= 1
            if prof == 0: fim = m.end(); break
        elif atual is not None: atual.append(s if s is not None else float(n))
    return out, txt[:i] + txt[fim:]
jpch = re.compile('[぀-ヿ一-鿿]')
sa, sb = (set(os.listdir(os.path.join(d, 'script'))) for d in (JP, EN))
print('scripts JP', len(sa), 'EN', len(sb), 'comuns', len(sa & sb)); print(' so JP', sorted(sa - sb)[:20]); print(' so EN', sorted(sb - sa)[:30])
cont = collections.Counter(); linhas = []; difs = []; resto = collections.Counter(); formatos = collections.Counter()
for f in sorted(sa & sb):
    a, ra = regs(le(os.path.join(JP, 'script', f))); b, rb = regs(le(os.path.join(EN, 'script', f)))
    if a or b: cont['scripts com falas'] += 1
    cont['jp'] += len(a); cont['en'] += len(b)
    for r in a + b: formatos[len(r)] += 1
    if len(a) != len(b): difs.append((f, len(a), len(b)))
    for i, r in enumerate(b):
        j = a[i]                                    # mesma quantidade e mesma ordem nas duas versoes (conferido)
        assert len(j) == len(r)
        if len(r) < 19: cont['registro vazio de 18 campos'] += 1; continue
        cont['pares'] += 1; cont['mesma voz' if j[16] == r[16] else 'voz diferente'] += 1
        if j[:16] + j[19:] != r[:16] + r[19:]: cont['encenacao diferente'] += 1
        if j[18] or r[18]: cont['campo 19 usado'] += 1
        quem = {1: r[0], 2: r[5], 3: r[10]}.get(int(r[15]), '#%d' % r[15])
        linhas.append((f, i, r[16], j[17], r[17], quem))
    if ra != rb:
        cont['codigo fora das falas diferente'] += 1
    for s in re.findall(r'"((?:[^"\\]|\\.)*)"', rb):
        resto[s] += 1
print(dict(cont)); print('campos por registro', formatos); print('contagem diferente', len(difs), difs[:20])
com = [l for l in linhas if l[4].strip()]; print('falas EN com texto', len(com), '| com JP', sum(bool(l[3].strip()) for l in com), '| textos JP unicos', len({l[3] for l in com}), '| caracteres JP', sum(len(l[3]) for l in com), '| com voz', sum(1 for l in com if l[2]))
with open(os.path.join(P, 'dados', 'falas.tsv'), 'w', encoding='utf-8', newline='\n') as o:
    o.write('arquivo\tindice\tvoz\tquem\tjp\ten\n')
    for f, i, v, j, e, q in linhas: o.write('\t'.join([f, str(i), str(int(v)), q, j.replace('\n', '\\n'), e.replace('\n', '\\n')]) + '\n')
n = 0
with open(os.path.join(P, 'dados', 'csv.tsv'), 'w', encoding='utf-8', newline='\n') as o:
    for d, _, fs in os.walk(os.path.join(EN, 'param')):
        for f in sorted(fs):
            if not f.startswith('text') : continue
            x = le(os.path.join(d, f)).splitlines(); q = os.path.join(JP, 'param', os.path.relpath(os.path.join(d, f), os.path.join(EN, 'param')))
            y = le(q).splitlines() if os.path.exists(q) else []
            print(' csv', f, 'EN', len(x), 'JP', len(y)); ym = {l.split(',')[0]: l for l in y}
            for l in x: o.write(f + '\t' + ym.get(l.split(',')[0], '') + '\t' + l + '\n'); n += 1
print('linhas csv', n)
print('quem', collections.Counter(l[5] for l in linhas).most_common(40))
for l in linhas[300:308]: print(l)
print('strings fora das falas:', len(resto), [k for k, _ in resto.most_common(25)])
