"""
constantes.py - Constantes globais de tela, pista, geometria dos veículos e paleta de cores.
"""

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
