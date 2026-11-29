
"""Eventos aleatórios da masmorra (inimigos, loot e puzzles)."""

import random

# Importa as funções responsáveis pelo combate.
from .combate import fugir, lutar, usar_item

# Importa a sala final, onde o chefe aparece.
from .config import SALA_FINAL

# Importa a função responsável por ler e validar opções.
from .entrada import ler_opcao

# Importa o estado atual do jogo.
from .estado import Estado

# Importa a função responsável por adicionar itens ao inventário.
from .inventario import pegar_item

# Importa as classes que representam as entidades do jogo.
from .modelos import Inimigo, Item, Player

# Importa a função responsável por executar puzzles.
from .puzzle import executar_puzzle_matematico

# Importa a função responsável por abrir a loja.
from .loja import abrir_loja


def spawnar_inimigo(dificuldade: int) -> Inimigo:
    """Cria um inimigo de acordo com a dificuldade atual."""

    vida = 10 + dificuldade
    ataque = dificuldade * 0.6
    defesa = 2 + dificuldade

    print("Um inimigo apareceu!")

    return Inimigo(vida=vida, ataque=ataque, defesa=defesa)


def spawnar_chefe(dificuldade: int) -> Inimigo:
    """Cria o chefe final, mais forte que os inimigos comuns."""

    vida = 30 + dificuldade * 2
    ataque = 5 + dificuldade * 1.2
    defesa = 2 + dificuldade

    print("O chefe final da masmorra apareceu!")

    return Inimigo(vida=vida, ataque=ataque, defesa=defesa, chefe=True)


def gerar_loot(dificuldade: int) -> Item:
    """Gera uma arma, uma armadura ou um item de cura."""

    tipo = random.choice(("armadura", "arma", "cura"))

    ataque = 0
    defesa = 0
    cura = 0

    if tipo == "armadura":
        defesa = 3 + dificuldade

    elif tipo == "arma":
        ataque = (7 + dificuldade) * 1.5

    elif tipo == "cura":
        cura = 50

    print("Você encontrou um item!")

    return Item(
        tipo=tipo,
        atk=ataque,
        dfs=defesa,
        cura=cura
    )


def gerar_puzzle(dificuldade: int, estado: Estado) -> bool:
    """Executa um puzzle e recompensa o jogador se acertar."""

    print(f"Você encontrou um puzzle (dificuldade {dificuldade}).")

    # Executa o puzzle e verifica se o jogador acertou.
    acertou = executar_puzzle_matematico(dificuldade)

    # Não concede moedas caso o jogador erre.
    if not acertou:
        return False

    # Define a recompensa de acordo com a dificuldade.
    if dificuldade <= 1:
        recompensa = 10

    elif dificuldade <= 3:
        recompensa = 20

    else:
        recompensa = 35

    # Adiciona a recompensa ao saldo do jogador.
    estado.moedas += recompensa

    print(f"Você ganhou {recompensa} moedas!")
    print(f"Saldo atual: {estado.moedas} moedas.")

    return True


def _perguntar_interacao(interacoes: tuple[str, ...]) -> int:
    """Mostra as interações disponíveis e devolve a escolha do jogador."""

    print("\nO que deseja fazer?")

    for indice, opcao in enumerate(interacoes, start=1):
        print(f"{indice} - {opcao}")

    return ler_opcao("Escolha uma opção: ", 1, len(interacoes))


def evento_comerciante(estado: Estado) -> None:
    """Executa o evento de encontro com um comerciante."""

    print("\nVocê encontrou um comerciante na masmorra!")

    abrir_loja(estado)


def chamar_evento(estado: Estado, jogador: Player) -> bool:
    """Escolhe e executa um evento aleatório da masmorra.

    Retorna False se o jogador morreu e True caso contrário.
    """

    # Atualiza o contador de eventos e a dificuldade.
    estado.tick += 1
    dificuldade = estado.tick // 2

    # Na sala final o chefe aparece obrigatoriamente, uma única vez.
    if estado.sala_atual == SALA_FINAL and not estado.chefe_derrotado:
        chefe = spawnar_chefe(dificuldade)
        sobreviveu = lutar(estado, chefe, jogador)

        # Só registra a derrota do chefe se ele realmente morreu.
        if sobreviveu and chefe.vida <= 0:
            estado.chefe_derrotado = True

        return sobreviveu

    # Verifica se a sala é especial ou se o comerciante apareceu por sorteio.
    if estado.sala_atual % 5 == 0 or random.random() < 0.10:
        evento_comerciante(estado)
        return True

    # Sorteia um dos eventos normais da masmorra.
    eventos = (spawnar_inimigo, gerar_loot, gerar_puzzle)

    evento = random.choice(eventos)

    # O puzzle também precisa receber o estado para adicionar moedas.
    if evento is gerar_puzzle:
        resultado = evento(dificuldade, estado)

    else:
        resultado = evento(dificuldade)

    # Verifica se o evento gerou um item.
    if isinstance(resultado, Item):

        escolha = _perguntar_interacao(resultado.interacoes)

        if escolha == 1:
            pegar_item(estado, resultado)

        else:
            print("Você descartou o item.")

    # Verifica se o evento gerou um inimigo.
    elif isinstance(resultado, Inimigo):

        escolha = _perguntar_interacao(resultado.interacoes)

        if escolha == 1:
            return lutar(estado, resultado, jogador)

        elif escolha == 2:

            if fugir(estado, resultado):
                return True

            return lutar(estado, resultado, jogador)

        else:
            usar_item(estado, resultado, jogador)
            return lutar(estado, resultado, jogador)

    return True
