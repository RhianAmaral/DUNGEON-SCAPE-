
# ESCAPE DA MASMORRA

**Integrantes**

* Matheus Lima Barbosa
* Gustavo Chaves Neri Ferreira
* Rhian Amaral Dionisio da Silva
* Romulo Batista Costa Santos
* Richarlyson Vilar dos Santos

> Uma aventura desenvolvida em Python na qual cada decisão pode ser a diferença entre escapar ou permanecer preso na masmorra.

## Sobre o projeto

**Escape da Masmorra** é um jogo de aventura desenvolvido em Python, com foco na exploração, na tomada de decisões e na superação de desafios.

O jogador precisa explorar uma masmorra com 20 salas, enfrentar inimigos, resolver puzzles, coletar itens e administrar seus recursos para conseguir escapar.

O projeto tem como objetivo aplicar conceitos de lógica de programação e desenvolvimento de software na construção de uma experiência interativa, com sistemas organizados em módulos e utilizando programação orientada a objetos.

## Funcionalidades

* Menu inicial interativo.
* Sistema de cadastro, login e logout.
* Sistema de exploração de salas.
* Eventos aleatórios durante a exploração.
* Sistema de combate com inimigos e chefe final.
* Dificuldade progressiva conforme o avanço na masmorra.
* Inimigos reforçados com atributos e recompensas especiais.
* Sistema de inventário.
* Coleta e utilização de itens.
* Sistema de equipamentos, com armas e armaduras.
* Poções de recuperação de vida.
* Sistema de puzzles matemáticos.
* Sistema de moedas e recompensas.
* Comerciante para compra de itens e equipamentos.
* Sistema de vitória e derrota.
* Retorno à entrada após derrotar o chefe para concluir a fuga.
* Salvamento de dados utilizando arquivos JSON.

## Tecnologias utilizadas

- **Python** — linguagem de programação.
- **Tkinter** — criação da interface gráfica inicial.
- **JSON** — armazenamento de dados.
- **Git** — controle de versão.
- **GitHub** — hospedagem do código-fonte.

## Como executar

### Pré-requisitos

- Python 3.10 ou superior instalado.
- Tkinter (já vem com o Python no Windows e no macOS; no Linux, instale o pacote `python3-tk`).
- Git instalado, caso queira clonar o repositório.

### Instalação

1. Clone o repositório:

   ```bash
   git clone https://github.com/RhianAmaral/DUNGEON-SCAPE-.git
   ```

2. Entre na pasta do projeto:

   ```bash
   cd DUNGEON-SCAPE-
   ```

3. Execute o jogo:

   ```bash
   python main.py
   ```

> Dependendo da sua instalação, pode ser necessário utilizar `python3 main.py` ou `py main.py`.

## Como funciona o jogo

1. Registre-se ou faça login para iniciar uma partida.
2. Explore as salas da masmorra e enfrente os eventos encontrados.
3. Colete itens, resolva puzzles e derrote inimigos para conseguir moedas.
4. Utilize o comerciante para comprar poções e equipamentos.
5. Equipe armas e armaduras para melhorar seus atributos de combate.
6. Avance pela masmorra, enfrentando inimigos progressivamente mais fortes.
7. Na sala 20, enfrente o chefe final. Não é possível fugir desse combate.
8. Após derrotar o chefe, retorne à sala 1 para encontrar a saída e concluir a fuga.

**Atenção:** o caminho de volta também apresenta perigos. Gerencie sua vida e seus recursos para conseguir escapar.

## Estrutura do projeto

```text
DUNGEON-SCAPE-/
├── main.py
├── assets/
└── components/
    ├── config.py
    ├── modelos.py
    ├── estado.py
    ├── entrada.py
    ├── menus.py
    ├── tela_inicial.py
    ├── comoJogar.py
    ├── contas.py
    ├── persistencia.py
    ├── inventario.py
    ├── combate.py
    ├── eventos.py
    ├── puzzle.py
    ├── loja.py
    └── jogo.py
```

### Principais módulos

- `config.py` — constantes e configurações do jogo.
- `modelos.py` — classes que representam inimigos, jogadores e itens.
- `estado.py` — gerenciamento do estado da partida.
- `entrada.py` — leitura e validação das entradas do jogador.
- `menus.py` — menus e textos exibidos no terminal.
- `tela_inicial.py` — interface gráfica inicial.
- `comoJogar.py` — instruções de como jogar.
- `contas.py` — cadastro, login e logout.
- `persistencia.py` — salvamento e carregamento de dados.
- `inventario.py` — gerenciamento de itens e equipamentos.
- `combate.py` — regras e fluxo dos combates.
- `eventos.py` — eventos aleatórios, inimigos, itens e puzzles.
- `puzzle.py` — sistema de puzzles matemáticos.
- `loja.py` — comerciante e sistema de compras.
- `jogo.py` — exploração das salas e fluxo principal da partida.

## Conceitos aplicados

Durante o desenvolvimento, são aplicados conceitos como:

* Variáveis e tipos de dados.
* Estruturas condicionais.
* Estruturas de repetição.
* Listas e manipulação de dados.
* Funções e modularização.
* Tratamento de entradas e erros.
* Classes e programação orientada a objetos.
* Leitura e escrita de arquivos JSON.
* Controle de versão com Git.

## Testes

Para executar os testes automatizados do projeto, utilize:

```bash
python -m unittest discover -s tests -v
```

---

Projeto desenvolvido com o objetivo de praticar Python, lógica de programação e desenvolvimento de software.
