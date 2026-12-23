
## Enigma da senha da bomba (IDs 5126–5148)
- A dica 5148 diz 数字と【わがいのち】の関係 (EN mudou para "death"). A mensagem do dia 27 no celular da Ito
  não está nos scripts; deve ser imagem em _data/image. Na fase de texturas: achar a imagem, traduzir e ajustar a
  dica 5148 (hoje: "minha vida") para o enigma fechar em PT. Respostas: 64792 / 96472 / 29674.

## Fax do desenho do avô (IDs 3311–3318, 7738–7739)
- No JP o fax diz "＝ソフ" (= vovô, em katakana) e Meika/Mikatan leem "ニンフ" (ninfa). Em PT ficou "Ninfa" e 7739
  explica "= Sofu". Se o fax for imagem, traduzir para algo que leia como "Ninfa" por engano.

## Termos de jogo (tutoriais, lotes 049–050) — conferir com as texturas da UI
- ぼっ発ゲージ = [Medidor de Excitação]; ぶっ魂ゲージ = Medidor de Sustalma; 霊力レベル = Nível de Poder Espiritual.
- イタゴラ = Travessugora (trocadilho com Pitagora Switch); 正解ズラ = Travessura Correta; 起動ズラ = Travessura de Partida;
  当たりズラ/外れズラ = travessura certeira/furada; 風桶現象 = efeito vento-balde.
- Ícone 【始】 (textura) descrito no texto como "ícone de início" (a fonte não tem 始). Se o ícone for traduzido na textura, ajustar 10054/10055.
- Botões seguem o EN da Steam (JP ○/× trocados).

### RESOLVIDO (22/12): enigma no celular (pcl2dimage052)
- JP: わ=2 が=9 い=6 の=7 ち=4 (わがいのち). PT: letras de "minha" trocadas por números (m=2 i=9 n=6 h=7 a=4) na
  mensagem; dica 5148 "[minha vida]" continua valendo; resposta 29674 (as outras opções 64792/96472 são erradas).
- p05 manual: HUD medidor/usos da captura pequena não trocados (erro alto) — rever no fim
- p07 manual: capturas da tela de título (PRESS BUTTON / menu NEW GAME…) ficaram como no original
- p09 manual: captura do Menu ADV ficou como no original
- p11 manual: captura da tela de Opções (nomes/rodapé em inglês) ficou como no original
- p16 manual: logo 'Trick Chain Start!' na captura ficou como no original
- p16 manual: textos minúsculos da 1ª captura (classe/missão) ficaram em inglês (troca ficava ilegível)
- p17 manual: 3 capturas pequenas (título/capítulos/músicas) ficaram como no original

### RESOLVIDO (22/12): fax ＝ソフ (pcl2dimage045) é arte só em JP (o EN também não traduziu) — mantido; 7739 explica "= Sofu".
### Manual (22/12): páginas 01–20 traduzidas; 21 (licença Lua) fica em inglês. win_help (teclado) traduzido.
- p01: fundo limpo reconstruído a partir de ui_advmenu/advmenu_bg (alinhado, véu corrigido).
- p18–20: as falas minúsculas das capturas foram reescritas (modo 'liso').
- Corrigido em tex_tutoriais.render: xoff com sinal (o 'j' ia para o fim da linha); tutoriais regravados.
