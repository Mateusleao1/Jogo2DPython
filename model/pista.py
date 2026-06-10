"""
pista.py - Classe que gerencia a representação geométrica da pista e animação das faixas.
"""
from model.constantes import (
    PISTA_ESQUERDA, PISTA_DIREITA, PISTA_CENTRO, PISTA_LARGURA,
    FAIXA_ESQUERDA_X, FAIXA_DIREITA_X,
)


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
