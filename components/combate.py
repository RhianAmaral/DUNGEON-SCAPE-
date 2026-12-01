
"""Ações de combate contra inimigos."""

import random
from time import sleep

from .estado import Estado
from .entrada import ler_opcao
from .modelos import Inimigo, Player


def lutar(estado: Estado, inimigo: Inimigo, jogador: Player) -> bool:
    """Executa o combate entre o jogador e um inimigo."""

    from .eventos import _perguntar_interacao

    while True:
        print("Você ataca o inimigo!")
        print(f"Vida do inimigo: {inimigo.vida}")
        print(f"Sua vida: {jogador.vida}")

        jogador.atacar_inimigo(inimigo)

        sleep(1)

        if inimigo.vida <= 0:
            print("Você derrotou o inimigo!")

            # Utiliza a recompensa definida na criação do inimigo.
            recompensa = inimigo.recompensa

            # Adiciona as moedas ao saldo do jogador.
            estado.moedas += recompensa

            print(f"Você recebeu {recompensa} moedas!")
            print(f"Saldo atual: {estado.moedas} moedas.")

            return True

        inimigo.atacar_player(jogador)

        # Mantém a vida do estado sincronizada com a do jogador.
        estado.vida = jogador.vida

        print("O inimigo te atacou!")
        print(f"Vida do inimigo: {inimigo.vida}")
        print(f"Sua vida: {jogador.vida}")

        if jogador.vida <= 0:
            morte()
            return False

        while True:
            escolha = _perguntar_interacao(inimigo.interacoes)

            if escolha == 1:
                break

            elif escolha == 2:
                if fugir(estado, inimigo):
                    return True
                else:
                    break

            elif escolha == 3:
                itens_antes = len(estado.inventario)

                usar_item(estado, inimigo, jogador)
                estado.vida = jogador.vida

                # Se nenhuma poção foi usada, o turno não é consumido.
                if len(estado.inventario) == itens_antes:
                    continue

                # O inimigo ataca após o jogador utilizar a poção.
                inimigo.atacar_player(jogador)
                estado.vida = jogador.vida

                print("O inimigo te atacou enquanto você bebia a poção!")
                print(f"Sua vida: {jogador.vida}")

                if jogador.vida <= 0:
                    morte()
                    return False

                break


def fugir(estado: Estado, inimigo: Inimigo) -> bool:
    """Executa a tentativa de fuga do inimigo."""

    # O chefe final não pode ser evitado.
    if inimigo.chefe:
        print("Não há como fugir do chefe final!")
        return False

    chance_fuga = random.randint(1, 100)

    if chance_fuga <= 70:
        print("Você conseguiu fugir!")
        return True

    print("Você não conseguiu fugir!")
    return False


def usar_item(estado: Estado, inimigo: Inimigo, jogador: Player) -> None:
    """Executa o uso de itens em combate."""

    if not estado.inventario:
        print("Você não tem itens no inventário.")
        return

    # Exibe os itens disponíveis no inventário.
    for indice, item in enumerate(estado.inventario):
        print(
            f"{indice + 1} - {item.tipo} "
            f"(Ataque: {item.atk} | Defesa: {item.dfs} | Cura: {item.cura})"
        )

    # Solicita qual item o jogador deseja utilizar.
    opcao = ler_opcao("Qual item deseja usar? ", 1, len(estado.inventario))

    indice = opcao - 1
    item = estado.inventario[indice]

    # Verifica se o item selecionado possui efeito de cura.
    if item.cura <= 0:
        print("Esse item não é uma poção de cura!")
        return

    # Impede o uso de poções quando a vida já está cheia.
    if jogador.vida >= estado.vida_maxima:
        print("Sua vida está cheia!")
        return

    # Recupera a vida sem ultrapassar o limite máximo.
    vida_anterior = jogador.vida
    jogador.vida = min(jogador.vida + item.cura, estado.vida_maxima)

    # Atualiza a vida compartilhada do jogo.
    estado.vida = jogador.vida

    # Remove a poção utilizada do inventário.
    estado.inventario.pop(indice)

    print(f"Você recuperou {jogador.vida - vida_anterior} pontos de vida!")


def morte() -> None:
    """Exibe a mensagem de morte do jogador."""

    print("====================")
    print("     GAME OVER")
    print("====================")
