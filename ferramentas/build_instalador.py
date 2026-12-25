r"""Prepara o instalador a partir do data.l7c ja traduzido (grava_l7c.py aplica) no jogo.
A traducao so acrescenta dados no fim do pacote e troca o cabecalho de 64 bytes, entao o instalador leva:
 arquivos\ptbr.bin             = tudo o que vem depois do tamanho original
 arquivos\cabecalho_ptbr.bin   = 64 bytes novos       arquivos\cabecalho_original.bin = 64 bytes originais
 dados.iss                     = tamanhos e SHA-1 (a tabela original tem o CRC de todos os arquivos: identifica a versao)
Tambem gera as imagens (arte da tela de titulo; o icone e o escudo do Flash21, igual em todos)."""
import os, sys, struct, hashlib, shutil
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l7c import L7C
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO = os.environ.get('PL_PACOTE') or r'C:\Program Files (x86)\Steam\steamapps\common\PunchLine\app\data.l7c'
I = os.path.join(P, 'instalador'); A = os.path.join(I, 'arquivos'); G = os.path.join(I, 'imagens')
os.makedirs(A, exist_ok=True); os.makedirs(G, exist_ok=True)

# 1) o pacote instalado tem exatamente o conteudo de saida\
a = L7C(JOGO); n = 0
for r, _, fs in os.walk(os.path.join(P, 'saida')):
    for f in fs:
        if f.endswith(('.pkl', '.tmp')): continue
        c = os.path.join(r, f)
        assert a.le(os.path.relpath(c, os.path.join(P, 'saida')).replace('\\', '/')) == open(c, 'rb').read(), c
        n += 1
a.f.close(); print(n, 'arquivos conferidos no pacote')

# 2) separa a traducao
est = open(JOGO + '.ptbr_original', 'rb').read(); cab0 = est[:64]; h = struct.unpack('<4s15I', cab0); tam = h[2]
sha = lambda b: hashlib.sha1(b).hexdigest()
with open(JOGO, 'rb') as f:
    cab1 = f.read(64); total = os.path.getsize(JOGO)
    assert struct.unpack('<4s15I', cab1)[2] == total < 2 ** 31 and h[3] + h[4] == tam
    f.seek(h[3]); tab = f.read(h[4]); s = hashlib.sha1()
    with open(os.path.join(A, 'ptbr.bin'), 'wb') as o:
        while b := f.read(1 << 24): o.write(b); s.update(b)
open(os.path.join(A, 'cabecalho_ptbr.bin'), 'wb').write(cab1)
open(os.path.join(A, 'cabecalho_original.bin'), 'wb').write(cab0)
open(os.path.join(I, 'dados.iss'), 'w', encoding='utf-8-sig').write(f"""// gerado por ferramentas\\build_instalador.py
const
  TAM_ORIG = {tam};
  TAM_PTBR = {total};
  TAB_POS = {h[3]};
  TAB_TAM = {h[4]};
  SHA_TAB = '{sha(tab)}';
  SHA_CAB_ORIG = '{sha(cab0)}';
  SHA_CAB_PTBR = '{sha(cab1)}';
  SHA_BIN = '{s.hexdigest()}';
""")

# 3) imagens
arte = Image.open(os.path.join(P, 'extraido', 'png', 'ui', 'ui_title__title_bg.png')).convert('RGB')
arte.crop((737, 0, 737 + 568, 1088)).resize((410, 785), Image.LANCZOS).save(os.path.join(G, 'wizard.bmp'))
arte.crop((775, 440, 1255, 920)).resize((138, 138), Image.LANCZOS).save(os.path.join(G, 'wizard_pequena.bmp'))
# icone.ico = escudo do Flash21, o mesmo em todos os instaladores (nao gerar outro)
shutil.copyfile(os.path.join(P, '..', 'KillLaKill_PTBR', 'instalador', 'imagens', 'creditos.bmp'), os.path.join(G, 'creditos.bmp')) if not os.path.exists(os.path.join(G, 'creditos.bmp')) else None
print('ok: ptbr.bin', total - tam, 'bytes')
