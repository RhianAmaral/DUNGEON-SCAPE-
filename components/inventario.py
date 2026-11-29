
"""Gerenciamento do inventário do jogador."""

# Importa a função que usa poções (a mesma do combate).
from .combate import usar_item

# Importa a função responsável por ler e validar as opções do jogador.
from .entrada import ler_opcao

# Importa a classe que armazena o estado atual do jogo.
from .estado import Estado

# Importa a classe que representa os itens do jogo.
from .modelos import Item, Player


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


def atualizar_atributos(estado: Estado, jogador: Player) -> None:
    """Atualiza os atributos conforme os equipamentos utilizados."""

    if estado.arma_equipada is not None:
        jogador.ataque = estado.arma_equipada.atk
    else:
        jogador.ataque = estado.ataque_base

    if estado.armadura_equipada is not None:
        jogador.defesa = estado.armadura_equipada.dfs
    else:
        jogador.defesa = estado.defesa_base


def exibir_equipamentos(estado: Estado) -> None:
    """Mostra a arma e a armadura atualmente equipadas."""

    print("\n=== EQUIPAMENTOS UTILIZADOS ===")

    if estado.arma_equipada:
        print(
            f"Arma: {estado.arma_equipada.tipo} "
            f"({estado.arma_equipada.atk} de ataque)"
        )
    else:
        print("Arma: Nenhuma")

    if estado.armadura_equipada:
        print(
            f"Armadura: {estado.armadura_equipada.tipo} "
            f"({estado.armadura_equipada.dfs} de defesa)"
        )
    else:
        print("Armadura: Nenhuma")


def equipar_item(estado: Estado, jogador: Player) -> None:
    """Equipa uma arma ou armadura e devolve o equipamento anterior."""

    itens_equipaveis = [
        (indice, item)
        for indice, item in enumerate(estado.inventario)
        if item.atk > 0 or item.dfs > 0
    ]

    if not itens_equipaveis:
        print("Você não possui armas ou armaduras no inventário.")
        return

    print("\n=== EQUIPAMENTOS DISPONÍVEIS ===")
    for numero, (_, item) in enumerate(itens_equipaveis, start=1):
        if item.atk > 0:
            print(f"[{numero}] {item.tipo} - Ataque: +{item.atk}")
        else:
            print(f"[{numero}] {item.tipo} - Defesa: +{item.dfs}")

    opcao = ler_opcao("Qual equipamento deseja equipar? ", 1, len(itens_equipaveis))
    indice, item = itens_equipaveis[opcao - 1]

    # Define o espaço correspondente ao tipo de equipamento.
    if item.atk > 0:
        equipamento_anterior = estado.arma_equipada
        estado.arma_equipada = item
    else:
        equipamento_anterior = estado.armadura_equipada
        estado.armadura_equipada = item

    # Retira o novo equipamento do inventário.
    estado.inventario.pop(indice)

    # Devolve o equipamento substituído ao inventário.
    if equipamento_anterior is not None:
        estado.inventario.append(equipamento_anterior)
        print(f"{equipamento_anterior.tipo} voltou ao inventário.")

    atualizar_atributos(estado, jogador)
    print(f"{item.tipo} equipado com sucesso!")
    print(f"Ataque: {jogador.ataque} | Defesa: {jogador.defesa}")


def desequipar_item(estado: Estado, jogador: Player) -> None:
    """Desequipa um item e o devolve ao inventário."""

    equipamentos = []
    if estado.arma_equipada is not None:
        equipamentos.append(("arma", estado.arma_equipada))
    if estado.armadura_equipada is not None:
        equipamentos.append(("armadura", estado.armadura_equipada))

    if not equipamentos:
        print("Você não possui equipamentos utilizados.")
        return

    print("\n=== DESEQUIPAR ===")
    for numero, (categoria, item) in enumerate(equipamentos, start=1):
        print(f"[{numero}] {item.tipo} ({categoria})")

    opcao = ler_opcao("Qual equipamento deseja retirar? ", 1, len(equipamentos))
    categoria, item = equipamentos[opcao - 1]

    if categoria == "arma":
        estado.arma_equipada = None
    else:
        estado.armadura_equipada = None

    estado.inventario.append(item)
    atualizar_atributos(estado, jogador)

    print(f"{item.tipo} foi devolvido ao inventário.")
    print(f"Ataque: {jogador.ataque} | Defesa: {jogador.defesa}")


def ver_inventario(estado: Estado, jogador: Player) -> None:
    """Exibe os itens, equipamentos utilizados e ações do inventário."""

    while True:
        print("\n" + "=" * 30)
        print("          INVENTÁRIO")
        print("=" * 30)

        if not estado.inventario:
            print("Seu inventário está vazio!")
        else:
            for numero, item in enumerate(estado.inventario, start=1):
                print(f"[{numero}] Tipo: {item.tipo}")
                print(f"    Ataque: {item.atk}")
                print(f"    Defesa: {item.dfs}")
                print(f"    Cura: {item.cura}")
                print("-" * 30)

        exibir_equipamentos(estado)
        print(f"\nVida: {jogador.vida}/{estado.vida_maxima} | Moedas: {estado.moedas}")
        print("\n1 - Descartar item")
        print("2 - Equipar arma/armadura")
        print("3 - Desequipar equipamento")
        print("4 - Usar poção")
        print("5 - Voltar")

        opcao = ler_opcao("Escolha uma opção: ", 1, 5)

        if opcao == 1:
            descartar_item(estado)
        elif opcao == 2:
            equipar_item(estado, jogador)
        elif opcao == 3:
            desequipar_item(estado, jogador)
        elif opcao == 4:
            # usar_item não utiliza o inimigo, então fora do combate passamos None.
            usar_item(estado, None, jogador)
        else:
            return
