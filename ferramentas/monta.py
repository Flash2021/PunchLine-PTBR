"""Junta traducao\\pt\\lote_*.tsv (ID<TAB>PT) com traducao\\fila.json, valida e quebra as linhas.
Saida: traducao\\cenas\\<arquivo>.tsv (indice<TAB>PT), que ferramentas\\aplica.py grava nos .lua.
Uso: monta.py            -> monta tudo e mostra os avisos
     monta.py --so-valida"""
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(__file__)); from fonte import Fonte
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = Fonte(os.path.join(P, 'saida', '_data', 'font', 'NewCezanneProN_DB.f7c'))
LIM = 1440; NL = '\\n'

def px(s): return sum(0 if c in '●※' else (F.rec(ord(c)) or {'adv': 30})['adv'] for c in s)
def tem(c): return c in '●※' or F.rec(ord(c)) is not None   # ● e ※ sao marcas do jogo (nao vao para a tela)

def quebra(t):
    """quebra automatica (guloso) em ate 2 linhas; respeita \\n escritos a mao"""
    if NL in t or px(t) <= LIM: return t
    ind = ''   # o ※ não aparece na tela (só pinta de amarelo): 2ª linha sem recuo
    pal = t.split(' '); lin = ''
    for k, w in enumerate(pal):
        cand = (lin + ' ' + w) if lin else w
        if px(cand) > LIM and lin: return lin + NL + ind + ' '.join(pal[k:])
        lin = cand
    return t

PTPT = re.compile(r"\b(tu|teu|tua|teus|tuas|contigo|vós|vosso|vossa)\b|\b\w+(?:-(?:me|te|lhe|lhes|nos|vos|o|a|os|as|se|l[ao]s?|n[ao]s?))\b(?!-)", re.I)
OK_HIFEN = re.compile(r"-(san|kun|chan|sama|sensei|senpai|dono|tan|cchi|nee|nii)\b|\b(guarda-chuva|bem-vindo|bem-vinda|bem-vindos|super-|ex-|anti-|pós-|pré-|vice-|meio-|mal-|recém-|além-|aquém-|sem-|porta-|beija-flor|quinta-feira|segunda-feira|terça-feira|quarta-feira|sexta-feira|arco-íris|cachorro-quente|tchau-tchau)", re.I)

def valida(u, pt):
    av = []; jp, en = u['jp'], u['en']
    if not pt.strip(): av.append('vazio')
    for c in set(pt.replace(NL, '')):
        if not tem(c): av.append(f'letra sem fonte: {c!r}')
    if pt.count('＠') != en.count('＠'): av.append('qtde de ＠ diferente do original')
    if jp.startswith('●') != pt.startswith('●'): av.append('● diferente do original')
    if any(c in pt for c in '｛｝；「」'): av.append('sobra de furigana/「」')
    for m in PTPT.finditer(pt):
        g = m.group(); pre, _, suf = g.partition('-')
        if re.fullmatch(r'(\w+)-\1', g, re.I) or pre.lower().startswith(suf.lower()[:1]) and len(pre) <= 2: continue   # gagueira: O-O, N-Não
        if not OK_HIFEN.search(pt[max(0, m.start() - 1):m.end() + 1]): av.append(f'possivel PT-PT: {g}')
    linhas = pt.split(NL)
    if len(linhas) > 2: av.append(f'{len(linhas)} linhas')
    for s in linhas:
        if px(s) > LIM + 20: av.append(f'linha larga ({px(s)} px): {s[:40]}...')
    return av

if __name__ == '__main__':
    fila = json.load(open(os.path.join(P, 'traducao', 'fila.json'), encoding='utf-8')); por_id = {u['id']: u for u in fila}
    pt = {}
    for p in sorted(glob.glob(os.path.join(P, 'traducao', 'pt', 'lote_*.tsv'))):
        for n, l in enumerate(open(p, encoding='utf-8').read().splitlines(), 1):
            if not l.strip(): continue
            i, t = l.split('\t', 1); i = int(i)
            if i in pt: print(f'ID repetido {i} em {os.path.basename(p)}:{n}')
            pt[i] = t
    avisos = 0; cenas = collections.defaultdict(dict)
    for i, t in sorted(pt.items()):
        u = por_id[i]; t = quebra(t.strip())
        av = valida(u, t)
        for a in av: print(f'[{i}] {a} | {t[:70]}'); avisos += 1
        for arq, idx in u['onde']: cenas[arq][idx] = t
    # respostas curtas repetidas (ああ, うん...) que pedem traducao diferente em cada cena: arquivo<TAB>indice<TAB>PT
    aj = os.path.join(P, 'traducao', 'ajustes_cena.tsv')
    if os.path.exists(aj):
        for l in open(aj, encoding='utf-8'):
            if l.strip(): arq, idx, t = l.rstrip('\n').split('\t', 2); assert int(idx) in cenas[arq], l; cenas[arq][int(idx)] = quebra(t)
    feitas = sum(len(por_id[i]['onde']) for i in pt)
    print(f'{len(pt)}/{len(fila)} unidades ({100 * len(pt) / len(fila):.1f}%), {feitas} falas, {avisos} avisos')
    if '--so-valida' in sys.argv: sys.exit()
    d = os.path.join(P, 'traducao', 'cenas'); os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, '*.tsv')): os.remove(f)
    for arq, m in cenas.items():
        with open(os.path.join(d, arq[:-4] + '.tsv'), 'w', encoding='utf-8', newline='\n') as o:
            for idx in sorted(m): o.write(f'{idx}\t{m[idx]}\n')
    print(len(cenas), 'cenas gravadas em traducao\\cenas')
