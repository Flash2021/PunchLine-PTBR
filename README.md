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
| `texturas/` | Imagens com texto: `original_en/` e `pt/` (PNG, para comparar) |
| `ferramentas/` | Scripts Python (leitura/gravação de `.l7c`, `.txp`, `.anm` e fontes, geração das imagens, validação) |
| `instalador/` | Script do Inno Setup, LEIAME, imagens e `motor/` (programa que monta os vídeos no computador do jogador) |

Os arquivos `.tsv` são texto puro (UTF-8): uma linha por texto, `\n` marca quebra de linha.
Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 e o jogo instalado.

1. `python ferramentas/monta.py` e `python ferramentas/aplica.py` — validam a tradução e geram os scripts das cenas em português.
2. `python ferramentas/csv_pt.py` e os `ferramentas/tex_*.py` — geram as tabelas e as imagens (precisam de Pillow e numpy).
3. `python ferramentas/grava_l7c.py aplica <data.l7c> saida` — grava tudo no pacote do jogo (`desfaz` volta ao original).
4. `python ferramentas/build_instalador.py` e compile `instalador/PunchLine_PTBR.iss` no Inno Setup 6.

Vídeos: `ferramentas/video_*.py` refazem os trechos com legenda, e `instalador/motor/compila.sh` compila o `MontaVideos.exe`. O [FFmpeg](https://ffmpeg.org) (GPL v3) não está no repositório: coloque o `ffmpeg.exe` em `instalador/motor/`.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a MAGES. / 5pb.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
