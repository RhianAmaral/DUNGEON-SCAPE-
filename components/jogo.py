
"""Fluxo de uma partida: exploração das salas e menu da partida."""

# Importa o módulo usado para sortear a quantidade de salas.
import random

# Importa o recurso utilizado para criar pausas na execução.
from time import sleep

# Importa o limite de salas e a sala final definidos nas configurações do jogo.
from .config import LIMITE_DE_SALAS, SALA_FINAL

# Importa a classe que armazena o estado atual do jogo.
from .estado import Estado

# Importa a função responsável por executar os eventos da exploração.
from .eventos import chamar_evento

# Importa a função responsável por ler e validar as opções do jogador.
from .entrada import ler_opcao

# Importa a função que exibe o inventário do jogador.
from .inventario import ver_inventario

# Importa a classe que representa o jogador.
from .modelos import Player


def escolher_porta() -> int:
    """Permite ao jogador escolher uma das três portas."""

    # Exibe os caminhos disponíveis na sala.
    print("\nEscolha seu caminho:")
    print("[1] Porta à esquerda")
    print("[2] Caminho à frente")
    print("[3] Porta à direita")

    # Solicita uma opção entre 1 e 3.
    return ler_opcao("Escolha uma porta: ", 1, 3)


def sair_da_masmorra(estado: Estado) -> bool:
    """Registra a vitória, mas só se o chefe final já foi derrotado."""

    # Impede o uso da saída enquanto o chefe estiver vivo.
    if not estado.chefe_derrotado:
        print("A saída está bloqueada. Derrote o chefe final primeiro.")
        return False

    estado.vitoria = True

    print("\n" + "=" * 32)
    print("    VOCÊ ESCAPOU DA MASMORRA!")
    print("=" * 32)
    print(f"Você derrotou o chefe final e atravessou as {SALA_FINAL} salas.")
    print(f"Moedas acumuladas: {estado.moedas}")

    return True


def oferecer_saida(estado: Estado) -> bool:
    """Anuncia a saída desbloqueada. Retorna True se o jogador decidir sair."""

    print("\n" + "=" * 32)
    print("       CHEFE DERROTADO!")
    print("=" * 32)
    print("\nA saída da masmorra foi desbloqueada!\n")
    print("1 - Sair da masmorra")
    print("2 - Continuar explorando")

    # Solicita uma opção válida entre 1 e 2.
    if ler_opcao("Escolha: ", 1, 2) == 1:
        return sair_da_masmorra(estado)

    return False


def explorar_sala(estado: Estado, jogador: Player) -> bool:
    """Explora uma quantidade aleatória de salas.

    Retorna True se a partida terminou (vitória ou derrota) e False caso
    contrário.
    """

    # Impede novas ações depois que a partida foi vencida.
    if estado.vitoria:
        print("A partida já foi encerrada.")
        return True

    # Sorteia a quantidade de salas que serão exploradas nesta rodada.
    salas_disponiveis = random.randint(1, LIMITE_DE_SALAS)

    # Percorre a quantidade de salas sorteada.
    for _ in range(salas_disponiveis):

        # Informa ao jogador qual sala está sendo explorada.
        print(f"\nSala {estado.sala_atual}:")

        # Permite ao jogador escolher um dos caminhos disponíveis.
        escolher_porta()

        # Guarda se o chefe já estava derrotado antes deste evento.
        chefe_ja_derrotado = estado.chefe_derrotado

        # Executa um evento relacionado à exploração da sala.
        # A derrota do jogador tem prioridade sobre qualquer outra condição.
        if not chamar_evento(estado, jogador) or jogador.vida <= 0:
            print("Sua partida foi encerrada.")
            print(
                f"Você chegou até a sala {estado.sala_atual} "
                f"com {estado.moedas} moedas."
            )
            estado.reiniciar_partida(jogador)
            return True

        # O chefe acabou de ser derrotado: a saída é oferecida ao jogador.
        if estado.chefe_derrotado and not chefe_ja_derrotado:
            # Se ele escolher continuar, a rodada termina sem encerrar a partida.
            return oferecer_saida(estado)

        # A masmorra tem SALA_FINAL salas: o jogador não avança além da última.
        if estado.sala_atual >= SALA_FINAL:
            return False

        # Avança para a próxima sala.
        estado.sala_atual += 1

        # Exibe uma animação simples para representar a exploração.
        print("Explorando salas.", end="\r", flush=True)
        sleep(0.5)
        print("Explorando salas..", end="\r", flush=True)
        sleep(0.5)
        print("Explorando salas...", flush=True)

    # Nenhuma vitória nem derrota nesta rodada: a partida continua.
    return False


def iniciar_jogo(estado: Estado, jogador: Player) -> None:
    """Inicia uma partida e permite explorar ou voltar ao menu."""

    # Impede que a partida comece se o jogador não estiver conectado.
    if not estado.logado:
        print("Realize o login para iniciar o jogo.")
        return

    # Reinicia o progresso e os atributos da partida.
    estado.reiniciar_partida(jogador)

    # Apresenta a situação inicial da história.
    print("Você acordou em uma masmorra.")
    print("Encontre uma maneira de escapar.")

    # Mantém o menu da partida ativo até o jogador escolher voltar.
    while True:
        print("\n1 - Explorar a masmorra")
        print("2 - Mostrar inventário")
        print("3 - Voltar ao menu inicial")

        # A opção de saída só existe depois que o chefe foi derrotado.
        maior_opcao = 3
        if estado.chefe_derrotado:
            print("4 - Sair da masmorra")
            maior_opcao = 4

        # Solicita uma opção válida do menu.
        opcao = ler_opcao("Escolha uma opção: ", 1, maior_opcao)

        # Executa a ação correspondente à opção escolhida.
        if opcao == 1:
            # Se a partida terminou (vitória ou derrota), volta ao menu inicial.
            if explorar_sala(estado, jogador):
                print("Voltando para o menu inicial...")
                sleep(1)
                return

        elif opcao == 2:
            ver_inventario(estado, jogador)

        elif opcao == 4:
            # Registra a vitória e encerra a partida.
            if sair_da_masmorra(estado):
                print("Voltando para o menu inicial...")
                sleep(1)
                return

        elif opcao == 3:
            # Exibe uma animação antes de retornar ao menu inicial.
            print("Voltando para o menu inicial", end="\r", flush=True)
            sleep(0.5)
            print("Voltando para o menu inicial..", end="\r", flush=True)
            sleep(0.5)
            print("Voltando para o menu inicial...", flush=True)
            sleep(0.5)
            return
