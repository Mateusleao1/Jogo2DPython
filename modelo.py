"""
modelo.py - Camada de Modelo (Model) no padrão MVC, responsável por gerenciar as estruturas de dados e estado do jogo.
"""
import math
import random
from transformacoes import transformar

# Constantes de tela
LARGURA_TELA = 800
ALTURA_TELA = 600

# Constantes da pista
PISTA_ESQUERDA = 200
PISTA_DIREITA = 600
PISTA_LARGURA = 400
PISTA_CENTRO = 400

FAIXA_ESQUERDA_X = PISTA_ESQUERDA + PISTA_LARGURA // 3
FAIXA_DIREITA_X = PISTA_ESQUERDA + 2 * PISTA_LARGURA // 3


class EstadoJogo:
    """Representa os estados possíveis do fluxo do jogo."""
    JOGANDO = 0
    GAME_OVER = 1


# Vértices das geometrias dos carros centrados na origem (0, 0)
MODELO_JOGADOR_CORPO = [
    (0, 30),
    (10, 24),
    (13, 12),
    (14, 0),
    (13, -20),
    (10, -28),
    (-10, -28),
    (-13, -20),
    (-14, 0),
    (-13, 12),
    (-10, 24),
]

MODELO_JOGADOR_CABINE = [
    (0, 18),
    (7, 12),
    (8, -2),
    (7, -12),
    (-7, -12),
    (-8, -2),
    (-7, 12),
]

MODELO_JOGADOR_RODAS = [
    [(-16, 10), (-16, 18), (-13, 18), (-13, 10)],
    [(13, 10), (13, 18), (16, 18), (16, 10)],
    [(-16, -24), (-16, -16), (-13, -16), (-13, -24)],
    [(13, -24), (13, -16), (16, -16), (16, -24)],
]

MODELO_JOGADOR_FAIXA = [
    (0, 28),
    (3, 22),
    (3, -26),
    (-3, -26),
    (-3, 22),
]

MODELO_JOGADOR_FAROL_ESQ = [
    (-10, -28), (-10, -25), (-6, -25), (-6, -28),
]
MODELO_JOGADOR_FAROL_DIR = [
    (6, -28), (6, -25), (10, -25), (10, -28),
]

# Modelos geométricos do carro inimigo
MODELO_INIMIGO_CORPO = [
    (0, 24),
    (12, 20),
    (16, 8),
    (16, -12),
    (14, -22),
    (-14, -22),
    (-16, -12),
    (-16, 8),
    (-12, 20),
]

MODELO_INIMIGO_CABINE = [
    (0, 14),
    (10, 8),
    (10, -8),
    (-10, -8),
    (-10, 8),
]

MODELO_INIMIGO_RODAS = [
    [(-19, 6), (-19, 14), (-15, 14), (-15, 6)],
    [(15, 6), (15, 14), (19, 14), (19, 6)],
    [(-19, -20), (-19, -12), (-15, -12), (-15, -20)],
    [(15, -20), (15, -12), (19, -12), (19, -20)],
]

MODELO_INIMIGO_GRADE = [
    (-8, 22), (-8, 24), (8, 24), (8, 22),
]

# Paleta de cores dos carros inimigos
CORES_INIMIGOS = [
    (0.80, 0.15, 0.15),
    (0.85, 0.55, 0.10),
    (0.60, 0.10, 0.60),
    (0.15, 0.55, 0.15),
    (0.75, 0.75, 0.10),
    (0.20, 0.20, 0.20),
]


class Carro:
    """Classe base que representa a entidade física de um veículo no jogo."""

    def __init__(self, x, y, modelo_corpo, modelo_cabine, modelo_rodas):
        """Inicializa a posição do carro e define suas listas de vértices locais."""
        self.x = x
        self.y = y
        self.angulo = 0.0
        self.modelo_corpo = modelo_corpo
        self.modelo_cabine = modelo_cabine
        self.modelo_rodas = modelo_rodas

    def obter_vertices_mundo(self):
        """Aplica transformações geométricas manuais para obter os vértices do corpo do carro em coordenadas do mundo."""
        return transformar(
            self.modelo_corpo,
            posicao=(self.x, self.y),
            angulo=self.angulo
        )


class Jogador(Carro):
    """Representa o carro controlado pelo jogador, contendo status de movimento, pontuação e vidas."""

    def __init__(self):
        """Inicializa o carro do jogador com suas propriedades físicas e de vida."""
        super().__init__(
            x=PISTA_CENTRO,
            y=120,
            modelo_corpo=MODELO_JOGADOR_CORPO,
            modelo_cabine=MODELO_JOGADOR_CABINE,
            modelo_rodas=MODELO_JOGADOR_RODAS
        )
        self.velocidade = 200.0
        self.velocidade_maxima = 600.0
        self.velocidade_minima = 80.0
        self.aceleracao = 150.0
        self.frenagem = 200.0
        self.velocidade_lateral = 280.0

        self.vidas = 3
        self.invencivel = False
        self.tempo_invencibilidade = 0.0
        self.duracao_invencibilidade = 2.0


class Inimigo(Carro):
    """Representa um veículo inimigo gerado aleatoriamente no topo da tela."""

    def __init__(self, x, velocidade_propria):
        """Inicializa o inimigo voltado para baixo com velocidade e cor aleatórias."""
        super().__init__(
            x=x,
            y=ALTURA_TELA + 40,
            modelo_corpo=MODELO_INIMIGO_CORPO,
            modelo_cabine=MODELO_INIMIGO_CABINE,
            modelo_rodas=MODELO_INIMIGO_RODAS
        )
        self.angulo = math.pi
        self.velocidade_propria = velocidade_propria
        self.cor_corpo = random.choice(CORES_INIMIGOS)
        self.cor_cabine = tuple(c * 0.6 for c in self.cor_corpo)


class Pista:
    """Gerencia a representação geométrica da pista e a animação de deslocamento das faixas tracejadas."""

    def __init__(self):
        """Define os limites da pista e propriedades de renderização e animação das faixas."""
        self.esquerda = PISTA_ESQUERDA
        self.direita = PISTA_DIREITA
        self.centro = PISTA_CENTRO
        self.largura = PISTA_LARGURA

        self.faixa_esquerda_x = FAIXA_ESQUERDA_X
        self.faixa_direita_x = FAIXA_DIREITA_X

        self.deslocamento_faixas = 0.0
        self.espacamento_faixas = 100.0
        self.comprimento_faixa = 45.0
        self.largura_faixa = 3.0

    def atualizar(self, velocidade_jogador, delta_time):
        """Atualiza a posição deslocada das faixas da pista de acordo com a velocidade do carro do jogador."""
        self.deslocamento_faixas += velocidade_jogador * delta_time
        self.deslocamento_faixas %= self.espacamento_faixas


class ModeloJogo:
    """Classe agregadora que mantém e reinicializa todo o estado atual de uma partida."""

    def __init__(self):
        """Cria e organiza as instâncias do jogador, da pista, da lista de inimigos e estatísticas."""
        self.estado = EstadoJogo.JOGANDO
        self.jogador = Jogador()
        self.pista = Pista()
        self.inimigos = []

        self.tempo_desde_spawn = 0.0
        self.intervalo_spawn = 1.8
        self.intervalo_spawn_minimo = 0.6

        self.pontuacao = 0.0
        self.tempo_total = 0.0
        self.distancia = 0.0

    def reiniciar(self):
        """Reinicia o estado da partida redefinindo todos os atributos para os padrões."""
        self.__init__()
