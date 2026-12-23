"""Cartas/bilhetes (_data/image 091, 092 = cartas da Akina; 047 = bilhete do Dr. Tenge). Mesmo estilo e código dos
celulares (tex_celular); textos = falas dubladas de SCN1560030/1560040 já traduzidas. 045 (fax ＝ソフ) é só arte JP."""
import os, sys
F = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, F)
import tex_celular as C
C.PT = {
 '091': ['Para o Yuta.', 'Valeu-valeuzinho por me levar até o aeroporto!', 'Não é bem um agradecimento, mas toma, é seu.',
         'Achei quando voltei para cá e fui dar uma volta pela cidade.', 'Que tal? É surreal demais e engraçadíssimo, né? kkkk',
         'Comprei por impulso!', 'Se quiser, experimenta... Akina.'],
 '092': ['Como eu estava à toa no avião, desenhei o vovô!', 'Ficou bem parecido, né?',
         'Já desenhei tantas vezes que, sem perceber, fiquei boa nisso.', 'Comecei a desenhar isso por causa da Meika.',
         'Uma vez, a Meika me perguntou: "Akina, como era o seu avô?",', 'mas eu não consegui explicar direito com palavras...'],
 '047': ['Procure o Nandara Gandara', 'Tenge'],
}
C.EN = dict(C.EN, **{n: [None] * len(v) for n, v in C.PT.items()})   # amostras dos celulares + linhas das cartas
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    so = [x for x in os.environ.get('SO', '').split(',') if x]
    C.main(args[0] if args else None, '--grava' in sys.argv, so)
