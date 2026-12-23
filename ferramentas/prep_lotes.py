"""Monta a fila de traducao das falas (g_MsgData) a partir de dados\\falas.tsv.
Unidade = (texto JP, personagem): a mesma frase dita pelo mesmo personagem e traduzida uma vez so.
Saida: traducao\\fila.json (unidades em ordem de historia + onde aparecem) e traducao\\lotes\\lote_NNN.txt
(ID<TAB>falante<TAB>JP<TAB>EN de referencia). As traducoes vao em traducao\\pt\\lote_NNN.tsv (ID<TAB>PT)."""
import os, sys, json, csv, collections
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAM = 200

def nomes():
    out = {}
    for lado in ('jp', 'steam'):
        p = os.path.join(P, 'extraido', lado, '_data', 'param', 'text_name.csv')
        for r in list(csv.reader(open(p, encoding='utf-8-sig')))[2:]:
            if r and r[0].isdigit(): out.setdefault(int(r[0]), {})[lado] = r[1]
    return out

if __name__ == '__main__':
    N = nomes(); ordem = []; uni = {}
    for l in open(os.path.join(P, 'dados', 'falas.tsv'), encoding='utf-8').read().splitlines()[1:]:
        arq, idx, voz, quem, jp, en = l.split('\t')
        if not en.strip(): continue
        ch = int(voz) // 10000
        nome = N.get(ch, {}).get('jp') or (quem if not quem.startswith('#') else '?')
        k = (jp, ch)
        if k not in uni:
            uni[k] = dict(id=len(ordem), ch=ch, falante=f'{nome}[{ch}]', jp=jp, en=en, onde=[]); ordem.append(uni[k])
        uni[k]['onde'].append([arq, int(idx)])
    os.makedirs(os.path.join(P, 'traducao', 'lotes'), exist_ok=True); os.makedirs(os.path.join(P, 'traducao', 'pt'), exist_ok=True)
    json.dump(ordem, open(os.path.join(P, 'traducao', 'fila.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for n in range(0, len(ordem), TAM):
        with open(os.path.join(P, 'traducao', 'lotes', f'lote_{n // TAM:03d}.txt'), 'w', encoding='utf-8', newline='\n') as o:
            for u in ordem[n:n + TAM]: o.write(f"{u['id']}\t{u['falante']}\t{u['jp']}\t{u['en']}\n")
    print(len(ordem), 'unidades,', (len(ordem) + TAM - 1) // TAM, 'lotes;', sum(len(u['onde']) for u in ordem), 'falas')
