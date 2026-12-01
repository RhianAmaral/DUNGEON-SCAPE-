"""Tela de jogo: a partida acontece aqui, dentro da mesma janela do menu.

Fluxo de uma partida:

* **Exploração** - o jogador escolhe uma das três portas (clique ou teclas 1, 2, 3).
* Cada porta leva a um evento sorteado: inimigo, tesouro, enigma ou comerciante.
  Na última sala o chefe final aparece obrigatoriamente.
* O inventário (tecla I) permite equipar, usar poções e descartar itens.
* A tecla Esc abre o menu de pausa.

As regras ficam em ``motor.py``; este arquivo cuida só do desenho e dos eventos.
Todas as medidas abaixo foram pensadas para a imagem de referência
(1518 x 1036) e são multiplicadas pela escala da janela (``self.px``).
"""

import tkinter as tk
from tkinter import font as tkfont

from . import motor
from .comoJogar import TEXTO_COMO_JOGAR, TITULO_COMO_JOGAR
from .config import SALA_FINAL
from .loja import CATALOGO
from .tema import (
    COR_BORDA,
    COR_BOTAO,
    COR_BOTAO_HOVER,
    COR_ERRO,
    COR_FUNDO,
    COR_OURO,
    COR_SUCESSO,
    COR_TEXTO,
    COR_TEXTO_APAGADO,
    COR_TEXTO_SEL,
    COR_VERMELHO,
    COR_VERMELHO_HOVER,
    PASTA_ASSETS,
)

# ----------------------------------------------------------------- layout
ALTURA_HUD = 92
PAINEL = (40, 790, 1478, 1010)  # caixa de texto e botões, na parte de baixo

PORTAS = (
    # (centro x, largura da porta, rótulo)
    (285, 290, "Porta à esquerda"),
    (759, 350, "Caminho à frente"),
    (1233, 290, "Porta à direita"),
)

CENTRO_X = 759
CENTRO_CENA_Y = 470  # centro dos sprites (inimigo, baú, enigma...)

SPRITES = ("spr_inimigo", "spr_chefe", "spr_bau", "spr_enigma", "spr_comerciante")
ICONES = ("ico_pocao", "ico_arma", "ico_armadura", "ico_moeda", "ico_vida")

TECLAS_EQUIVALENTES = {"kp_enter": "return"}


def _num(valor: float) -> str:
    return f"{valor:g}"


class TelaJogo:
    """Tela da partida. É criada por ``JanelaInicial.iniciar``."""

    def __init__(self, janela) -> None:
        self.j = janela
        self.root = janela.root
        self.estado = janela.estado
        self.jogador = janela.jogador
        self.largura = janela.largura
        self.altura = janela.altura
        self.escala = janela.escala

        self._vivo = True
        self._contador = 0
        self._ocupado = False  # bloqueia entradas durante animações
        self._modal = False
        self._modo = "explorar"
        self._atalhos: dict[str, callable] = {}
        self._atalhos_modal: dict[str, callable] = {}
        self._ao_fechar_modal = None
        self._zonas: list[tuple] = []
        self._zona_atual: int | None = None
        self._widgets: list[tk.Widget] = []
        self._ids_texto: tuple = ()
        self._id_digitacao = None

        self.inimigo = None
        self.inimigo_vida_max = 1
        self.dificuldade = 0
        self.item_atual = None
        self.puzzle = None
        self.entrada = None
        self._id_sprite = None
        self._rotulos: list[int] = []

        self._criar_fontes()
        self._carregar_imagens()

        self.canvas = tk.Canvas(
            self.root,
            width=self.largura,
            height=self.altura,
            bg=COR_FUNDO,
            highlightthickness=0,
            bd=0,
        )

    # ------------------------------------------------------------ preparação
    def px(self, valor: float) -> int:
        return round(valor * self.escala)

    def _criar_fontes(self) -> None:
        familia = self.j.familia

        def criar(tamanho: float, negrito: bool = False, minimo: int = 11) -> tkfont.Font:
            return tkfont.Font(
                family=familia,
                size=-max(minimo, self.px(tamanho)),
                weight="bold" if negrito else "normal",
            )

        self.f_pequeno = criar(20)
        self.f_texto = criar(25)
        self.f_texto_peq = criar(22)
        self.f_botao = criar(25, True)
        self.f_hud = criar(26, True)
        self.f_hud_grande = criar(36, True, 16)
        self.f_titulo = criar(40, True, 18)
        self.f_titulo_painel = criar(22, True)
        self.f_gigante = criar(70, True, 26)
        self.f_flutuante = criar(48, True, 20)
        self.f_equacao = criar(70, True, 26)
        self.f_entrada = criar(34, True, 16)

    def _carregar_imagens(self) -> None:
        # As referências precisam ficar guardadas, senão o tkinter as apaga.
        def abrir(nome: str) -> tk.PhotoImage:
            return tk.PhotoImage(file=str(PASTA_ASSETS / f"{nome}_{self.largura}.png"))

        self.img = {"jogo_corredor": abrir("jogo_corredor"), "jogo_camara": abrir("jogo_camara")}
        for nome in SPRITES + ICONES:
            self.img[nome] = abrir(nome)

    # -------------------------------------------------------- ciclo de vida
    def mostrar(self) -> None:
        self.canvas.pack()
        self.canvas.bind("<Motion>", self._ao_mover)
        self.canvas.bind("<Leave>", self._ao_sair)
        self.canvas.bind("<Button-1>", self._ao_clicar)
        self.root.bind("<Key>", self._ao_tecla)
        self._nova_partida()

    def sair_para_menu(self) -> None:
        """Fecha a tela de jogo e devolve o controle ao menu inicial."""
        self._vivo = False
        self._parar_digitacao()
        self.root.unbind("<Key>")
        self.canvas.destroy()
        self.j.voltar_ao_menu()

    def _depois(self, ms: int, funcao):
        def executar() -> None:
            if self._vivo:
                funcao()

        return self.root.after(ms, executar)

    def _nova_partida(self) -> None:
        self.estado.reiniciar_partida(self.jogador)
        self._ocupado = False
        self._modal = False
        self._ao_fechar_modal = None
        self.canvas.delete("modal")
        self._atualizar_hud()
        self._ir_para_exploracao(
            ["Você acordou em uma masmorra.", "Encontre uma maneira de escapar."]
        )

    # ------------------------------------------------------- desenho básico
    def _texto(self, x, y, texto, fonte, cor=COR_TEXTO, anchor="center", tags=(), largura=0, sombra=True, justify="left"):
        """Escreve um texto com sombra. Devolve os ids (sombra primeiro)."""
        ids = []
        if sombra:
            deslocamento = max(1, self.px(2))
            ids.append(
                self.canvas.create_text(
                    x + deslocamento,
                    y + deslocamento,
                    text=texto,
                    font=fonte,
                    fill="#000000",
                    anchor=anchor,
                    width=largura,
                    justify=justify,
                    tags=tags,
                )
            )
        ids.append(
            self.canvas.create_text(
                x, y, text=texto, font=fonte, fill=cor, anchor=anchor, width=largura, justify=justify, tags=tags
            )
        )
        return tuple(ids)

    def _botao(
        self,
        x0,
        y0,
        x1,
        y1,
        rotulo,
        comando,
        camada="painel",
        principal=False,
        ativo=True,
        fonte=None,
    ) -> None:
        """Botão medieval (retângulo de cantos cortados) com efeito de passar o mouse."""
        c = self.canvas
        self._contador += 1
        tag = f"botao{self._contador}"
        corte = max(4, self.px(11))
        pontos = [
            x0 + corte, y0, x1 - corte, y0, x1, y0 + corte, x1, y1 - corte,
            x1 - corte, y1, x0 + corte, y1, x0, y1 - corte, x0, y0 + corte,
        ]
        if not ativo:
            fundo, borda, cor_texto, hover = "#17110d", "#3a2b18", COR_TEXTO_APAGADO, "#17110d"
        elif principal:
            fundo, borda, cor_texto, hover = COR_VERMELHO, COR_OURO, COR_TEXTO_SEL, COR_VERMELHO_HOVER
        else:
            fundo, borda, cor_texto, hover = COR_BOTAO, COR_BORDA, COR_TEXTO, COR_BOTAO_HOVER

        grupo = (camada, tag)
        poligono = c.create_polygon(pontos, fill=fundo, outline=borda, width=2, tags=grupo)
        c.create_text(
            (x0 + x1) / 2,
            (y0 + y1) / 2,
            text=rotulo,
            font=fonte or self.f_botao,
            fill=cor_texto,
            tags=grupo,
        )
        if not ativo:
            return

        def acionar(_evento) -> None:
            if self._ocupado or (camada == "modal") != self._modal:
                return
            comando()

        c.tag_bind(tag, "<Enter>", lambda _e: (c.itemconfigure(poligono, fill=hover), c.config(cursor="hand2")))
        c.tag_bind(tag, "<Leave>", lambda _e: (c.itemconfigure(poligono, fill=fundo), c.config(cursor="")))
        c.tag_bind(tag, "<Button-1>", acionar)

    def _reordenar(self) -> None:
        """Mantém a ordem das camadas: cena < HUD < painel < modal < efeitos."""
        for camada in ("hud", "painel", "modal", "float", "transicao"):
            self.canvas.tag_raise(camada)

    def _limpar_widgets(self) -> None:
        for widget in self._widgets:
            widget.destroy()
        self._widgets.clear()
        self.entrada = None

    # ------------------------------------------------------------------ HUD
    def _atualizar_hud(self) -> None:
        c = self.canvas
        px = self.px
        c.delete("hud")
        c.create_rectangle(0, 0, self.largura, px(ALTURA_HUD), fill="#0d0907", outline="", tags="hud")
        c.create_line(0, px(ALTURA_HUD), self.largura, px(ALTURA_HUD), fill=COR_BORDA, width=2, tags="hud")

        # vida
        c.create_image(px(46), px(36), image=self.img["ico_vida"], tags="hud")
        vida_max = self.estado.vida_maxima
        vida = max(0, int(self.jogador.vida))
        fracao = min(1.0, vida / vida_max)
        x0, x1, y0, y1 = px(76), px(400), px(20), px(52)
        c.create_rectangle(x0, y0, x1, y1, fill="#1a0f0c", outline=COR_BORDA, width=2, tags="hud")
        if fracao > 0:
            cor = "#3f9b4a" if fracao > 0.5 else "#d0a030" if fracao > 0.25 else "#c23a2a"
            c.create_rectangle(
                x0 + 2, y0 + 2, x0 + 2 + (x1 - x0 - 4) * fracao, y1 - 2, fill=cor, outline="", tags="hud"
            )
        self._texto((x0 + x1) / 2, (y0 + y1) / 2, f"{vida}/{vida_max}", self.f_pequeno, COR_TEXTO_SEL, tags="hud")
        self._texto(
            x0,
            px(72),
            f"ATQ {_num(self.jogador.ataque)}    DEF {_num(self.jogador.defesa)}",
            self.f_pequeno,
            COR_TEXTO,
            anchor="w",
            tags="hud",
        )

        # sala e jogador
        self._texto(self.largura / 2, px(34), f"SALA {self.estado.sala_atual} / {SALA_FINAL}", self.f_hud_grande, COR_OURO, tags="hud")
        rodape = self.estado.usuario or "Aventureiro"
        if self.estado.chefe_derrotado:
            rodape += "  •  saída liberada"
        self._texto(self.largura / 2, px(72), rodape, self.f_pequeno, COR_TEXTO, tags="hud")

        # moedas e atalhos
        c.create_image(px(950), px(36), image=self.img["ico_moeda"], tags="hud")
        self._texto(px(980), px(36), str(self.estado.moedas), self.f_hud, COR_OURO, anchor="w", tags="hud")
        explorando = self._modo == "explorar"
        self._botao(px(1160), px(20), px(1320), px(68), "Inventário", self._abrir_inventario, ativo=explorando, fonte=self.f_texto_peq)
        self._botao(px(1334), px(20), px(1490), px(68), "Menu", self._abrir_menu, fonte=self.f_texto_peq)
        self._reordenar()

    # --------------------------------------------------------------- painel
    def _painel(self, titulo, linhas, botoes, digitar=False, extras=None) -> None:
        """Caixa de texto inferior.

        ``botoes``: lista de (rótulo, comando, tecla, principal, ativo).
        ``extras``: atalhos de teclado adicionais ({tecla: comando}).
        """
        c = self.canvas
        px = self.px
        c.delete("painel")
        self._parar_digitacao()
        x0, y0, x1, y1 = PAINEL
        c.create_rectangle(px(x0), px(y0), px(x1), px(y1), fill=COR_FUNDO, outline=COR_BORDA, width=3, tags="painel")
        c.create_rectangle(px(x0 + 8), px(y0 + 8), px(x1 - 8), px(y1 - 8), outline="#3a2b18", width=1, tags="painel")
        self._texto(px(84), px(822), titulo, self.f_titulo_painel, COR_OURO, anchor="w", tags="painel")
        c.create_line(px(84), px(846), px(910), px(846), fill=COR_BORDA, tags="painel")

        completo = "\n".join(linhas) if isinstance(linhas, (list, tuple)) else linhas
        self._ids_texto = self._texto(
            px(84), px(862), "" if digitar else completo, self.f_texto, COR_TEXTO_SEL,
            anchor="nw", tags="painel", largura=px(830),
        )
        if digitar:
            self._digitar(completo)

        # botões empilhados na coluna da direita
        n = max(1, len(botoes))
        espaco = 10
        altura = min(58, (188 - (n - 1) * espaco) / n)
        topo = 806 + (188 - (n * altura + (n - 1) * espaco)) / 2
        self._atalhos = {"escape": self._abrir_menu}
        for i, (rotulo, comando, tecla, principal, ativo) in enumerate(botoes):
            y = topo + i * (altura + espaco)
            self._botao(px(960), px(y), px(1440), px(y + altura), rotulo, comando, "painel", principal, ativo)
            if tecla and ativo:
                self._atalhos[tecla] = comando
        if extras:
            self._atalhos.update(extras)
        self._reordenar()

    def _digitar(self, completo: str) -> None:
        """Efeito de máquina de escrever no texto do painel."""
        posicao = [0]

        def passo() -> None:
            posicao[0] += 3
            parcial = completo[: posicao[0]]
            for item in self._ids_texto:
                self.canvas.itemconfigure(item, text=parcial)
            if posicao[0] < len(completo):
                self._id_digitacao = self._depois(14, passo)

        passo()

    def _parar_digitacao(self) -> None:
        if self._id_digitacao is not None:
            self.root.after_cancel(self._id_digitacao)
            self._id_digitacao = None

    # ---------------------------------------------------------------- cenas
    def _cena(self, fundo: str) -> None:
        c = self.canvas
        c.delete("cena")
        c.delete("float")
        self._limpar_widgets()
        self._zonas = []
        self._zona_atual = None
        self._id_sprite = None
        c.create_image(0, 0, anchor="nw", image=self.img[fundo], tags="cena")

    def _sprite(self, nome: str, y=CENTRO_CENA_Y, x=CENTRO_X) -> None:
        self._id_sprite = self.canvas.create_image(
            self.px(x), self.px(y), image=self.img[nome], tags=("cena", "sprite")
        )

    def _placa(self, x, y, largura, altura, tags=("cena",)) -> None:
        px = self.px
        corte = px(10)
        x0, y0, x1, y1 = px(x - largura / 2), px(y - altura / 2), px(x + largura / 2), px(y + altura / 2)
        self.canvas.create_polygon(
            x0 + corte, y0, x1 - corte, y0, x1, y0 + corte, x1, y1 - corte, x1 - corte, y1,
            x0 + corte, y1, x0, y1 - corte, x0, y0 + corte,
            fill="#140e0a", outline=COR_BORDA, width=2, tags=tags,
        )

    def _ir_para_exploracao(self, linhas=None) -> None:
        """Mostra o corredor com as três portas."""
        self._modo = "explorar"
        self.inimigo = None
        self._cena("jogo_corredor")
        px = self.px

        self._rotulos = []
        for indice, (cx, largura, rotulo) in enumerate(PORTAS):
            self._zonas.append(
                (px(cx - largura / 2 - 34), px(190), px(cx + largura / 2 + 34), px(752), indice)
            )
            self._placa(cx, 732, 270, 42)
            ids = self._texto(px(cx), px(732), f"[{indice + 1}] {rotulo}", self.f_pequeno, COR_TEXTO, tags="cena")
            self._rotulos.append(ids[-1])

        if linhas is None:
            linhas = [self._texto_exploracao()]
        botoes = [("[I] Inventário", self._abrir_inventario, "i", False, True)]
        if self.estado.chefe_derrotado:
            botoes.append(("[S] Sair da masmorra", self._vitoria, "s", True, True))
        botoes.append(("[Esc] Menu", self._abrir_menu, "escape", False, True))
        extras = {
            "1": lambda: self._entrar_porta(0),
            "2": lambda: self._entrar_porta(1),
            "3": lambda: self._entrar_porta(2),
        }
        self._painel("EXPLORAÇÃO", linhas, botoes, digitar=True, extras=extras)
        self._atualizar_hud()

    def _texto_exploracao(self) -> str:
        if self.estado.sala_atual == SALA_FINAL and not self.estado.chefe_derrotado:
            return (
                "Uma presença terrível aguarda além destas portas. "
                "O chefe final da masmorra está perto. Escolha seu caminho."
            )
        return "Escolha seu caminho: clique em uma porta ou use as teclas 1, 2 e 3."

    # --------------------------------------------------------- entrada: mouse
    def _porta_em(self, x, y) -> int | None:
        for x0, y0, x1, y1, indice in self._zonas:
            if x0 <= x <= x1 and y0 <= y <= y1:
                return indice
        return None

    def _ao_mover(self, evento) -> None:
        if self._modal or self._ocupado or self._modo != "explorar":
            return
        indice = self._porta_em(evento.x, evento.y)
        if indice == self._zona_atual:
            return
        self._zona_atual = indice
        self.canvas.delete("destaque")
        for rotulo in self._rotulos:
            self.canvas.itemconfigure(rotulo, fill=COR_TEXTO)
        if indice is None:
            self.canvas.config(cursor="")
            return
        cx, largura, _ = PORTAS[indice]
        px = self.px
        self.canvas.config(cursor="hand2")
        self.canvas.create_rectangle(
            px(cx - largura / 2 - 24), px(204), px(cx + largura / 2 + 24), px(700),
            outline=COR_OURO, width=3, tags=("cena", "destaque"),
        )
        self.canvas.itemconfigure(self._rotulos[indice], fill=COR_TEXTO_SEL)
        self._reordenar()

    def _ao_sair(self, _evento) -> None:
        self.canvas.delete("destaque")
        self._zona_atual = None

    def _ao_clicar(self, evento) -> None:
        if self._modal or self._ocupado or self._modo != "explorar":
            return
        indice = self._porta_em(evento.x, evento.y)
        if indice is not None:
            self._entrar_porta(indice)

    # ------------------------------------------------------ entrada: teclado
    def _ao_tecla(self, evento) -> None:
        if self._ocupado:
            return
        tecla = evento.keysym.lower()
        tecla = TECLAS_EQUIVALENTES.get(tecla, tecla)
        if tecla.startswith("kp_") and tecla[3:].isdigit():
            tecla = tecla[3:]

        # Digitando em um campo de texto: só Enter e Esc têm função.
        if isinstance(evento.widget, tk.Entry) and tecla not in ("return", "escape"):
            return

        mapa = self._atalhos_modal if self._modal else self._atalhos
        comando = mapa.get(tecla)
        if comando is not None:
            comando()

    # ------------------------------------------------------------- efeitos
    def _flutuar(self, x, y, texto, cor) -> None:
        ids = self._texto(self.px(x), self.px(y), texto, self.f_flutuante, cor, tags=("float",))

        def passo(k=0) -> None:
            if k >= 18:
                for item in ids:
                    self.canvas.delete(item)
                return
            for item in ids:
                self.canvas.move(item, 0, -self.px(3))
            self._depois(28, lambda: passo(k + 1))

        passo()
        self.canvas.tag_raise("float")

    def _tremer(self, item) -> None:
        if item is None:
            return
        deslocamentos = [8, -16, 16, -16, 8]

        def passo(k=0) -> None:
            if k >= len(deslocamentos):
                return
            self.canvas.move(item, self.px(deslocamentos[k]), 0)
            self._depois(40, lambda: passo(k + 1))

        passo()

    def _piscar(self, cor=COR_ERRO) -> None:
        px = self.px
        moldura = self.canvas.create_rectangle(
            px(6), px(ALTURA_HUD + 6), px(1512), px(PAINEL[1] - 6), outline=cor, width=px(10), tags="float"
        )
        self._depois(160, lambda: self.canvas.delete(moldura))
        self.canvas.tag_raise("float")

    def _transicao(self, depois) -> None:
        """Escurece a cena por um instante e então executa ``depois``."""
        px = self.px
        self._ocupado = True
        self.canvas.create_rectangle(
            0, px(ALTURA_HUD + 2), self.largura, px(PAINEL[1] - 2), fill="#000000", outline="", tags="transicao"
        )
        self._reordenar()

        def concluir() -> None:
            depois()
            self.canvas.delete("transicao")
            self._ocupado = False

        self._depois(220, concluir)

    # ------------------------------------------------------------- portas
    def _entrar_porta(self, indice: int) -> None:
        if self._ocupado or self._modal or self._modo != "explorar":
            return
        self.canvas.delete("destaque")
        self._transicao(self._resolver_sala)

    def _resolver_sala(self) -> None:
        tipo, self.dificuldade = motor.sortear_evento(self.estado)
        if tipo == "chefe":
            self._evento_inimigo(chefe=True)
        elif tipo == "comerciante":
            self._evento_comerciante()
        elif tipo == "inimigo":
            self._evento_inimigo(chefe=False)
        elif tipo == "loot":
            self._evento_loot()
        else:
            self._evento_puzzle()

    def _avancar(self) -> None:
        """Passa para a próxima sala (a última não avança)."""
        if self.estado.sala_atual < SALA_FINAL:
            self.estado.sala_atual += 1
        self._ir_para_exploracao()

    def _continuar(self, rotulo="[1] Continuar") -> list:
        return [(rotulo, self._avancar, "1", True, True)]

    # ------------------------------------------------------------- combate
    def _evento_inimigo(self, chefe: bool) -> None:
        if chefe:
            self.inimigo = motor.criar_chefe(self.dificuldade)
        else:
            self.inimigo = motor.criar_inimigo(self.dificuldade)
        self.inimigo_vida_max = self.inimigo.vida
        self._modo = "combate"
        self._cena("jogo_camara")
        self._sprite("spr_chefe" if chefe else "spr_inimigo")
        self._desenhar_info_inimigo()
        if chefe:
            linhas = ["O chefe final da masmorra apareceu!", "Não há como fugir dele. Lute!"]
        else:
            linhas = ["Um inimigo apareceu!", "O que deseja fazer?"]
        self._painel_combate(linhas, digitar=True)
        self._atualizar_hud()

    def _desenhar_info_inimigo(self) -> None:
        c = self.canvas
        px = self.px
        c.delete("info_inimigo")
        inimigo = self.inimigo
        if inimigo is None:
            return
        nome = "CHEFE DA MASMORRA" if inimigo.chefe else "INIMIGO"
        cor_nome = COR_ERRO if inimigo.chefe else COR_OURO
        self._texto(px(CENTRO_X), px(130), nome, self.f_titulo_painel, cor_nome, tags=("cena", "info_inimigo"))
        x0, x1, y0, y1 = px(CENTRO_X - 200), px(CENTRO_X + 200), px(152), px(178)
        c.create_rectangle(x0, y0, x1, y1, fill="#1a0f0c", outline=COR_BORDA, width=2, tags=("cena", "info_inimigo"))
        vida = max(0, int(inimigo.vida))
        fracao = min(1.0, vida / max(1, self.inimigo_vida_max))
        if fracao > 0:
            c.create_rectangle(
                x0 + 2, y0 + 2, x0 + 2 + (x1 - x0 - 4) * fracao, y1 - 2,
                fill="#b8322a", outline="", tags=("cena", "info_inimigo"),
            )
        self._texto(
            (x0 + x1) / 2, (y0 + y1) / 2, f"{vida}/{int(self.inimigo_vida_max)}",
            self.f_pequeno, COR_TEXTO_SEL, tags=("cena", "info_inimigo"),
        )
        self._texto(
            px(CENTRO_X), px(200), f"ATQ {round(inimigo.ataque)}    DEF {round(inimigo.defesa)}",
            self.f_pequeno, COR_TEXTO, tags=("cena", "info_inimigo"),
        )
        self._reordenar()

    def _painel_combate(self, linhas, digitar=False) -> None:
        chefe = bool(self.inimigo and self.inimigo.chefe)
        botoes = [
            ("[1] Atacar", self._acao_atacar, "1", True, True),
            ("[2] Fugir", self._acao_fugir, "2", False, not chefe),
            ("[3] Usar poção", self._acao_pocao, "3", False, True),
        ]
        self._painel("COMBATE", linhas, botoes, digitar=digitar)

    def _acao_atacar(self) -> None:
        self._rodada([])

    def _acao_fugir(self) -> None:
        fugiu, mensagem = motor.tentar_fuga(self.inimigo)
        if fugiu:
            self._remover_inimigo()
            self._modo = "evento"
            self._painel("COMBATE", [mensagem], self._continuar(), digitar=True)
            self._atualizar_hud()
        else:
            self._rodada([mensagem])

    def _acao_pocao(self) -> None:
        if not any(item.cura > 0 for item in self.estado.inventario):
            self._painel_combate(["Você não tem poções no inventário.", "O que deseja fazer?"])
            return
        self._abrir_inventario(modo="pocao")

    def _rodada(self, linhas_antes: list) -> None:
        """Um turno completo: o jogador ataca e o inimigo revida."""
        if self._ocupado or self.inimigo is None:
            return
        self._ocupado = True
        resultado = motor.rodada(self.estado, self.jogador, self.inimigo)

        # 1) o golpe do jogador
        self._tremer(self._id_sprite)
        self._flutuar(CENTRO_X, 330, f"-{resultado.dano_causado}", COR_OURO)
        self._desenhar_info_inimigo()
        linhas = list(linhas_antes) + [f"Você atacou e causou {resultado.dano_causado} de dano."]

        if resultado.inimigo_morreu:
            self._depois(420, lambda: self._inimigo_derrotado(linhas))
            return

        # 2) o revide do inimigo
        linhas.append(f"O inimigo te atacou e causou {resultado.dano_recebido} de dano.")

        def revide() -> None:
            self._piscar()
            self._flutuar(CENTRO_X, 700, f"-{resultado.dano_recebido}", COR_ERRO)
            self._atualizar_hud()
            self._ocupado = False
            if resultado.jogador_morreu:
                self._game_over()
            else:
                self._painel_combate(linhas)

        self._depois(420, revide)

    def _remover_inimigo(self) -> None:
        self.canvas.delete("sprite")
        self.canvas.delete("info_inimigo")
        self._id_sprite = None

    def _inimigo_derrotado(self, linhas: list) -> None:
        chefe = self.inimigo.chefe
        recompensa = motor.recompensa_inimigo(self.inimigo)
        self.estado.moedas += recompensa
        self._remover_inimigo()
        self._flutuar(CENTRO_X, 440, f"+{recompensa}", COR_OURO)
        linhas += ["Você derrotou o inimigo!", f"Você recebeu {recompensa} moedas!"]
        self._modo = "evento"
        self._ocupado = False
        self._atualizar_hud()

        if chefe:
            self.estado.chefe_derrotado = True
            self._atualizar_hud()
            self._painel("COMBATE", ["Você derrotou o chefe final!", f"Você recebeu {recompensa} moedas!"], [], digitar=False)
            self._ocupado = True
            self._depois(900, self._modal_chefe_derrotado)
            return

        self._painel("COMBATE", linhas, self._continuar(), digitar=False)

    def _modal_chefe_derrotado(self) -> None:
        self._ocupado = False
        self._modal_resultado(
            "CHEFE DERROTADO!",
            ["A saída da masmorra foi desbloqueada!"],
            [
                ("[1] Sair da masmorra", self._vitoria, "1", True),
                ("[2] Continuar explorando", self._continuar_explorando, "2", False),
            ],
            cor_titulo=COR_OURO,
        )

    def _continuar_explorando(self) -> None:
        self._fechar_modal()
        self._ir_para_exploracao()

    # ---------------------------------------------------------------- loot
    def _evento_loot(self) -> None:
        self.item_atual = motor.criar_loot(self.dificuldade)
        self._modo = "evento"
        self._cena("jogo_camara")
        self._sprite("spr_bau", y=400)
        self._cartao_item(self.item_atual, CENTRO_X, 650)
        botoes = [
            ("[1] Pegar", self._pegar_item, "1", True, True),
            ("[2] Descartar", self._descartar_loot, "2", False, True),
        ]
        self._painel("TESOURO", ["Você encontrou um item!", "O que deseja fazer?"], botoes, digitar=True)
        self._atualizar_hud()

    def _icone_item(self, item) -> str:
        return {"pocao": "ico_pocao", "arma": "ico_arma", "armadura": "ico_armadura"}.get(
            motor.categoria(item), "ico_pocao"
        )

    def _cartao_item(self, item, cx, cy) -> None:
        px = self.px
        self._placa(cx, cy, 600, 92)
        self.canvas.create_image(px(cx - 250), px(cy), image=self.img[self._icone_item(item)], tags="cena")
        self._texto(px(cx - 200), px(cy - 17), motor.nome_item(item), self.f_botao, COR_TEXTO_SEL, anchor="w", tags="cena")
        self._texto(px(cx - 200), px(cy + 20), motor.descricao_item(item), self.f_texto_peq, COR_OURO, anchor="w", tags="cena")

    def _pegar_item(self) -> None:
        motor.pegar_item(self.estado, self.item_atual)
        nome = motor.nome_item(self.item_atual)
        self._painel("TESOURO", [f"'{nome}' foi adicionado ao inventário."], self._continuar())

    def _descartar_loot(self) -> None:
        self._painel("TESOURO", ["Você descartou o item."], self._continuar())

    # -------------------------------------------------------------- enigma
    def _evento_puzzle(self) -> None:
        self.puzzle = motor.criar_puzzle(self.dificuldade)
        self._modo = "evento"
        self._cena("jogo_camara")
        self._sprite("spr_enigma", y=330)
        px = self.px
        self._placa(CENTRO_X, 585, 460, 84)
        self._texto(px(CENTRO_X), px(585), f"{self.puzzle.enunciado} = ?", self.f_equacao, COR_OURO, tags="cena")

        self.entrada = tk.Entry(
            self.root,
            font=self.f_entrada,
            justify="center",
            bg="#1d1611",
            fg=COR_TEXTO_SEL,
            insertbackground=COR_TEXTO_SEL,
            relief="flat",
            highlightthickness=2,
            highlightbackground=COR_BORDA,
            highlightcolor=COR_OURO,
        )
        self._widgets.append(self.entrada)
        self.canvas.create_window(
            px(CENTRO_X), px(672), window=self.entrada, width=px(260), height=px(54), tags="cena"
        )
        self.entrada.focus_set()

        botoes = [
            ("[Enter] Responder", self._responder, "return", True, True),
            ("Ignorar o enigma", self._ignorar_enigma, None, False, True),
        ]
        linhas = [f"Você encontrou um enigma (dificuldade {self.dificuldade}).", "Resolva a conta para ganhar moedas."]
        self._painel("ENIGMA", linhas, botoes, digitar=True)
        self._atualizar_hud()

    def _responder(self) -> None:
        if self.entrada is None:
            return
        texto = self.entrada.get().strip()
        try:
            resposta = int(texto)
        except ValueError:
            self._painel_enigma_erro("Digite um número inteiro válido.")
            return

        if resposta == self.puzzle.resposta:
            recompensa = motor.recompensa_puzzle(self.dificuldade)
            self.estado.moedas += recompensa
            self._encerrar_enigma([f"Você acertou!", f"Você ganhou {recompensa} moedas!"])
            self._flutuar(CENTRO_X, 560, f"+{recompensa}", COR_OURO)
        else:
            self._encerrar_enigma([f"Você errou! A resposta correta era {self.puzzle.resposta}."])
            self._piscar()

    def _painel_enigma_erro(self, mensagem: str) -> None:
        botoes = [
            ("[Enter] Responder", self._responder, "return", True, True),
            ("Ignorar o enigma", self._ignorar_enigma, None, False, True),
        ]
        self._painel("ENIGMA", [mensagem], botoes)
        if self.entrada is not None:
            self.entrada.focus_set()

    def _ignorar_enigma(self) -> None:
        self._encerrar_enigma(["Você deixou o enigma para trás."])

    def _encerrar_enigma(self, linhas) -> None:
        self._limpar_widgets()
        self.root.focus_set()
        self._painel("ENIGMA", linhas, self._continuar())
        self._atualizar_hud()

    # ---------------------------------------------------------- comerciante
    def _evento_comerciante(self) -> None:
        self._modo = "evento"
        self._cena("jogo_camara")
        self._sprite("spr_comerciante", y=450)
        self._painel_comerciante(["Você encontrou um comerciante na masmorra!", "Quer ver as mercadorias?"], digitar=True)
        self._atualizar_hud()

    def _painel_comerciante(self, linhas, digitar=False) -> None:
        botoes = [
            ("[1] Ver mercadorias", self._abrir_loja, "1", True, True),
            ("[2] Seguir caminho", self._avancar, "2", False, True),
        ]
        self._painel("COMERCIANTE", linhas, botoes, digitar=digitar)

    # ------------------------------------------------------------- modais
    def _limpar_modal(self) -> None:
        self.canvas.delete("modal")
        self._atalhos_modal = {}

    def _fechar_modal(self) -> None:
        self._limpar_modal()
        self._modal = False
        self._ao_fechar_modal = None
        if self.entrada is not None:
            self.entrada.focus_set()

    def _tentar_fechar_modal(self) -> None:
        if self._ao_fechar_modal is not None:
            self._ao_fechar_modal()

    def _modal_base(self, x0, y0, x1, y1, titulo, fechavel=None) -> None:
        """Desenha a moldura de um modal (limpa o anterior)."""
        self._limpar_modal()
        self._modal = True
        self.root.focus_set()
        self._ao_fechar_modal = fechavel
        px = self.px
        c = self.canvas
        c.create_rectangle(px(x0), px(y0), px(x1), px(y1), fill=COR_FUNDO, outline=COR_OURO, width=3, tags="modal")
        c.create_rectangle(px(x0 + 8), px(y0 + 8), px(x1 - 8), px(y1 - 8), outline=COR_BORDA, width=1, tags="modal")
        self._texto(px((x0 + x1) / 2), px(y0 + 52), titulo, self.f_titulo, COR_OURO, tags="modal")
        c.create_line(px(x0 + 40), px(y0 + 90), px(x1 - 40), px(y0 + 90), fill=COR_BORDA, tags="modal")
        if fechavel is not None:
            self._atalhos_modal["escape"] = fechavel
        self._reordenar()

    def _modal_resultado(self, titulo, linhas, botoes, cor_titulo=COR_OURO, largura=760, fechavel=None,
                         fonte=None, alinhar="center") -> None:
        """Modal de mensagem com botões empilhados. ``botoes``: (rótulo, comando, tecla, principal)."""
        self._limpar_modal()
        self._modal = True
        self.root.focus_set()
        self._ao_fechar_modal = fechavel
        px = self.px
        c = self.canvas
        x0, x1 = CENTRO_X - largura / 2, CENTRO_X + largura / 2
        y0 = 150

        self._texto(px(CENTRO_X), px(y0 + 62), titulo, self.f_gigante if len(titulo) < 16 else self.f_titulo,
                    cor_titulo, tags=("modal", "mc"), largura=px(largura - 60))
        c.create_line(px(x0 + 40), px(y0 + 116), px(x1 - 40), px(y0 + 116), fill=COR_BORDA, tags=("modal", "mc"))

        texto = "\n".join(linhas) if isinstance(linhas, (list, tuple)) else linhas
        if alinhar == "center":
            ids = self._texto(px(CENTRO_X), px(y0 + 142), texto, fonte or self.f_texto, COR_TEXTO_SEL,
                              anchor="n", tags=("modal", "mc"), largura=px(largura - 90), justify="center")
        else:
            ids = self._texto(px(x0 + 46), px(y0 + 142), texto, fonte or self.f_texto, COR_TEXTO_SEL,
                              anchor="nw", tags=("modal", "mc"), largura=px(largura - 90))
        caixa = c.bbox(ids[-1])
        fundo_texto = (caixa[3] / self.escala) if caixa else y0 + 142

        altura_botao, espaco = 60, 14
        topo_botoes = fundo_texto + 36
        fim = topo_botoes + len(botoes) * (altura_botao + espaco) - espaco + 40
        for i, (rotulo, comando, tecla, principal) in enumerate(botoes):
            y = topo_botoes + i * (altura_botao + espaco)
            self._botao(px(x0 + 70), px(y), px(x1 - 70), px(y + altura_botao), rotulo, comando, "modal", principal)
            if tecla:
                self._atalhos_modal[tecla] = comando

        moldura = c.create_rectangle(px(x0), px(y0), px(x1), px(fim), fill=COR_FUNDO, outline=COR_OURO,
                                     width=3, tags="modal")
        c.tag_lower(moldura, "mc")
        if fechavel is not None:
            self._atalhos_modal["escape"] = fechavel
        self._reordenar()

    # ----------------------------------------------------------- menu/pausa
    def _abrir_menu(self) -> None:
        if self._modal or self._ocupado:
            return
        self._modal_resultado(
            "PAUSA",
            ["Voltar ao menu inicial encerra a partida atual."],
            [
                ("[1] Continuar", self._fechar_modal, "1", True),
                ("[2] Como Jogar", self._abrir_como_jogar, "2", False),
                ("[3] Voltar ao menu inicial", self.sair_para_menu, "3", False),
            ],
            fechavel=self._fechar_modal,
        )

    def _abrir_como_jogar(self) -> None:
        self._modal_resultado(
            TITULO_COMO_JOGAR,
            [TEXTO_COMO_JOGAR],
            [("[1] Voltar", self._reabrir_menu, "1", True)],
            largura=1000,
            fechavel=self._reabrir_menu,
            fonte=self.f_texto_peq,
            alinhar="w",
        )

    def _reabrir_menu(self) -> None:
        self._fechar_modal()
        self._abrir_menu()

    # ------------------------------------------------------ vitória / derrota
    def _vitoria(self) -> None:
        self.estado.vitoria = True
        self._fechar_modal()
        self._ocupado = False
        self._modo = "fim"
        self.canvas.delete("cena")
        self.canvas.create_image(0, 0, anchor="nw", image=self.img["jogo_camara"], tags="cena")
        self._painel("FIM DA AVENTURA", ["Você escapou!"], [], digitar=False)
        self._atualizar_hud()
        self._modal_resultado(
            "VOCÊ ESCAPOU DA MASMORRA!",
            [
                f"Você derrotou o chefe final e atravessou as {SALA_FINAL} salas.",
                f"Moedas acumuladas: {self.estado.moedas}",
            ],
            [
                ("[1] Jogar novamente", self._nova_partida, "1", True),
                ("[2] Menu inicial", self.sair_para_menu, "2", False),
            ],
            cor_titulo=COR_OURO,
            largura=900,
        )

    def _game_over(self) -> None:
        self._modo = "fim"
        self._atualizar_hud()
        self._painel("FIM DA AVENTURA", ["Sua partida foi encerrada."], [], digitar=False)
        self._modal_resultado(
            "GAME OVER",
            [
                f"Você chegou até a sala {self.estado.sala_atual} com {self.estado.moedas} moedas.",
            ],
            [
                ("[1] Tentar novamente", self._nova_partida, "1", True),
                ("[2] Menu inicial", self.sair_para_menu, "2", False),
            ],
            cor_titulo=COR_ERRO,
        )

    # ------------------------------------------------------------ inventário
    def _abrir_inventario(self, modo="completo", pagina=0, aviso="", cor_aviso=COR_OURO) -> None:
        """Inventário completo (explorando) ou seletor de poções (em combate)."""
        if modo == "completo" and (self._modo != "explorar" or (self._modal and not self._ao_fechar_modal)):
            return
        if self._ocupado:
            return
        px = self.px
        c = self.canvas
        pocao = modo == "pocao"
        x0, y0, x1, y1 = 170, 118, 1348, 1000
        titulo = "ESCOLHA UMA POÇÃO" if pocao else "INVENTÁRIO"
        self._modal_base(x0, y0, x1, y1, titulo, fechavel=self._fechar_modal)

        if pocao:
            lista = [item for item in self.estado.inventario if item.cura > 0]
            topo_lista = 230
        else:
            lista = list(self.estado.inventario)
            topo_lista = 412
            self._desenhar_equipamentos(modo, pagina)
            resumo = (
                f"Vida {int(self.jogador.vida)}/{self.estado.vida_maxima}    "
                f"Ataque {_num(self.jogador.ataque)}    Defesa {_num(self.jogador.defesa)}    "
                f"Moedas {self.estado.moedas}"
            )
            self._texto(px(CENTRO_X), px(350), resumo, self.f_texto_peq, COR_TEXTO, tags="modal")
            self._texto(px(210), px(386), f"MOCHILA ({len(lista)})", self.f_titulo_painel, COR_OURO, anchor="w", tags="modal")

        por_pagina = 5 if not pocao else 6
        paginas = max(1, -(-len(lista) // por_pagina))
        pagina = max(0, min(pagina, paginas - 1))
        visiveis = lista[pagina * por_pagina : (pagina + 1) * por_pagina]

        altura_linha = 82 if not pocao else 92
        if not lista:
            vazio = "Você não tem poções." if pocao else "Sua mochila está vazia."
            self._texto(px(CENTRO_X), px(topo_lista + 70), vazio, self.f_texto, COR_TEXTO_APAGADO, tags="modal")

        for posicao, item in enumerate(visiveis):
            ytop = topo_lista + posicao * altura_linha
            self._linha_item(item, posicao + 1, ytop, altura_linha - 8, modo, pagina)

        # rodapé
        if aviso:
            self._texto(px(CENTRO_X), px(y1 - 112), aviso, self.f_texto, cor_aviso, tags="modal", largura=px(1000))
        if paginas > 1:
            self._botao(px(210), px(y1 - 72), px(330), px(y1 - 20), "◄", lambda: self._abrir_inventario(modo, pagina - 1),
                        "modal", ativo=pagina > 0)
            self._botao(px(1228), px(y1 - 72), px(1348 - 40), px(y1 - 20), "►", lambda: self._abrir_inventario(modo, pagina + 1),
                        "modal", ativo=pagina < paginas - 1)
            self._texto(px(CENTRO_X + 280), px(y1 - 46), f"{pagina + 1}/{paginas}", self.f_texto_peq, COR_TEXTO, tags="modal")
        rotulo_fechar = "[Esc] Cancelar" if pocao else "[Esc] Fechar"
        self._botao(px(CENTRO_X - 150), px(y1 - 72), px(CENTRO_X + 150), px(y1 - 20), rotulo_fechar,
                    self._fechar_modal, "modal", principal=True)
        self._reordenar()

    def _desenhar_equipamentos(self, modo, pagina) -> None:
        px = self.px
        c = self.canvas
        slots = (
            ("ARMA", self.estado.arma_equipada, "arma", 210, 750),
            ("ARMADURA", self.estado.armadura_equipada, "armadura", 770, 1310),
        )
        for rotulo, item, qual, xa, xb in slots:
            c.create_rectangle(px(xa), px(222), px(xb), px(326), fill="#171009", outline=COR_BORDA, width=2, tags="modal")
            self._texto(px(xa + 16), px(240), rotulo, self.f_pequeno, COR_OURO, anchor="w", tags="modal")
            if item is None:
                self._texto(px((xa + xb) / 2), px(282), "— nenhum equipado —", self.f_texto_peq, COR_TEXTO_APAGADO, tags="modal")
                continue
            c.create_image(px(xa + 50), px(284), image=self.img[self._icone_item(item)], tags="modal")
            self._texto(px(xa + 92), px(270), motor.nome_item(item), self.f_botao, COR_TEXTO_SEL, anchor="w", tags="modal")
            self._texto(px(xa + 92), px(304), motor.descricao_item(item), self.f_texto_peq, COR_OURO, anchor="w", tags="modal")
            self._botao(
                px(xb - 190), px(258), px(xb - 14), px(308), "Desequipar",
                lambda q=qual: self._inv_desequipar(q, modo, pagina), "modal", fonte=self.f_texto_peq,
            )

    def _linha_item(self, item, numero, ytop, altura, modo, pagina) -> None:
        px = self.px
        c = self.canvas
        xa, xb = 210, 1310
        cy = ytop + altura / 2
        c.create_rectangle(px(xa), px(ytop), px(xb), px(ytop + altura), fill="#171009", outline="#3a2b18", width=1, tags="modal")
        c.create_image(px(xa + 44), px(cy), image=self.img[self._icone_item(item)], tags="modal")
        self._texto(px(xa + 90), px(cy - 15), f"[{numero}] {motor.nome_item(item)}", self.f_botao, COR_TEXTO_SEL, anchor="w", tags="modal")
        self._texto(px(xa + 90), px(cy + 19), motor.descricao_item(item), self.f_texto_peq, COR_OURO, anchor="w", tags="modal")

        usa = motor.categoria(item) == "pocao"
        rotulo_principal = "Usar" if usa else "Equipar"
        if usa:
            principal = lambda i=item: self._inv_usar(i, modo, pagina)
        else:
            principal = lambda i=item: self._inv_equipar(i, modo, pagina)
        bx1 = xb - 14
        if modo == "completo":
            self._botao(px(bx1 - 168), px(cy - 24), px(bx1), px(cy + 24), "Descartar",
                        lambda i=item: self._inv_descartar(i, modo, pagina), "modal", fonte=self.f_texto_peq)
            bx1 -= 184
        self._botao(px(bx1 - 168), px(cy - 24), px(bx1), px(cy + 24), rotulo_principal, principal, "modal",
                    principal=True, fonte=self.f_texto_peq)
        self._atalhos_modal[str(numero)] = principal

    def _inv_usar(self, item, modo, pagina) -> None:
        ok, mensagem = motor.usar_pocao(self.estado, self.jogador, item)
        self._atualizar_hud()
        if modo == "pocao" and ok:
            self._fechar_modal()
            self._rodada([mensagem])
            return
        self._abrir_inventario(modo, pagina, mensagem, COR_SUCESSO if ok else COR_ERRO)

    def _inv_equipar(self, item, modo, pagina) -> None:
        mensagem = motor.equipar_item(self.estado, self.jogador, item)
        self._atualizar_hud()
        self._abrir_inventario(modo, pagina, mensagem, COR_SUCESSO)

    def _inv_desequipar(self, qual, modo, pagina) -> None:
        mensagem = motor.desequipar_item(self.estado, self.jogador, qual)
        self._atualizar_hud()
        self._abrir_inventario(modo, pagina, mensagem, COR_SUCESSO)

    def _inv_descartar(self, item, modo, pagina) -> None:
        mensagem = motor.descartar_item(self.estado, item)
        self._abrir_inventario(modo, pagina, mensagem, COR_TEXTO)

    # ------------------------------------------------------------------ loja
    def _abrir_loja(self, aviso="", cor_aviso=COR_OURO) -> None:
        px = self.px
        c = self.canvas
        x0, y0, x1, y1 = 170, 118, 1348, 1000
        self._modal_base(x0, y0, x1, y1, "LOJA DO COMERCIANTE", fechavel=self._sair_da_loja)
        c.create_image(px(250), px(y0 + 52), image=self.img["ico_moeda"], tags="modal")
        self._texto(px(284), px(y0 + 52), str(self.estado.moedas), self.f_hud, COR_OURO, anchor="w", tags="modal")

        altura = 118
        for i, (nome, preco, atk, dfs, cura) in enumerate(CATALOGO):
            ytop = 238 + i * (altura + 8)
            cy = ytop + altura / 2
            c.create_rectangle(px(210), px(ytop), px(1310), px(ytop + altura), fill="#171009", outline="#3a2b18", width=1, tags="modal")
            if cura > 0:
                icone, desc = "ico_pocao", f"Recupera {cura:g} de vida"
            elif atk > 0:
                icone, desc = "ico_arma", f"Ataque {atk:g}"
            else:
                icone, desc = "ico_armadura", f"Defesa {dfs:g}"
            c.create_image(px(262), px(cy), image=self.img[icone], tags="modal")
            self._texto(px(320), px(cy - 20), f"[{i + 1}] {nome}", self.f_botao, COR_TEXTO_SEL, anchor="w", tags="modal")
            self._texto(px(320), px(cy + 20), desc, self.f_texto_peq, COR_TEXTO, anchor="w", tags="modal")
            pode = self.estado.moedas >= preco
            self._texto(px(930), px(cy), f"{preco}", self.f_hud, COR_OURO if pode else COR_ERRO, anchor="e", tags="modal")
            c.create_image(px(968), px(cy), image=self.img["ico_moeda"], tags="modal")
            comprar = lambda n=i: self._comprar(n)
            self._botao(px(1040), px(cy - 28), px(1290), px(cy + 28), "Comprar", comprar, "modal", principal=pode,
                        ativo=True, fonte=self.f_texto_peq)
            self._atalhos_modal[str(i + 1)] = comprar

        if aviso:
            self._texto(px(CENTRO_X), px(y1 - 112), aviso, self.f_texto, cor_aviso, tags="modal")
        self._botao(px(CENTRO_X - 150), px(y1 - 72), px(CENTRO_X + 150), px(y1 - 20), "[Esc] Sair da loja",
                    self._sair_da_loja, "modal", principal=True)
        self._reordenar()

    def _comprar(self, indice: int) -> None:
        ok, mensagem = motor.comprar(self.estado, indice)
        self._atualizar_hud()
        self._abrir_loja(mensagem, COR_SUCESSO if ok else COR_ERRO)

    def _sair_da_loja(self) -> None:
        self._fechar_modal()
        self._painel_comerciante(["Você saiu da loja.", "Boa sorte, aventureiro!"])
