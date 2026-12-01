"""Regras da partida sem ``print`` nem ``input``.

A tela de jogo (``tela_jogo.py``) usa estas funções. Elas seguem as mesmas
regras dos módulos do modo texto (``eventos.py``, ``combate.py``, ``loja.py``),
só que devolvem os resultados em vez de escrevê-los no terminal.
"""

import random
from dataclasses import dataclass

from .config import SALA_FINAL
from .estado import Estado
from .inventario import atualizar_atributos
from .loja import CATALOGO
from .modelos import Inimigo, Item, Player

NOMES_ITEM = {"arma": "Arma", "armadura": "Armadura", "cura": "Poção de cura"}


# ------------------------------------------------------------------ itens
def nome_item(item: Item) -> str:
    """Nome para exibir (os itens de loot têm apenas o tipo como nome)."""
    return NOMES_ITEM.get(item.tipo, item.tipo)


def categoria(item: Item) -> str:
    """Devolve 'pocao', 'arma', 'armadura' ou 'outro'."""
    if item.cura > 0:
        return "pocao"
    if item.atk > 0:
        return "arma"
    if item.dfs > 0:
        return "armadura"
    return "outro"


def descricao_item(item: Item) -> str:
    if item.cura > 0:
        return f"Recupera {item.cura:g} de vida"
    if item.atk > 0:
        return f"Ataque {item.atk:g}"
    if item.dfs > 0:
        return f"Defesa {item.dfs:g}"
    return ""


def _indice(estado: Estado, item: Item) -> int:
    for i, outro in enumerate(estado.inventario):
        if outro is item:
            return i
    return -1


# ----------------------------------------------------------------- eventos
def sortear_evento(estado: Estado) -> tuple[str, int]:
    """Escolhe o evento da sala. Devolve (tipo, dificuldade).

    Tipos: 'chefe', 'comerciante', 'inimigo', 'loot' e 'puzzle'.
    """
    estado.tick += 1
    dificuldade = estado.tick // 2

    if estado.sala_atual == SALA_FINAL and not estado.chefe_derrotado:
        return "chefe", dificuldade

    if estado.sala_atual % 5 == 0 or random.random() < 0.10:
        return "comerciante", dificuldade

    return random.choice(("inimigo", "loot", "puzzle")), dificuldade


def criar_inimigo(dificuldade: int) -> Inimigo:
    return Inimigo(
        vida=10 + dificuldade,
        ataque=dificuldade * 0.6,
        defesa=2 + dificuldade,
    )


def criar_chefe(dificuldade: int) -> Inimigo:
    return Inimigo(
        vida=30 + dificuldade * 2,
        ataque=5 + dificuldade * 1.2,
        defesa=2 + dificuldade,
        chefe=True,
    )


def criar_loot(dificuldade: int) -> Item:
    tipo = random.choice(("armadura", "arma", "cura"))
    ataque = defesa = cura = 0
    if tipo == "armadura":
        defesa = 3 + dificuldade
    elif tipo == "arma":
        ataque = (7 + dificuldade) * 1.5
    else:
        cura = 50
    return Item(tipo=tipo, atk=ataque, dfs=defesa, cura=cura)


@dataclass
class Puzzle:
    enunciado: str
    resposta: int


def criar_puzzle(dificuldade: int) -> Puzzle:
    operacao = random.choice(("+", "-", "*"))
    limite = 10 + dificuldade * 5
    a = random.randint(1, limite)
    b = random.randint(1, limite)

    if operacao == "+":
        resposta = a + b
    elif operacao == "-":
        a, b = max(a, b), min(a, b)
        resposta = a - b
    else:
        resposta = a * b

    simbolo = "×" if operacao == "*" else operacao
    return Puzzle(f"{a} {simbolo} {b}", resposta)


def recompensa_puzzle(dificuldade: int) -> int:
    if dificuldade <= 1:
        return 10
    if dificuldade <= 3:
        return 20
    return 35


def recompensa_inimigo(inimigo: Inimigo) -> int:
    dificuldade = max(0, round(inimigo.defesa - 2))
    if dificuldade <= 1:
        return 15
    if dificuldade <= 3:
        return 25
    return 40


# ------------------------------------------------------------------ combate
@dataclass
class ResultadoRodada:
    dano_causado: int
    dano_recebido: int
    inimigo_morreu: bool
    jogador_morreu: bool


def rodada(estado: Estado, jogador: Player, inimigo: Inimigo) -> ResultadoRodada:
    """O jogador ataca; se o inimigo sobreviver, ele revida."""
    vida_inimigo = inimigo.vida
    jogador.atacar_inimigo(inimigo)
    causado = int(vida_inimigo - inimigo.vida)

    if inimigo.vida <= 0:
        return ResultadoRodada(causado, 0, True, False)

    vida_jogador = jogador.vida
    inimigo.atacar_player(jogador)
    recebido = int(vida_jogador - jogador.vida)
    estado.vida = jogador.vida

    return ResultadoRodada(causado, recebido, False, jogador.vida <= 0)


def tentar_fuga(inimigo: Inimigo) -> tuple[bool, str]:
    if inimigo.chefe:
        return False, "Não há como fugir do chefe final!"
    if random.randint(1, 100) <= 70:
        return True, "Você conseguiu fugir!"
    return False, "Você não conseguiu fugir!"


# --------------------------------------------------------------- inventário
def pegar_item(estado: Estado, item: Item) -> None:
    estado.inventario.append(item)


def descartar_item(estado: Estado, item: Item) -> str:
    indice = _indice(estado, item)
    if indice >= 0:
        estado.inventario.pop(indice)
    return f"Você descartou: {nome_item(item)}."


def usar_pocao(estado: Estado, jogador: Player, item: Item) -> tuple[bool, str]:
    if item.cura <= 0:
        return False, "Esse item não é uma poção de cura!"
    if jogador.vida >= estado.vida_maxima:
        return False, "Sua vida está cheia!"

    antes = jogador.vida
    jogador.vida = min(jogador.vida + item.cura, estado.vida_maxima)
    estado.vida = jogador.vida
    descartar_item(estado, item)
    return True, f"Você recuperou {int(jogador.vida - antes)} pontos de vida!"


def equipar_item(estado: Estado, jogador: Player, item: Item) -> str:
    """Equipa uma arma ou armadura e devolve o equipamento anterior à mochila."""
    indice = _indice(estado, item)
    if indice < 0:
        return ""

    if item.atk > 0:
        anterior = estado.arma_equipada
        estado.arma_equipada = item
    else:
        anterior = estado.armadura_equipada
        estado.armadura_equipada = item

    estado.inventario.pop(indice)
    if anterior is not None:
        estado.inventario.append(anterior)

    atualizar_atributos(estado, jogador)
    return f"{nome_item(item)} equipado!"


def desequipar_item(estado: Estado, jogador: Player, qual: str) -> str:
    """``qual`` é 'arma' ou 'armadura'."""
    if qual == "arma":
        item, estado.arma_equipada = estado.arma_equipada, None
    else:
        item, estado.armadura_equipada = estado.armadura_equipada, None

    if item is None:
        return ""

    estado.inventario.append(item)
    atualizar_atributos(estado, jogador)
    return f"{nome_item(item)} voltou para a mochila."


# --------------------------------------------------------------------- loja
def comprar(estado: Estado, indice: int) -> tuple[bool, str]:
    nome, preco, atk, dfs, cura = CATALOGO[indice]
    if estado.moedas < preco:
        return False, "Você não tem moedas suficientes."

    estado.moedas -= preco
    pegar_item(estado, Item(tipo=nome, atk=atk, dfs=dfs, cura=cura))
    return True, f"Compra realizada: {nome}!"
