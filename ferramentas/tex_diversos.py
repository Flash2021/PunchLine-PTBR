"""Imagens diversas com legenda branca contornada (_data/image): lápide, poder espiritual, niconico, lista dos dias,
órbitas, Chiranosuke explica, arrumação, caixa da Akina. Código de tex_celular; tradução do JP da própria imagem."""
import os, sys
F = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, F)
import tex_celular as C
LISTA_EN = ['22nd: Cheeromancy', '23rd: Muhi is Discovered', "24th: Turtle Man (Tomoda Possessed By Tsubouchi) Goes to Ito's Room",
            '25th: Unknown (Supposedly a Christmas Party...)', '26th: Underworld Graphic Communicator -> Meika Discovered to be a Robot',
            '27th: Gliese Visits -> Fight Past Midnight', '28th: Hacking in Early Morning? (Details of Night Unknown)',
            '29th: Narugino Collapses -> Meika Disarms Bomb', '30th: Ito Almost Killed, but My Astral Body Prevents It.',
            'Past Midnight, Battle with Tsubouchi-Possessed Tomoda', '31st: "It\'s New Year\'s Eve, Meikaemon" Party -> Humanity Goes Extinct']
LISTA = ['Dia 22: arte de levantar o espírito',                                        # 幸励術
         'Dia 23: descoberta do Muhi',                                                 # ムヒ発覚
         'Dia 24: Kameo (Tomoda possuído pelo Tsubouchi) vai ao quarto da Ito',          # 亀男（＝壷内に憑依された友田）が愛の部屋に
         'Dia 25: desconhecido (parece que teve uma festa de Natal...)',               # 不明（クリスマスパーティをしたらしいが…）
         'Dia 26: caso do Geladalém -> descobrem que a Meika é robô',                  # 霊像交の件→明香がロボであることが判明
         'Dia 27: visita do Gliese -> briga depois da meia-noite',                     # グリーゼ来訪→翌０時過ぎにケンカ
         'Dia 28: hacking de madrugada? (não se sabe o que houve à noite)',             # 未明にハッキング？（夜のことは不明）
         'Dia 29: a Narugino desmaia -> a Meika desarma a bomba',                      # 成木野が倒れる→明香が爆弾を解除
         'Dia 30: a Ito quase é morta, mas o meu corpo astral impede.',                # 愛が殺されそうになったが、俺の幽体が阻止
         'Depois da meia-noite, luta com o Tomoda possuído pelo Tsubouchi',             # ０時過ぎに壷内に憑依された友田と戦闘
         'Dia 31: festa "É véspera de Ano-Novo, Meikaemon" -> extinção da humanidade']  # 「大晦日だよ明香えもんの会」→人類滅亡
C.PT = {
'003': ['Túmulo do Malhado'],                                                      # ミケのおはか
 '019': ['Poder espiritual'],                                                     # 霊力
 '020': ['Pegadinha devagarinho, transmissão de 24 horas'],                       # 【24時間放送】ゆっくりどっきり大放送
 '164': ['[Apartamento 103] Transmissão de boa'],                                 # 【103号室】まったりのんびり放送①
 '080': LISTA, 'pcl3dimage098': LISTA,
 '095': ['Órbita original', 'Tarde demais', 'Na hora certa', 'Cedo demais',       # 本来の軌道 / 遅すぎ / 適時 / 早すぎ
         'Se tarde demais', 'Se na hora certa', 'Se cedo demais'],            # 遅すぎ時の軌道 / 適時の軌道 / 早すぎ時の軌道
 '107': ['O professor Chiranosuke explica!!'],                                    # チラ之助先生の説明しよう！！
 '108': ['Arrumando tudo. Aguarde um pouco.'],                                    # ただいま片付け中です。しばらくお待ちください。
 '195': ['Caixa secreta da Akina'],                                               # 秋奈の秘密箱 (秋奈BOX)
}
EN_ = {'003': ['Rest in Peace, Callie'], '019': ['Spirit Power'], '020': ['24-Hour Candid Camera'],
       '164': ["[Room 103] Takin' It Easy Stream"], '080': LISTA_EN, 'pcl3dimage098': LISTA_EN,
       '095': ['Original Course', 'Too Late', 'Just Right', 'Too Early', 'Course If Too Late', 'Course If Just Right', 'Course If Too Early'],
       '107': ['Chiranosuke Explains It All!'], '108': ['Cleanup in Progress. Please wait.'], '195': ["Akina's Secret Box"]}
C.EN = dict(C.EN, **EN_)
C.SEG['095'] = 40
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    so = [x for x in os.environ.get('SO', '').split(',') if x]
    C.main(args[0] if args else None, '--grava' in sys.argv, so)
