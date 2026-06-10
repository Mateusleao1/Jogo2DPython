# 🏎️ Jogo de Corrida Top-Down 2D — Pygame & PyOpenGL

Este projeto consiste em um jogo de corrida 2D com visão superior (top-down) desenvolvido em Python utilizando **Pygame-CE** (para gerenciar a janela, eventos e o tempo do game loop) e **PyOpenGL** (para toda a renderização gráfica através do pipeline gráfico básico do OpenGL). 

O desenvolvimento segue estritamente a arquitetura de software **MVC (Model-View-Controller)** e implementa conceitos fundamentais de **Computação Gráfica** de forma puramente manual e teórica (sem uso de funções prontas do OpenGL para transformações geométricas ou detecção de colisões).

---

## 🚀 Como Executar o Projeto

### Pré-requisitos
Certifique-se de possuir o **Python 3.12+** (projeto testado até o Python 3.14) instalado em seu sistema operacional.

### Instalação das Dependências
Instale os pacotes necessários utilizando o arquivo `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Executando o Jogo
Inicie o jogo rodando o arquivo principal:
```bash
python main.py
```

---

## 🎮 Controles do Jogo

- **`W`**: Acelera o carro do jogador (aumenta a velocidade do jogo/pista).
- **`S`**: Freia ou desacelera o carro do jogador.
- **`A` / `D`**: Move o carro lateralmente para desviar dos obstáculos e inclina sutilmente o veículo na direção do desvio.
- **`R`**: Reinicia a partida (ativo somente na tela de *Game Over*).
- **`ESC`**: Fecha a janela e encerra o jogo instantaneamente.

---

## 🏗️ Arquitetura do Projeto (Padrão MVC)

O projeto está dividido em camadas bem delimitadas seguindo o padrão **Model-View-Controller**, o que separa o estado lógico da aplicação da sua representação visual e do controle de fluxo de eventos.

```
                  ┌──────────────────────┐
                  │       main.py        │
                  │ (Inicializador/Loop) │
                  └──────────┬───────────┘
                             │
            ┌────────────────┴────────────────┐
            ▼                                 ▼
   ┌─────────────────┐               ┌─────────────────┐
   │  controlador.py │──────────────>│    modelo.py    │
   │  (Controller)   │ (Altera Dado) │     (Model)     │
   └─────────────────┘               └─────────────────┘
            │                                 ▲
            │ (Lê entrada)                    │ (Lê Dados do Estado)
            ▼                                 │
   ┌─────────────────┐                        │
   │    teclado/     │               ┌─────────────────┐
   │ eventos pygame  │               │    visao.py     │
   └─────────────────┘               │     (View)      │
                                     └─────────────────┘
```

1. **`modelo.py` (Model)**: Contém exclusivamente a definição do estado de jogo e os dados. Armazena as constantes, as posições `(x, y)` dos carros, as velocidades, o número de vidas do jogador, a pontuação, o progresso da estrada e os modelos geométricos dos carros (listas de vértices na origem). **Não contém código OpenGL nem escuta de teclado.**
2. **`visao.py` (View)**: Responsável única e exclusivamente por ler o estado do modelo e desenhar as primitivas gráficas na tela usando OpenGL. **Não faz alterações em variáveis de estado do modelo, funcionando estritamente como um renderizador de leitura.**
3. **`controlador.py` (Controller)**: É o cérebro lógico do jogo. Captura a entrada contínua de teclas do Pygame, calcula a física dos carros baseada em tempo real (Delta Time), atualiza a animação da pista, gerencia o spawn de carros inimigos e executa testes manuais de colisão no Modelo.
4. **`main.py` (Ponto de Entrada)**: Inicializa a janela do Pygame com contexto OpenGL, instancia as três camadas (Model, View, Controller) e mantém o **Game Loop** principal executando de forma consistente as etapas de: **Processar Entrada (Input) ➡️ Atualizar Estado (Update) ➡️ Renderizar (Render) ➡️ Alternar Buffers (Flip)**.

---

## 🎓 Conceitos de Computação Gráfica Aplicados (Explicativo para o Professor)

Este projeto foi construído para demonstrar de forma explícita vários princípios matemáticos e lógicos estudados na disciplina de Computação Gráfica:

### 1. Sistema de Coordenadas e Projeção Ortográfica 2D
O jogo é renderizado em um espaço bidimensional sem profundidade. Isso é configurado na View através do OpenGL usando projeção paralela (ortográfica):
```python
gluOrtho2D(0, LARGURA_TELA, 0, ALTURA_TELA)
```
- O canto inferior esquerdo da tela corresponde à coordenada `(0, 0)`.
- O canto superior direito corresponde à coordenada `(800, 600)`.
- Como é uma projeção ortográfica, não há deformação de perspectiva. A distância no eixo Z é ignorada, facilitando o mapeamento direto de coordenadas para a proporção em pixels da janela.

### 2. Vértices Locais vs. Espaço do Mundo
Para desenhar qualquer carro de forma eficiente e estruturada, as coordenadas de sua geometria (como corpo, rodas, cabine) são definidas de forma estática no arquivo `modelo.py` no **Espaço Local**, ou seja:
- Todos os vértices são definidos tendo o centro do próprio carro como a origem `(0, 0)`.
- O veículo é modelado apontando para cima (direção positiva de Y).
- Para renderizá-lo ou calcular sua colisão em qualquer posição da tela, os vértices passam por transformações geométricas que mapeiam a geometria local para o **Espaço do Mundo** (coordenadas reais da janela de 0 a 800 e 0 a 600).

### 3. Transformações Geométricas Manuais (SRT)
Ao invés de delegar ao OpenGL (`glTranslate`, `glRotate`, `glScale`), todas as transformações de matrizes de coordenadas 2D dos vértices são efetuadas por equações matemáticas diretas no módulo `transformacoes.py`:

- **Escala**:
  $$x' = x \cdot s_x \quad\text{e}\quad y' = y \cdot s_y$$
- **Rotação** (ao redor de um ponto central/origem):
  $$x' = x \cdot \cos(\theta) - y \cdot \sin(\theta)$$
  $$y' = x \cdot \sin(\theta) + y \cdot \cos(\theta)$$
- **Translação**:
  $$x' = x + t_x \quad\text{e}\quad y' = y + t_y$$

**Composição SRT**: As transformações de cada vértice seguem rigorosamente a ordem: **Escala ➡️ Rotação ➡️ Translação**. 
Esta sequência garante que o carro seja primeiro redimensionado no seu próprio centro, depois rotacionado ao redor da sua origem, e por fim posicionado no local desejado da estrada. Se a translação ocorresse antes da rotação, o objeto descreveria uma órbita gigantesca ao redor do canto inferior esquerdo da tela `(0, 0)` em vez de girar no próprio eixo.

### 4. Primitivas Gráficas do OpenGL
Para fins de aprendizagem de renderização de baixo nível, todas as formas geométricas são desenhadas com primitivas básicas do OpenGL:
- **`GL_QUADS`**: Desenha quadriláteros a partir de 4 vértices (utilizado para desenhar o asfalto cinza, os acostamentos amarelos, as faixas divisórias e os botões da UI).
- **`GL_POLYGON`**: Desenha polígonos convexos preenchidos (utilizado para renderizar a carroceria e cabine aerodinâmica do jogador e os carros dos inimigos).
- **`GL_TRIANGLE_FAN`**: Desenha círculos através de uma aproximação poligonal regular de 32 lados (utilizado para preencher as esferas de vidas do jogador no HUD).
- **`GL_LINE_LOOP` / `GL_LINES`**: Utilizados para desenhar os contornos externos dos veículos para destacá-los do cenário.

### 5. Detecção de Colisão Manual (AABB)
A física do jogo detecta colisões utilizando o método de **Bounding Boxes Alinhadas aos Eixos (AABB - Axis-Aligned Bounding Box)** no arquivo `colisao.py`:
1. Extraem-se os vértices transformados do corpo do jogador e do inimigo no espaço do mundo.
2. Identifica-se a AABB determinando o retângulo limiar: `min_x`, `min_y`, `max_x`, `max_y` entre todos os pontos.
3. Testa-se a sobreposição (interseção) simultânea nos eixos X e Y:
   $$\text{Colisão} = (min\_x_1 < max\_x_2 \text{ e } max\_x_1 > min\_x_2) \text{ e } (min\_y_1 < max\_y_2 \text{ e } max\_y_1 > min\_y_2)$$
4. **Margem de Segurança (`reduzir_aabb`)**: Como os carros não são perfeitamente retangulares, aplicar a caixa crua gera "falsos positivos" (colisão registrada quando os carros visualmente apenas chegam perto de suas quinas). Para resolver isso, encolhemos a caixa envolvente em 5 pixels de cada lado, tornando o teste mais fiel ao formato visual real.

### 6. Renderização de Fontes de Texto no OpenGL
Por padrão, o pipeline clássico do OpenGL não possui suporte para renderizar fontes de texto diretamente. Para exibir textos como velocidade e pontuação, o módulo `visao.py` realiza um processo dinâmico:
1. O **Pygame** renderiza as letras em uma superfície (`Surface`) de memória RAM.
2. Essa superfície é convertida para um array de bytes no formato de cor RGBA.
3. Os bytes são enviados para a memória de vídeo da GPU criando uma textura OpenGL bidimensional temporária (`glTexImage2D`).
4. Um retângulo plano (`GL_QUADS`) é projetado nas coordenadas do HUD mapeando os pixels da textura sobre ele através de coordenadas de textura `(s, t)` variando de `0.0` a `1.0`.
5. Após o desenho, a textura é deletada da placa de vídeo para evitar estouro de memória GPU (*memory leaks*).

### 7. Delta Time e Game Loop
Para evitar que a velocidade do jogo varie em diferentes computadores (rodando mais rápido em computadores potentes com alto FPS e lento em PCs antigos), a lógica utiliza **Delta Time ($\Delta t$)**:
- O tempo decorrido em milissegundos entre o quadro anterior e o quadro atual é medido e convertido em segundos.
- Todos os deslocamentos de posições físicas e de velocidade são multiplicados por esse valor de tempo:
  $$\text{Posição} \leftarrow \text{Posição} + \text{Velocidade} \cdot \Delta t$$
- Isso garante que, independente de o jogo rodar a 30 FPS ou 300 FPS, o carro cobrirá exatamente a mesma distância por segundo no tempo real.

---

## 📂 Estrutura de Módulos

```
trabalho2/
│
├── requirements.txt              # Dependências de bibliotecas do projeto (pygame-ce, PyOpenGL)
├── main.py                       # Game loop, inicialização e orquestração do padrão MVC
│
├── model/                        # Camada de Modelo (Model)
│   ├── __init__.py               # Reexporta classes e constantes públicas do pacote
│   ├── constantes.py             # Constantes de tela, pista e vértices dos modelos geométricos
│   ├── entidades.py              # Classes de entidades: Carro, Jogador e Inimigo
│   ├── pista.py                  # Classe Pista (geometria e animação das faixas)
│   └── jogo.py                   # Classes EstadoJogo e ModeloJogo (estado global da partida)
│
├── view/                         # Camada de Visão (View)
│   ├── __init__.py               # Reexporta a classe Renderizador
│   └── renderizador.py           # Renderização com PyOpenGL (primitivas, HUD, texturas de texto)
│
├── controller/                   # Camada de Controlador (Controller)
│   ├── __init__.py               # Reexporta a classe Controlador
│   └── controlador.py            # Processamento de entradas do teclado e física do jogo
│
└── utils/                        # Módulos utilitários
    ├── __init__.py               # Reexporta funções utilitárias
    ├── transformacoes.py         # Funções matemáticas manuais para Escala, Rotação e Translação
    └── colisao.py                # Funções manuais para cálculo de Bounding Box AABB e interseção
```

