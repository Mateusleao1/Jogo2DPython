"""
controlador.py - Camada de Controlador (Controller) no padrão MVC, responsável por processar a lógica do jogo.
"""
import random
import math
import pygame

from model.constantes import (
    LARGURA_TELA, ALTURA_TELA,
    PISTA_ESQUERDA, PISTA_DIREITA,
)
from model.jogo import EstadoJogo
from model.entidades import Inimigo
from utils.colisao import calcular_aabb, verificar_colisao_aabb, reduzir_aabb


class Controlador:
    """Classe controladora que escuta eventos de entrada do usuário e atualiza a lógica do modelo do jogo."""

    def __init__(self, modelo):
        """Inicializa o controlador mantendo uma referência ao modelo de estado do jogo."""
        self.modelo = modelo

    def processar_entrada(self, eventos):
        """
        Processa eventos discretos como fechamento de janela (QUIT), encerramento (ESCAPE) e reinício (tecla R).
        Retorna False se o jogo deve encerrar, True caso contrário.
        """
        for evento in eventos:
            if evento.type == pygame.QUIT:
                return False

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False

                if evento.key == pygame.K_r:
                    if self.modelo.estado == EstadoJogo.GAME_OVER:
                        self.modelo.reiniciar()

        return True

    def atualizar(self, delta_time):
        """Atualiza a física de movimentação do jogador, pista, tempo de spawn de inimigos e colisões."""
        if self.modelo.estado != EstadoJogo.JOGANDO:
            return

        modelo = self.modelo
        jogador = modelo.jogador

        # 1. Processar teclado contínuo (Aceleração, Frenagem e Direção)
        teclas = pygame.key.get_pressed()

        if teclas[pygame.K_w]:
            jogador.velocidade += jogador.aceleracao * delta_time
            jogador.velocidade = min(jogador.velocidade, jogador.velocidade_maxima)
        elif teclas[pygame.K_s]:
            jogador.velocidade -= jogador.frenagem * delta_time
            jogador.velocidade = max(jogador.velocidade, jogador.velocidade_minima)

        movendo_lateral = False

        if teclas[pygame.K_a]:
            jogador.x -= jogador.velocidade_lateral * delta_time
            movendo_lateral = True
            # Inclina levemente o carro para a esquerda
            jogador.angulo += 3.0 * delta_time
            jogador.angulo = min(jogador.angulo, 0.15)

        if teclas[pygame.K_d]:
            jogador.x += jogador.velocidade_lateral * delta_time
            movendo_lateral = True
            # Inclina levemente o carro para a direita
            jogador.angulo -= 3.0 * delta_time
            jogador.angulo = max(jogador.angulo, -0.15)

        # Retorna o ângulo gradualmente a zero quando não estiver virando
        if not movendo_lateral:
            if jogador.angulo > 0.01:
                jogador.angulo -= 5.0 * delta_time
                jogador.angulo = max(0, jogador.angulo)
            elif jogador.angulo < -0.01:
                jogador.angulo += 5.0 * delta_time
                jogador.angulo = min(0, jogador.angulo)
            else:
                jogador.angulo = 0.0

        # 2. Impedir que o jogador saia dos limites laterais da pista
        margem_pista = 18
        jogador.x = max(PISTA_ESQUERDA + margem_pista, jogador.x)
        jogador.x = min(PISTA_DIREITA - margem_pista, jogador.x)

        # 3. Atualizar a posição deslocada das faixas da pista
        modelo.pista.atualizar(jogador.velocidade, delta_time)

        # 4. Atualizar o temporizador de invencibilidade pós-colisão do jogador
        if jogador.invencivel:
            jogador.tempo_invencibilidade += delta_time
            if jogador.tempo_invencibilidade >= jogador.duracao_invencibilidade:
                jogador.invencivel = False
                jogador.tempo_invencibilidade = 0.0

        # 5. Controlar o spawn (geração) de novos carros inimigos
        modelo.tempo_desde_spawn += delta_time
        if modelo.tempo_desde_spawn >= modelo.intervalo_spawn:
            self._gerar_inimigo()
            modelo.tempo_desde_spawn = 0.0

        # 6. Atualizar a movimentação de cada carro inimigo ativo
        for inimigo in modelo.inimigos:
            velocidade_tela = jogador.velocidade + inimigo.velocidade_propria
            inimigo.y -= velocidade_tela * delta_time

        # Remover inimigos que já passaram e saíram da tela
        modelo.inimigos = [
            inimigo for inimigo in modelo.inimigos
            if inimigo.y > -60
        ]

        # 7. Verificar colisão entre o jogador e os inimigos ativos
        if not jogador.invencivel:
            self._verificar_colisoes()

        # 8. Atualizar estatísticas e progressão de dificuldade de spawn
        modelo.pontuacao += jogador.velocidade * delta_time * 0.01
        modelo.tempo_total += delta_time
        modelo.distancia += jogador.velocidade * delta_time

        modelo.intervalo_spawn = max(
            modelo.intervalo_spawn_minimo,
            1.8 - modelo.tempo_total * 0.015
        )

    def _gerar_inimigo(self):
        """Gera um carro inimigo em posição aleatória da pista e define sua velocidade própria."""
        margem = 25
        x = random.uniform(
            PISTA_ESQUERDA + margem,
            PISTA_DIREITA - margem
        )

        distancia_minima = 45
        for inimigo_existente in self.modelo.inimigos:
            if inimigo_existente.y > ALTURA_TELA - 80:
                if abs(inimigo_existente.x - x) < distancia_minima:
                    return

        velocidade = random.uniform(40, 180)
        novo_inimigo = Inimigo(x, velocidade)
        self.modelo.inimigos.append(novo_inimigo)

    def _verificar_colisoes(self):
        """Verifica se as caixas envolventes (AABBs) do jogador e dos inimigos se cruzam."""
        jogador = self.modelo.jogador
        vertices_jogador = jogador.obter_vertices_mundo()
        aabb_jogador = calcular_aabb(vertices_jogador)
        aabb_jogador = reduzir_aabb(aabb_jogador, 5)

        for inimigo in self.modelo.inimigos:
            vertices_inimigo = inimigo.obter_vertices_mundo()
            aabb_inimigo = calcular_aabb(vertices_inimigo)
            aabb_inimigo = reduzir_aabb(aabb_inimigo, 5)

            if verificar_colisao_aabb(aabb_jogador, aabb_inimigo):
                self._aplicar_colisao(inimigo)
                break

    def _aplicar_colisao(self, inimigo):
        """Aplica as penalidades da colisão: remove o inimigo envolvido, remove vida e ativa invencibilidade."""
        jogador = self.modelo.jogador

        if inimigo in self.modelo.inimigos:
            self.modelo.inimigos.remove(inimigo)

        jogador.vidas -= 1
        jogador.invencivel = True
        jogador.tempo_invencibilidade = 0.0

        if jogador.vidas <= 0:
            self.modelo.estado = EstadoJogo.GAME_OVER
