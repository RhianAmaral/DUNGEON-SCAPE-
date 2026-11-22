
"""Gerenciamento do inventário do jogador."""

# Importa a função responsável por ler e validar as opções do jogador.
from .entrada import ler_opcao

# Importa a classe que armazena o estado atual do jogo.
from .estado import Estado

# Importa a classe que representa os itens do jogo.
from .modelos import Item


def pegar_item(estado: Estado, item: Item) -> None:
    """Adiciona o item encontrado ao inventário."""

    estado.inventario.append(item)
    print(f"Item do tipo '{item.tipo}' adicionado ao inventário.")


def descartar_item(estado: Estado) -> None:
    """Permite descartar um item do inventário."""

    if not estado.inventario:
        print("Seu inventário está vazio!")
        return

    # Percorre os itens e exibe seus atributos.
    for numero, item in enumerate(estado.inventario, start=1):
        print(f"[{numero}] Tipo: {item.tipo}")
        print(f"    Ataque: {item.atk}")
        print(f"    Defesa: {item.dfs}")
        print(f"    Cura: {item.cura}")
        print("-" * 30)

    # Solicita qual item o jogador deseja descartar.
    opcao = ler_opcao(
        "Qual item deseja descartar? ", 1, len(estado.inventario)
    )

    # Remove o item escolhido da lista.
    item_descartado = estado.inventario.pop(opcao - 1)

    print(f"Você descartou: {item_descartado.tipo}")


def ver_inventario(estado: Estado) -> None:
    """Exibe o inventário e suas opções."""

    print("\n" + "=" * 30)
    print("          INVENTÁRIO")
    print("=" * 30)

    # Verifica se o inventário está vazio.
    if not estado.inventario:
        print("Seu inventário está vazio!")
        return

    # Percorre os itens e exibe seus atributos.
    for numero, item in enumerate(estado.inventario, start=1):
        print(f"[{numero}] Tipo: {item.tipo}")
        print(f"    Ataque: {item.atk}")
        print(f"    Defesa: {item.dfs}")
        print(f"    Cura: {item.cura}")
        print("-" * 30)

    print("\n1 - Descartar item")
    print("2 - Voltar")

    # Solicita uma opção entre descartar e voltar.
    opcao = ler_opcao("Escolha uma opção: ", 1, 2)

    if opcao == 1:
        descartar_item(estado)

    elif opcao == 2:
        return
