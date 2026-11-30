"""Paleta, fontes e medidas compartilhadas pelas telas do jogo (Tkinter)."""

from pathlib import Path

PASTA_ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Todas as medidas de layout foram pensadas para a imagem original
# (1518 x 1036) e são multiplicadas pela escala da janela.
LARGURA_REF = 1518
ALTURA_REF = 1036
LARGURAS_DISPONIVEIS = (1280, 1100, 900)

# Paleta
COR_FUNDO = "#120d0a"
COR_CAMPO = "#1d1611"
COR_BORDA = "#6b4f2a"
COR_OURO = "#c9a15a"
COR_TEXTO = "#cbb892"
COR_TEXTO_SEL = "#f6e8c8"
COR_TEXTO_APAGADO = "#7d6f58"
COR_VERMELHO = "#7a1a14"
COR_VERMELHO_HOVER = "#a02419"
COR_BOTAO = "#241b14"
COR_BOTAO_HOVER = "#3a2b1e"
COR_ERRO = "#e0624a"
COR_SUCESSO = "#7fc77a"

FONTES_PREFERIDAS = (
    "Cinzel",
    "Palatino Linotype",
    "Book Antiqua",
    "Georgia",
    "Cambria",
    "Times New Roman",
    "DejaVu Serif",
    "Liberation Serif",
)
