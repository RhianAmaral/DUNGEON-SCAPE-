
"""Sistema de loja do Dungeon Scape."""

from .entrada import ler_opcao
from .inventario import pegar_item
from .estado import Estado
from .modelos import Item

CATALOGO = [
    ("Poção pequena", 40, 0, 0, 30),
    ("Poção grande", 75, 0, 0, 60),
    ("Espada de ferro", 120, 10, 0, 0),
    ("Escudo reforçado", 100, 0, 8, 0),
]


def abrir_loja(estado: Estado) -> None:
    """Abre a loja e permite comprar itens."""

    while True:
        print("\n" + "=" * 35)
        print("         LOJA DA MASMORRA")
        print("=" * 35)

        print(f"Suas moedas: {estado.moedas}\n")

        for numero, produto in enumerate(CATALOGO, start=1):
            nome, preco, atk, dfs, cura = produto

            print(f"[{numero}] {nome} - {preco} moedas")

            if cura > 0:
                print(f"    Recupera {cura} pontos de vida.")

            if atk > 0:
                print(f"    Ataque: +{atk}")

            if dfs > 0:
                print(f"    Defesa: +{dfs}")

            print("=" * 35)

        print("[0] Sair da loja")

        opcao = ler_opcao("Escolha um produto: ", 0, len(CATALOGO))

        if opcao == 0:
            print("Você saiu da loja.")
            return

        nome, preco, atk, dfs, cura = CATALOGO[opcao - 1]

        if estado.moedas < preco:
            print("\nVocê não tem moedas suficientes.")
            continue

        item = Item(tipo=nome, atk=atk, dfs=dfs, cura=cura)

        pegar_item(estado, item)

        estado.moedas -= preco

        print(f"Compra realizada: {nome}!")
        print(f"Moedas restantes: {estado.moedas}")
