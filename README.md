# Punch Line — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/PunchLine-PTBR/releases/latest)** (`PunchLine_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o executável na pasta do jogo).
3. Abra o jogo pela Steam.

A instalação leva alguns minutos, porque as legendas dos vídeos são montadas no seu computador, e precisa de cerca de 6 GB livres. **Já tinha a tradução instalada?** Execute o instalador novo por cima, sem desinstalar.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos); os vídeos continuam em português até você usar "Verificar integridade dos arquivos" na Steam. Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do **texto japonês** (o inglês serviu só de referência), com honoríficos e nomes na ordem japonesa.

- Todos os diálogos da história (mais de 13 mil falas), com um jeito de falar para cada personagem
- Menus, opções, avisos, tutoriais, manual e tela de ajuda do teclado
- Imagens com texto (jornais, cartas, celulares, títulos dos episódios e outras)
- Legendas dos 34 vídeos que tinham texto em inglês gravado na imagem

O português ocupa o lugar do **inglês**, e a dublagem continua em japonês. As artes em japonês que a versão em inglês também não traduz ficaram como no original.

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | Tradução: `pt/lote_NNN.tsv` (ID ⇥ texto em PT), `lotes/` (texto original JP + EN de cada lote), `cenas/` (falas por cena), `ajustes_cena.tsv` (respostas curtas por cena), `csv/` (menus e avisos) e `videos/` (legendas dos vídeos: quadro inicial ⇥ final ⇥ posição ⇥ texto) |
| `dados/` | Falas JP/EN extraídas do jogo (`falas.tsv`) e textos das tabelas (`csv.tsv`) |
| `docs/` | Vozes dos personagens, glossário e decisões de tradução |
| `texturas/` | Imagens com texto: `original_en/` (para comparar) e `pt/` (PNG finais, gravados no jogo por `imagens.py`) |
| `ferramentas/` | Scripts Python (leitura/gravação de `.l7c`, `.txp`, `.anm` e fontes, geração das imagens, validação) |
| `originais_vita/` | As 57 artes da versão PS Vita (sem o texto em inglês) usadas de fundo em algumas imagens |
| `instalador/` | Script do Inno Setup, LEIAME, imagens, `arquivos/videos/` (trechos legendados, feitos a partir dos vídeos do PS Vita) e `motor/` (programa que monta os vídeos no computador do jogador) |

Os arquivos `.tsv` são texto puro (UTF-8): uma linha por texto, `\n` marca quebra de linha.
Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Tudo o que é preciso está aqui, menos os arquivos do jogo (basta ter o jogo da Steam instalado). Requer Python 3.12 com Pillow e numpy, e o Inno Setup 6.

0. **Originais do jogo:** `python ferramentas/copia_originais.py "C:/Program Files (x86)/Steam/steamapps/common/PunchLine"`. Extrai do `data.l7c` só o que as ferramentas leem (scripts, tabelas, fontes, imagens e animações da interface) para `extraido/` e confere o SHA-1 de cada um (`ferramentas/extraido.sha1`). Funciona com o jogo original ou já traduzido.
1. **Fontes:** `python ferramentas/fonte.py extraido/steam/_data/font saida/_data/font` (acrescenta as letras acentuadas).
2. **Falas:** `python ferramentas/monta.py` (valida a tradução e monta `traducao/cenas`) e `python ferramentas/aplica.py` (scripts das cenas em `saida/_data/script`).
3. **Tabelas e salvamento:** `python ferramentas/csv_pt.py` e `python ferramentas/msglist_pt.py`.
4. **Imagens:** `python ferramentas/tex_letras.py --grava` (letras animadas: `.anm`) e `python ferramentas/imagens.py` (grava os PNG de `texturas/pt` nos `.txp` originais; leva uns 20 min). Os `ferramentas/tex_*.py` são os scripts que desenharam esses PNG: só precisam rodar de novo para mudar uma imagem, e alguns leem as artes sem texto da versão PS Vita, guardadas em `originais_vita/` (`fundo_limpo.py`, `tex_cartoes.py`).
5. **Pacote de teste:** copie `app/data.l7c` do jogo para `teste/app/` e rode `python ferramentas/grava_l7c.py aplica teste/app/data.l7c saida` (`desfaz` volta ao original).
6. **Instalador:** `PL_PACOTE=teste/app/data.l7c python ferramentas/build_instalador.py` e compile `instalador/PunchLine_PTBR.iss` no Inno Setup 6 (`/DTeste` gera uma versão de teste).

**Vídeos:** os trechos legendados já prontos estão em `instalador/arquivos/videos` (vêm dos vídeos do PS Vita, que têm a versão sem texto; o instalador monta os vídeos finais no computador do jogador). `ferramentas/video_*.py` refazem esses trechos e `instalador/motor/compila.sh` compila o `MontaVideos.exe` (C#, .NET Framework 4). O FFmpeg (GPL v3) não cabe no GitHub (mais de 100 MB): baixe o *essentials build* em [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) (o instalador publicado usa a versão 9.0.2) e coloque o `ffmpeg.exe` em `instalador/motor/`.

> **Atenção — vídeos do PS Vita (não estão no GitHub):** para **refazer** a legenda de um vídeo (`ferramentas/video_tampa.py`) são necessários os 50 vídeos da versão **PS Vita** (`PCSG00712`), que não têm a legenda em inglês queimada, em `video/jp/000.mp4` … `video/jp/049.mp4` (2,2 GB). Eles não vão para o repositório porque são os vídeos inteiros do jogo (e passam do limite de 100 MB do GitHub). Para obtê-los: tenha o `data_release.l7c` da versão de Vita em `extraido/vita/` e rode `python ferramentas/video_extrai.py` (extrai os vídeos para `video/jp/` e o som para `video/som/`). **Para só gerar o instalador não precisa deles:** os trechos legendados prontos já estão em `instalador/arquivos/videos/`.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a MAGES. / 5pb.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
