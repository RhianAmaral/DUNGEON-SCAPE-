"""Classes que representam as entidades do jogo."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Inimigo:
    """Representa um inimigo encontrado na masmorra."""

    vida: float
    ataque: float
    defesa: float = 0.0
    interacoes: tuple[str, ...] = ("lutar", "fugir", "usar item")
    chefe: bool = False

    def atacar_player(self, jogador: Player) -> None:
        """Ataca o jogador, considerando o valor de sua defesa."""

        dano = max(1, int(self.ataque - jogador.defesa))
        jogador.vida = int(jogador.vida - dano)


@dataclass
class Player:
    """Representa o jogador e seus atributos de combate."""

    vida: float
    ataque: float
    defesa: float

    def atacar_inimigo(self, inimigo: Inimigo) -> None:
        # O dano é o ataque do jogador menos a defesa do inimigo.
        # Sempre causa pelo menos 1 de dano, para a luta sempre terminar.

        dano = max(1, int(self.ataque - inimigo.defesa))
        inimigo.vida = int(inimigo.vida - dano)


@dataclass
class Item:
    """Representa um item que pode ser encontrado."""

    tipo: str
    atk: float
    dfs: float
    cura: float = 0
    interacoes: tuple[str, ...] = ("pegar", "descartar")
