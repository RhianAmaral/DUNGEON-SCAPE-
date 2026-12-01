
"""Fluxo de uma partida: exploração das salas e menu da partida."""

import random
from time import sleep

from .config import LIMITE_DE_SALAS, SALA_ENTRADA, SALA_FINAL
from .estado import Estado
from .eventos import chamar_evento
from .entrada import ler_opcao
from .inventario import ver_inventario
from .modelos import Player


def escolher_porta() -> int:
    """Permite ao jogador escolher uma das três portas."""

    print("\nEscolha seu caminho:")
    print("[1] Porta à esquerda")
    print("[2] Caminho à frente")
    print("[3] Porta à direita")

    return ler_opcao("Escolha uma porta: ", 1, 3)


def sair_da_masmorra(estado: Estado) -> bool:
    """Registra a vitória, mas só com o chefe derrotado e na entrada."""

    if not estado.chefe_derrotado:
        print("A saída está bloqueada. Derrote o chefe final primeiro.")
        return False

    if estado.sala_atual > SALA_ENTRADA:
        print("A saída fica na entrada da masmorra. Volte até lá para escapar.")
        return False

    estado.vitoria = True

    print("\n" + "=" * 32)
    print("    VOCÊ ESCAPOU DA MASMORRA!")
    print("=" * 32)
    print("Você derrotou o chefe final e voltou à superfície.")
    print(f"Moedas acumuladas: {estado.moedas}")

    return True


def oferecer_saida(estado: Estado) -> bool:
    """Oferece a saída na entrada."""

    print("\n" + "=" * 32)
    print("    VOCÊ CHEGOU À ENTRADA!")
    print("=" * 32)
    print("\nA saída da masmorra está à sua frente.\n")
    print("1 - Sair da masmorra")
    print("2 - Ainda não")

    if ler_opcao("Escolha: ", 1, 2) == 1:
        return sair_da_masmorra(estado)

    return False


def anunciar_saida_liberada() -> None:
    """Avisa que o chefe foi derrotado e que o caminho de volta está aberto."""

    print("\n" + "=" * 32)
    print("       BOSS DERROTADO!")
    print("=" * 32)
    print("\nA saída da masmorra foi liberada!")
    print(f"Volte até a entrada (sala {SALA_ENTRADA}) para escapar.")


def encerrar_derrota(estado: Estado, jogador: Player) -> bool:
    """Encerra a partida por derrota e reinicia o estado."""

    print("Sua partida foi encerrada.")
    print(
        f"Você chegou até a sala {estado.sala_atual} "
        f"com {estado.moedas} moedas."
    )

    estado.reiniciar_partida(jogador)
    return True


def retornar_entrada(estado: Estado, jogador: Player) -> bool:
    """Leva o jogador de volta à entrada depois que o chefe foi derrotado."""

    if estado.sala_atual <= SALA_ENTRADA:
        return oferecer_saida(estado)

    salas_disponiveis = random.randint(1, LIMITE_DE_SALAS)

    for _ in range(salas_disponiveis):
        estado.sala_atual -= 1

        print(f"\nSala {estado.sala_atual}: você segue de volta à entrada.")

        if estado.sala_atual <= SALA_ENTRADA:
            return oferecer_saida(estado)

        if not chamar_evento(estado, jogador) or jogador.vida <= 0:
            return encerrar_derrota(estado, jogador)

    return False


def explorar_sala(estado: Estado, jogador: Player) -> bool:
    """Explora salas ou retorna à entrada após derrotar o chefe."""

    if estado.vitoria:
        print("A partida já foi encerrada.")
        return True

    if estado.chefe_derrotado:
        return retornar_entrada(estado, jogador)

    salas_disponiveis = random.randint(1, LIMITE_DE_SALAS)

    for _ in range(salas_disponiveis):
        print(f"\nSala {estado.sala_atual}:")

        escolher_porta()

        chefe_ja_derrotado = estado.chefe_derrotado

        if not chamar_evento(estado, jogador) or jogador.vida <= 0:
            return encerrar_derrota(estado, jogador)

        if estado.chefe_derrotado and not chefe_ja_derrotado:
            anunciar_saida_liberada()
            return False

        if estado.sala_atual >= SALA_FINAL:
            return False

        estado.sala_atual += 1

        print("Explorando salas.", end="\r", flush=True)
        sleep(0.5)
        print("Explorando salas..", end="\r", flush=True)
        sleep(0.5)
        print("Explorando salas...", flush=True)

    return False


def iniciar_jogo(estado: Estado, jogador: Player) -> None:
    """Inicia uma partida e permite explorar ou voltar ao menu."""

    if not estado.logado:
        print("Realize o login para iniciar o jogo.")
        return

    estado.reiniciar_partida(jogador)

    print("Você acordou em uma masmorra.")
    print("Encontre uma maneira de escapar.")

    while True:
        print("\n1 - Explorar a masmorra")
        print("2 - Mostrar inventário")
        print("3 - Voltar ao menu inicial")

        if estado.chefe_derrotado and estado.sala_atual > SALA_ENTRADA:
            print(
                f"(Retorne à entrada da masmorra. "
                f"Sala atual: {estado.sala_atual})"
            )

        maior_opcao = 3

        if estado.chefe_derrotado and estado.sala_atual <= SALA_ENTRADA:
            print("4 - Sair da masmorra")
            maior_opcao = 4

        opcao = ler_opcao("Escolha uma opção: ", 1, maior_opcao)

        if opcao == 1:
            if explorar_sala(estado, jogador):
                print("Voltando para o menu inicial...")
                sleep(1)
                return

        elif opcao == 2:
            ver_inventario(estado, jogador)

        elif opcao == 4:
            if sair_da_masmorra(estado):
                print("Voltando para o menu inicial...")
                sleep(1)
                return

        elif opcao == 3:
            print("Voltando para o menu inicial", end="\r", flush=True)
            sleep(0.5)
            print("Voltando para o menu inicial..", end="\r", flush=True)
            sleep(0.5)
            print("Voltando para o menu inicial...", flush=True)
            sleep(0.5)
            return
