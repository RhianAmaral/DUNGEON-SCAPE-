"""Constantes de configuração do jogo."""

from pathlib import Path

# Salva sempre na pasta do projeto, não importa de onde o jogo foi executado.
ARQUIVO_SAVE = str(Path(__file__).resolve().parent.parent / "dungeon_scape.save")

# Quantidade máxima de salas exploradas por vez.
LIMITE_DE_SALAS = 4

# Total de salas da masmorra: o chefe final está na última sala.
SALA_FINAL = 10

# Largura das linhas decorativas dos menus.
LARGURA_MENU = 30
