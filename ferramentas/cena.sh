# cena.sh <MAIN_CNT> : "Novo jogo" da copia de teste passa a comecar nessa cena
cd "$(dirname "$0")/.."
printf "FadeOut( FADE_LAYER_FRONT, NORMAL, 1.000000, 0.000000, 0.000000, 0.000000 )\nWaitForPreLoad()\nscSetFlag( DEF_FLAG_MAIN_CNT, $1)\n${2:-scSetMode(scMODE_DEMO)}\n" > saida_teste/pac/_data/script/demo0110010.lua
python -I -X utf8 saida_teste/grava_mais.py aplica teste/app/data.l7c saida_teste/pac 2>&1 | tail -1
