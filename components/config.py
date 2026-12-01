
"""Constantes de configuração do jogo."""

from pathlib import Path

# Salva sempre na pasta do projeto, não importa de onde o jogo foi executado.
ARQUIVO_SAVE = str(Path(__file__).resolve().parent.parent / "dungeon_scape.save")

# Quantidade máxima de salas exploradas por vez.
LIMITE_DE_SALAS = 4

# Sala onde ficam a entrada e a saída da masmorra.
SALA_ENTRADA = 1

# Sala mais profunda da masmorra: é nela que o chefe final aparece.
SALA_FINAL = 20

# Nível máximo de dificuldade (evita que os inimigos cresçam sem limite).
NIVEL_MAXIMO = 15

# Chance de uma sala comum estar vazia durante o retorno à entrada.
CHANCE_SALA_VAZIA = 0.5

# Largura das linhas decorativas dos menus.
LARGURA_MENU = 30
