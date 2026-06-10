"""
jogo.py - Estado global do jogo e classe agregadora ModeloJogo.
"""
from model.entidades import Jogador
from model.pista import Pista


class EstadoJogo:
    """Representa os estados possíveis do fluxo do jogo."""
    JOGANDO = 0
    GAME_OVER = 1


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
