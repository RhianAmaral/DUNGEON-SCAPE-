
"""Estado compartilhado do jogo (substitui as variáveis globais)."""

from dataclasses import dataclass, field

from .config import SALA_ENTRADA
from .modelos import Item, Player


@dataclass
class Estado:
    """Armazena tudo o que muda durante a execução do jogo."""

    contas: dict[str, str] = field(default_factory=dict)
    logado: bool = False
    usuario: str = ""
    tick: int = 0
    inventario: list[Item] = field(default_factory=list)
    sala_atual: int = SALA_ENTRADA
    vida_maxima: int = 100
    vida: int = 100
    ataque_base: int = 10
    defesa_base: int = 0
    moedas: int = 0
    arma_equipada: Item | None = None
    armadura_equipada: Item | None = None
    chefe_derrotado: bool = False
    vitoria: bool = False

    def reiniciar_partida(self, jogador: Player | None = None) -> None:
        """Reinicia o progresso e os atributos do jogador."""

        self.tick = 0
        self.inventario.clear()
        self.sala_atual = SALA_ENTRADA
        self.vida = self.vida_maxima
        self.ataque_base = 10
        self.defesa_base = 0
        self.moedas = 0
        self.arma_equipada = None
        self.armadura_equipada = None
        self.chefe_derrotado = False
        self.vitoria = False

        if jogador is not None:
            jogador.vida = self.vida_maxima
            jogador.ataque = self.ataque_base
            jogador.defesa = self.defesa_base
