"""Gera os CSVs de texto em PT (saida/_data/param) a partir de traducao/csv.

- text_*.txt / text.txt: um texto por linha, na ordem das linhas de dados do CSV.
- text_chapter.tsv: <id inicial>\t<paragrafo>; quebrado em ate 7 linhas (largura do EN).
Troca ',' por '，' (o CSV do jogo nao tem aspas) e confere letras da fonte e largura.
"""
import os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(P, 'ferramentas'))
from fonte import Fonte

F = Fonte(os.path.join(P, 'saida', '_data', 'font', 'NewCezanneProN_DB.f7c'))
def px(s): return sum((F.rec(ord(c)) or {'adv': 30})['adv'] for c in s)
ORIG = os.path.join(P, 'extraido', 'steam', '_data', 'param')
OUT = os.path.join(P, 'saida', '_data', 'param')
TR = os.path.join(P, 'traducao', 'csv')
COL = {'text': 1, 'text_name': 1, 'text_notice': 1, 'text_room': 1, 'text_result': 5, 'text_chapter': 1}
avisos = 0

def aviso(m):
    global avisos; avisos += 1; print('AVISO', m)

def limpa(t):
    t = re.sub(r', ?', '，', t)
    for c in t:
        if F.rec(ord(c)) is None: aviso(f'letra sem fonte {c!r}: {t}')
    return t

def le(nome):
    linhas = open(os.path.join(ORIG, nome + '.csv'), encoding='utf-8', newline='').read().split('\r\n')
    fim = linhas[-1] == ''
    if fim: linhas = linhas[:-1]
    return linhas[:2], [l.split(',') for l in linhas[2:]], fim

def grava(nome, cab, rows, fim):
    os.makedirs(OUT, exist_ok=True)
    txt = '\r\n'.join(cab + [','.join(r) for r in rows]) + ('\r\n' if fim else '')
    open(os.path.join(OUT, nome + '.csv'), 'w', encoding='utf-8', newline='').write(txt)

def quebra(t, lim):
    out, cur = [], ''
    for w in t.split(' '):
        tent = (cur + ' ' + w) if cur else w
        if px(tent) <= lim: cur = tent
        else: out.append(cur + ' '); cur = w   # o EN deixa espaco no fim da linha
    out.append(cur)
    return out

for nome in ['text', 'text_name', 'text_notice', 'text_room', 'text_result']:
    cab, rows, fim = le(nome)
    pt = open(os.path.join(TR, nome + '.txt'), encoding='utf-8').read().split('\n')
    if pt and pt[-1] == '': pt = pt[:-1]
    if len(pt) != len(rows): aviso(f'{nome}: {len(pt)} textos para {len(rows)} linhas'); continue
    c = COL[nome]; lim = max(px(r[c]) for r in rows)
    for r, t in zip(rows, pt):
        t = limpa(t)
        if px(t) > lim * 1.1: aviso(f'{nome} largo ({px(t)} > EN {lim}): {t}')
        r[c] = t
    grava(nome, cab, rows, fim)
    print(f'{nome}: {len(rows)} linhas (maior EN {lim} px, maior PT {max(px(r[c]) for r in rows)} px)')

cab, rows, fim = le('text_chapter')
LIM = max(px(r[1]) for r in rows)
pags = 0
for l in open(os.path.join(TR, 'text_chapter.tsv'), encoding='utf-8').read().splitlines():
    s, t = l.split('\t'); s = int(s)
    ls = quebra(limpa(t), LIM)
    if len(ls) > 7: aviso(f'capitulo {s}: {len(ls)} linhas (max 7): {t[:60]}'); continue
    ls += [''] * (7 - len(ls))
    for i, x in enumerate(ls): rows[s + i][1] = x
    pags += 1
grava('text_chapter', cab, rows, fim)
print(f'text_chapter: {pags} paginas (largura max {LIM} px)')
print(f'{avisos} avisos')
