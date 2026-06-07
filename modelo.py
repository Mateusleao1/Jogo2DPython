"""
==========================================================================
modelo.py - Camada de Modelo (Model) do padrão MVC
==========================================================================

Este módulo contém todas as estruturas de dados e estado do jogo,
seguindo o princípio do padrão MVC onde o Modelo é responsável
EXCLUSIVAMENTE por armazenar dados. O Modelo NÃO contém lógica
de renderização (Visão) nem de processamento de entrada (Controlador).

Conteúdo:
    - Constantes globais (dimensões da tela, pista, etc.)
    - Definição dos modelos geométricos dos carros (listas de vértices)
    - Classes de entidades: Carro, Jogador, Inimigo
    - Classe da Pista (com animação das faixas)
    - Classe ModeloJogo (estado global do jogo)

Todos os modelos de carros são definidos com vértices centrados na
ORIGEM (0, 0) e apontando para CIMA (+Y). As transformações geométricas
manuais (translação, rotação, escala) são aplicadas posteriormente
pelo módulo transformacoes.py para posicionar os objetos no mundo.

Autor: Computação Gráfica - UFU 2026/1
==========================================================================
"""
import math
import random
from transformacoes import transformar


# ========================================================================
# CONSTANTES GLOBAIS DA TELA
# ========================================================================

LARGURA_TELA = 800          # Largura da janela em pixels
ALTURA_TELA = 600           # Altura da janela em pixels


# ========================================================================
# CONSTANTES DA PISTA
# ========================================================================

PISTA_ESQUERDA = 200        # Coordenada X da borda esquerda da pista
PISTA_DIREITA = 600         # Coordenada X da borda direita da pista
PISTA_LARGURA = 400         # Largura total da pista em pixels
PISTA_CENTRO = 400          # Centro horizontal da pista

# Posições X das faixas divisórias (dividem a pista em 3 faixas de rolamento)
# Faixa esquerda: de PISTA_ESQUERDA até FAIXA_ESQUERDA_X
# Faixa central:  de FAIXA_ESQUERDA_X até FAIXA_DIREITA_X
# Faixa direita:  de FAIXA_DIREITA_X até PISTA_DIREITA
FAIXA_ESQUERDA_X = PISTA_ESQUERDA + PISTA_LARGURA // 3     # x ≈ 333
FAIXA_DIREITA_X = PISTA_ESQUERDA + 2 * PISTA_LARGURA // 3  # x ≈ 467


# ========================================================================
# ENUMERAÇÃO DE ESTADOS DO JOGO
# ========================================================================

class EstadoJogo:
    """
    Enumeração dos possíveis estados do jogo.
    Utilizada para controlar o fluxo do game loop.
    """
    JOGANDO = 0         # Jogo em andamento (jogador ativo)
    GAME_OVER = 1       # Jogador perdeu todas as vidas


# ========================================================================
# MODELOS GEOMÉTRICOS DOS CARROS (VÉRTICES)
# ========================================================================
# Todos os modelos são definidos centrados na ORIGEM (0, 0),
# com o "nariz" do carro apontando para CIMA (+Y).
# As coordenadas são em pixels relativos ao centro do carro.
#
#            +Y (frente do carro)
#             ↑
#        _____|_____
#       /     |     \
#      |      |      |
#      |    (0,0)    |  → +X (direita)
#      |      |      |
#       \_____|_____/
#             |
#            -Y (traseira do carro)

# --- MODELO DO CARRO DO JOGADOR (formato esportivo aerodinâmico) ---
# Forma mais estreita e alongada, representando um carro de corrida

# Corpo principal do jogador (polígono convexo aerodinâmico)
MODELO_JOGADOR_CORPO = [
    (0, 30),        # Ponta frontal (nariz aerodinâmico)
    (10, 24),       # Curva frontal direita
    (13, 12),       # Lateral direita superior
    (14, 0),        # Lateral direita central (ponto mais largo)
    (13, -20),      # Lateral direita inferior
    (10, -28),      # Curva traseira direita
    (-10, -28),     # Curva traseira esquerda
    (-13, -20),     # Lateral esquerda inferior
    (-14, 0),       # Lateral esquerda central (ponto mais largo)
    (-13, 12),      # Lateral esquerda superior
    (-10, 24),      # Curva frontal esquerda
]

# Cabine / para-brisa do jogador (área envidraçada, menor que o corpo)
MODELO_JOGADOR_CABINE = [
    (0, 18),        # Topo do para-brisa (centro)
    (7, 12),        # Para-brisa direito
    (8, -2),        # Lateral direita da cabine
    (7, -12),       # Vidro traseiro direito
    (-7, -12),      # Vidro traseiro esquerdo
    (-8, -2),       # Lateral esquerda da cabine
    (-7, 12),       # Para-brisa esquerdo
]

# Rodas do jogador (4 retângulos pequenos nas extremidades do carro)
MODELO_JOGADOR_RODAS = [
    # Roda frontal esquerda: retângulo vertical
    [(-16, 10), (-16, 18), (-13, 18), (-13, 10)],
    # Roda frontal direita
    [(13, 10), (13, 18), (16, 18), (16, 10)],
    # Roda traseira esquerda
    [(-16, -24), (-16, -16), (-13, -16), (-13, -24)],
    # Roda traseira direita
    [(13, -24), (13, -16), (16, -16), (16, -24)],
]

# Faixa decorativa central do jogador ("racing stripe" - detalhe visual)
MODELO_JOGADOR_FAIXA = [
    (0, 28),        # Ponta frontal da faixa
    (3, 22),        # Lateral direita superior
    (3, -26),       # Lateral direita inferior
    (-3, -26),      # Lateral esquerda inferior
    (-3, 22),       # Lateral esquerda superior
]

# Faróis traseiros do jogador (dois retângulos vermelhos na traseira)
MODELO_JOGADOR_FAROL_ESQ = [
    (-10, -28), (-10, -25), (-6, -25), (-6, -28),
]
MODELO_JOGADOR_FAROL_DIR = [
    (6, -28), (6, -25), (10, -25), (10, -28),
]


# --- MODELO DO CARRO INIMIGO (formato SUV/caminhonete, mais robusto) ---
# Forma mais larga e quadrada, diferenciando visualmente do jogador

# Corpo principal do inimigo (polígono mais retangular/robusto)
MODELO_INIMIGO_CORPO = [
    (0, 24),        # Frente central
    (12, 20),       # Frente direita
    (16, 8),        # Lateral direita superior
    (16, -12),      # Lateral direita inferior
    (14, -22),      # Traseira direita
    (-14, -22),     # Traseira esquerda
    (-16, -12),     # Lateral esquerda inferior
    (-16, 8),       # Lateral esquerda superior
    (-12, 20),      # Frente esquerda
]

# Cabine do inimigo (mais quadrada, típica de um SUV)
MODELO_INIMIGO_CABINE = [
    (0, 14),        # Topo da cabine
    (10, 8),        # Direita superior
    (10, -8),       # Direita inferior
    (-10, -8),      # Esquerda inferior
    (-10, 8),       # Esquerda superior
]

# Rodas do inimigo (mais largas que as do jogador)
MODELO_INIMIGO_RODAS = [
    # Roda frontal esquerda
    [(-19, 6), (-19, 14), (-15, 14), (-15, 6)],
    # Roda frontal direita
    [(15, 6), (15, 14), (19, 14), (19, 6)],
    # Roda traseira esquerda
    [(-19, -20), (-19, -12), (-15, -12), (-15, -20)],
    # Roda traseira direita
    [(15, -20), (15, -12), (19, -12), (19, -20)],
]

# Grade dianteira do inimigo (detalhe visual decorativo)
MODELO_INIMIGO_GRADE = [
    (-8, 22), (-8, 24), (8, 24), (8, 22),
]


# --- PALETA DE CORES PARA OS CARROS INIMIGOS ---
# Cada inimigo recebe uma cor aleatória desta lista para
# dar variedade visual ao jogo
CORES_INIMIGOS = [
    (0.80, 0.15, 0.15),    # Vermelho
    (0.85, 0.55, 0.10),    # Laranja
    (0.60, 0.10, 0.60),    # Roxo
    (0.15, 0.55, 0.15),    # Verde escuro
    (0.75, 0.75, 0.10),    # Amarelo
    (0.20, 0.20, 0.20),    # Preto/cinza escuro
]


# ========================================================================
# CLASSES DO MODELO
# ========================================================================

class Carro:
    """
    Classe base para todos os carros do jogo (jogador e inimigos).

    Armazena a posição (x, y), o ângulo de rotação e as referências
    aos modelos geométricos (listas de vértices). Fornece o método
    obter_vertices_mundo() que aplica as transformações geométricas
    manuais para converter os vértices do espaço local para o espaço
    do mundo (posição real na tela).

    Atributos:
        x, y: Posição central do carro no espaço do mundo
        angulo: Ângulo de rotação em radianos (0 = apontando para cima)
        modelo_corpo: Vértices do corpo principal (na origem)
        modelo_cabine: Vértices da cabine (na origem)
        modelo_rodas: Lista de 4 listas de vértices (uma por roda)
    """

    def __init__(self, x, y, modelo_corpo, modelo_cabine, modelo_rodas):
        """
        Inicializa um carro com posição e modelos geométricos.

        Parâmetros:
            x, y: Posição inicial do centro do carro no mundo
            modelo_corpo: Lista de tuplas (x, y) do contorno do corpo
            modelo_cabine: Lista de tuplas (x, y) da área da cabine
            modelo_rodas: Lista de 4 listas de vértices (rodas)
        """
        self.x = x                          # Posição X no mundo
        self.y = y                          # Posição Y no mundo
        self.angulo = 0.0                   # Ângulo de rotação (radianos)
        self.modelo_corpo = modelo_corpo    # Vértices do corpo (na origem)
        self.modelo_cabine = modelo_cabine  # Vértices da cabine (na origem)
        self.modelo_rodas = modelo_rodas    # Vértices das 4 rodas (na origem)

    def obter_vertices_mundo(self):
        """
        Retorna os vértices do corpo transformados para o espaço do mundo.

        Aplica a sequência de transformações geométricas manuais
        (Escala → Rotação → Translação) utilizando o módulo transformacoes.py,
        convertendo os vértices do modelo (centrados na origem) para suas
        posições reais na tela.

        Esta função é usada tanto para renderização quanto para
        cálculo de colisão (AABB).

        Retorna:
            Lista de tuplas (x, y) com os vértices no espaço do mundo
        """
        return transformar(
            self.modelo_corpo,
            posicao=(self.x, self.y),
            angulo=self.angulo
        )


class Jogador(Carro):
    """
    Classe do carro controlado pelo jogador, herda de Carro.

    Adiciona atributos específicos do jogador:
        - Velocidade e limites (min/max, aceleração, frenagem)
        - Sistema de vidas (3 vidas, com invencibilidade temporária)
        - Velocidade lateral para desvio
    """

    def __init__(self):
        """
        Inicializa o jogador no centro inferior da pista com 3 vidas.
        """
        super().__init__(
            x=PISTA_CENTRO,                    # Centro horizontal da pista
            y=120,                              # Posição Y (parte inferior da tela)
            modelo_corpo=MODELO_JOGADOR_CORPO,
            modelo_cabine=MODELO_JOGADOR_CABINE,
            modelo_rodas=MODELO_JOGADOR_RODAS
        )
        # --- Atributos de Movimento ---
        self.velocidade = 200.0                 # Velocidade atual (pixels/segundo)
        self.velocidade_maxima = 600.0          # Limite superior de velocidade
        self.velocidade_minima = 80.0           # Limite inferior (nunca para completamente)
        self.aceleracao = 150.0                 # Taxa de aceleração (px/s² ao pressionar W)
        self.frenagem = 200.0                   # Taxa de frenagem (px/s² ao pressionar S)
        self.velocidade_lateral = 280.0         # Velocidade de desvio lateral (px/s)

        # --- Sistema de Vidas ---
        self.vidas = 3                          # Vidas restantes (começa com 3)
        self.invencivel = False                 # Proteção temporária após colisão
        self.tempo_invencibilidade = 0.0        # Temporizador da invencibilidade
        self.duracao_invencibilidade = 2.0      # Duração em segundos da proteção


class Inimigo(Carro):
    """
    Classe dos carros inimigos (vilões), herda de Carro.

    Inimigos aparecem no topo da tela em posições aleatórias da pista
    e descem em direção ao jogador. Cada inimigo tem sua própria
    velocidade intrínseca e cor aleatória.

    O inimigo é rotacionado 180° (π radianos) em relação ao modelo
    original para que fique apontando para baixo (contra o jogador).
    """

    def __init__(self, x, velocidade_propria):
        """
        Inicializa um inimigo acima da tela visível.

        Parâmetros:
            x: Posição horizontal na pista
            velocidade_propria: Velocidade intrínseca do inimigo (px/s)
        """
        super().__init__(
            x=x,
            y=ALTURA_TELA + 40,                # Começa ACIMA da tela (invisível)
            modelo_corpo=MODELO_INIMIGO_CORPO,
            modelo_cabine=MODELO_INIMIGO_CABINE,
            modelo_rodas=MODELO_INIMIGO_RODAS
        )
        # Rotaciona 180° para que o inimigo aponte para BAIXO
        # Isso demonstra a aplicação da transformação de ROTAÇÃO manual
        self.angulo = math.pi                   # π radianos = 180 graus

        # Velocidade intrínseca do inimigo (simula tráfego na contra-mão)
        self.velocidade_propria = velocidade_propria

        # Cor aleatória da paleta para variedade visual
        self.cor_corpo = random.choice(CORES_INIMIGOS)
        # A cabine é uma versão mais escura (60%) da cor do corpo
        self.cor_cabine = tuple(c * 0.6 for c in self.cor_corpo)


class Pista:
    """
    Classe que representa a pista de corrida (cenário).

    Gerencia:
        - Dimensões e posições da pista
        - Animação das faixas tracejadas centrais que criam
          a ilusão de movimento vertical

    As faixas tracejadas se movem para baixo proporcionalmente
    à velocidade do jogador. Quando o deslocamento ultrapassa
    o espaçamento entre faixas, ele "reseta" (módulo), criando
    um efeito de loop infinito contínuo.
    """

    def __init__(self):
        """Inicializa a pista com dimensões e parâmetros de animação."""
        # --- Dimensões da pista ---
        self.esquerda = PISTA_ESQUERDA          # Borda esquerda (x = 200)
        self.direita = PISTA_DIREITA            # Borda direita (x = 600)
        self.centro = PISTA_CENTRO              # Centro (x = 400)
        self.largura = PISTA_LARGURA            # Largura total (400 px)

        # --- Posições X das faixas divisórias ---
        self.faixa_esquerda_x = FAIXA_ESQUERDA_X   # x ≈ 333
        self.faixa_direita_x = FAIXA_DIREITA_X      # x ≈ 467

        # --- Parâmetros da animação das faixas tracejadas ---
        self.deslocamento_faixas = 0.0          # Offset atual da animação (px)
        self.espacamento_faixas = 100.0         # Distância entre faixas (px)
        self.comprimento_faixa = 45.0           # Comprimento de cada traço (px)
        self.largura_faixa = 3.0                # Largura da linha do traço (px)

    def atualizar(self, velocidade_jogador, delta_time):
        """
        Atualiza o deslocamento das faixas tracejadas para animação.

        O deslocamento aumenta proporcionalmente à velocidade do
        jogador, criando a ilusão visual de que o carro avança
        pela pista. Usa operação de módulo para loop infinito.

        Parâmetros:
            velocidade_jogador: Velocidade atual do jogador (px/s)
            delta_time: Tempo decorrido desde o último frame (segundos)
        """
        # Incrementa o deslocamento: quanto mais rápido, mais rápido as faixas descem
        self.deslocamento_faixas += velocidade_jogador * delta_time

        # Operação módulo para loop contínuo:
        # Quando o deslocamento iguala o espaçamento, volta a zero
        self.deslocamento_faixas %= self.espacamento_faixas


class ModeloJogo:
    """
    Classe principal do Modelo que agrega todo o estado do jogo.

    Contém referências a todas as entidades (jogador, inimigos, pista)
    e mantém informações globais como:
        - Estado do jogo (jogando / game over)
        - Pontuação e tempo de jogo
        - Controle de dificuldade (intervalo de spawn)

    No padrão MVC, esta classe é o ponto central de acesso a todos
    os dados do jogo. O Controlador atualiza estes dados, e a Visão
    os lê para renderização.
    """

    def __init__(self):
        """Inicializa todos os componentes e estado do jogo."""
        # --- Estado do Jogo ---
        self.estado = EstadoJogo.JOGANDO        # Começa no estado "jogando"

        # --- Entidades do Jogo ---
        self.jogador = Jogador()                # Carro do jogador
        self.pista = Pista()                    # Pista de corrida
        self.inimigos = []                      # Lista de carros inimigos ativos

        # --- Controle de Spawn (geração) de Inimigos ---
        self.tempo_desde_spawn = 0.0            # Temporizador acumulado (segundos)
        self.intervalo_spawn = 1.8              # Intervalo entre spawns (segundos)
        self.intervalo_spawn_minimo = 0.6       # Intervalo mínimo (dificuldade máxima)

        # --- Estatísticas do Jogo ---
        self.pontuacao = 0.0                    # Pontuação acumulada
        self.tempo_total = 0.0                  # Tempo total de jogo em segundos
        self.distancia = 0.0                    # Distância total percorrida (px)

    def reiniciar(self):
        """
        Reinicia o jogo completamente, voltando ao estado inicial.

        Chamado quando o jogador pressiona 'R' na tela de Game Over.
        Re-inicializa todos os atributos usando o construtor.
        """
        self.__init__()
