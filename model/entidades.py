"""
entidades.py - Classes de entidades do jogo (veículos): Carro, Jogador e Inimigo.
"""
import math
import random

from utils.transformacoes import transformar
from model.constantes import (
    PISTA_CENTRO, ALTURA_TELA,
    MODELO_JOGADOR_CORPO, MODELO_JOGADOR_CABINE, MODELO_JOGADOR_RODAS,
    MODELO_INIMIGO_CORPO, MODELO_INIMIGO_CABINE, MODELO_INIMIGO_RODAS,
    CORES_INIMIGOS,
)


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
