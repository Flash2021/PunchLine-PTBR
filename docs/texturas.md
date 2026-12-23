# Punch Line PT-BR — inventário de texturas com texto (22/12/2026)

Ferramentas: `ferramentas/txp.py` (exporta/troca), `ferramentas/anm.py` (retângulos das peças nos layouts `.anm`).
PNG originais: `extraido/png/ui`, `extraido/png/image`.
Regra: [fidelidade de fonte] alfabeto montado com as letras do próprio original; cores copiadas do original.

## Fica como está (sem texto em inglês ou arte japonesa que o EN também manteve)
- `_data/map` (829 texturas de cenário 3D), `_data/effect`, `_data/switch`, `_data/chara`.
- Ícones de save (`save_icon`, cartões japoneses dos episódios), logos (MAGES, 5pb., 7th chord, CRIWARE), logo PUNCH LINE.
- Galeria de calcinhas, resultados (salas), fundos.
- `ui_ita__test_text` (texto de teste em japonês, não aparece).
- Nomes das músicas (`ui_music_001..004`): títulos oficiais em inglês, iguais aos do JP.

## Interface (`_data/ui`) — agrupado por fonte
| Grupo | Fonte (estilo) | Texturas / palavras |
|---|---|---|
| F1 | arredondada quadrada, gradiente rosa→branco, inclinada | `title_001` (NEW GAME, LOAD, CONFIG, SPECIAL, MANUAL, MUSIC, GALLERY, CHAPTER, SHORT ANIM. ×2 cores) |
| F1b | mesma família, contorno rosa/laranja/cinza (botões) | `advmenu_001` (BACK, TITLE, CONFIG, BACK LOG, QUICK LOAD, QUICK SAVE, LOAD, SAVE, MENU), cabeçalhos PANTS GALLERY, STORY SELECT, MUSIC, CHAPTER SELECT, CONFIG |
| F2 | condensada alta preta | SELECT, NOTICE, VOICE/SOUND/TEXT, SUN..SAT, PRESS ANY BUTTON? |
| F3 | grotesca de interface (branca/preta) | config (nomes das opções, personagens, Hold/Press, Already Read/Force, ON/OFF), barras de ajuda (Move Page, Switch Display, Back, Play, Turn Page, Help), Quicksave complete., Occupant's Comment, Episode N |
| F4 | grotesca condensada | result (Times Humanity's Been Destroyed (Total), Times Red Zone Was Reached), Soul Fragment Gauge, Boom! Gauge, Uses Remaining, Map |
| F5 | preta larga | RESULT |
| F6 | pixel | CAUTION / DANGER (`line_*`), cabeçalhos do manual |
| F7 | gorda colorida (letras soltas animadas) | `ita_start` (Trick, Start!, Tik Chit! → peças por letra), `achieved_lv` (Level Up, Completo…) — depende do layout `.anm` letra a letra |
| F8 | Helvetica-like | YES/NO/OK (`notice_001`, `save_parts`) |

## Imagens (`_data/image`) com legenda/texto em inglês sobre a arte japonesa
- Títulos de episódio (legenda pequena embaixo): 2d 109–129 (e `chapter_001` na UI, mesmos cartões).
- Jornal/TV (legenda no topo): 2d 011, 012, 028, 029, 030, 043, 048, 051, 079, 081, 089, 090, 163, 177, 188.
- Celular/e-mail/chat (texto grande à esquerda): 2d 032, 036, 039, 052, 056, 060, 061, 062, 097 (Ito/bomba 5126–5148).
- Cartas/bilhetes: 2d 091, 092 (Akina), 045 (fax do vovô — ver pendencias.md "Ninfa"), 047 (Nandara Gandara / Tenga).
- Diversos: 2d 003 (Rest in Peace, Callie), 019 (Spirit Power), 020/164 (niconico), 080/3d 098 (lista), 095 (rotas), 107, 108, 195 (Akina's Secret Box).
- Tutoriais: 2d 222–229 (balões: Soul Fragment Gauge, Times You Can Use Spirit Power, Target, Goal of this Part, Cursor, Boom! Gauge, Time Left; capturas da tela com textos da UI).
- 3d 041 (U-TURN!), 075/076 (mão), 133/134 (teclado da bomba) — conferir se há inglês.
- `logo03` PCL_attention (aviso de ficção), `installation` (aviso de instalação).
- Manual: `win_manual` 01–21 + `win_help` (teclado) — páginas inteiras de texto.

## Outros textos
- `_data/save/msglist_us.bin`: 12 mensagens de salvar/carregar (Wait a moment..., No data., Save OK?, ...).
