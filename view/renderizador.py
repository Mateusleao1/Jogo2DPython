"""
renderizador.py - Camada de Visão (View) no padrão MVC, responsável por toda a renderização 2D usando PyOpenGL.
"""
import math
import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

from model.constantes import (
    LARGURA_TELA, ALTURA_TELA,
    MODELO_JOGADOR_FAIXA,
    MODELO_JOGADOR_FAROL_ESQ, MODELO_JOGADOR_FAROL_DIR,
    MODELO_INIMIGO_GRADE,
)
from model.jogo import EstadoJogo
from utils.transformacoes import transformar


class Renderizador:
    """Classe responsável por desenhar a interface gráfica do jogo com base no estado do modelo usando OpenGL."""

    def __init__(self):
        """Inicializa as configurações de projeção ortográfica e carrega as fontes de texto do sistema."""
        self._configurar_opengl()
        self._inicializar_fontes()

    def _configurar_opengl(self):
        """Configura a projeção ortográfica 2D, cor de fundo e habilita o blending de transparência alpha."""
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, LARGURA_TELA, 0, ALTURA_TELA)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        glClearColor(0.0, 0.0, 0.0, 1.0)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def _inicializar_fontes(self):
        """Inicializa o sistema de fontes do Pygame para posterior renderização de textos no OpenGL."""
        pygame.font.init()
        self.fonte_titulo = pygame.font.SysFont('Arial', 52, bold=True)
        self.fonte_media = pygame.font.SysFont('Arial', 22)
        self.fonte_pequena = pygame.font.SysFont('Arial', 16)

    def renderizar(self, modelo):
        """Método principal que desenha o cenário, inimigos, jogador, HUD e telas adicionais a cada frame."""
        glClear(GL_COLOR_BUFFER_BIT)
        glLoadIdentity()

        # 1. Desenha o fundo da pista e laterais
        self._desenhar_cenario(modelo.pista)

        # 2. Desenha todos os carros inimigos ativos
        for inimigo in modelo.inimigos:
            self._desenhar_carro_inimigo(inimigo)

        # 3. Desenha o carro do jogador
        self._desenhar_carro_jogador(modelo.jogador)

        # 4. Desenha as informações textuais e barras na tela
        self._desenhar_hud(modelo)

        # 5. Desenha a tela de Game Over caso o jogo tenha encerrado
        if modelo.estado == EstadoJogo.GAME_OVER:
            self._desenhar_tela_game_over(modelo)

    # Primitivas geométricas de desenho auxiliar

    def _desenhar_poligono(self, vertices, cor):
        """Desenha um polígono preenchido com a cor informada."""
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_POLYGON)
        for x, y in vertices:
            glVertex2f(x, y)
        glEnd()

    def _desenhar_poligono_contorno(self, vertices, cor, largura_linha=1.5):
        """Desenha o contorno de um polígono com uma determinada espessura de linha."""
        glLineWidth(largura_linha)
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_LINE_LOOP)
        for x, y in vertices:
            glVertex2f(x, y)
        glEnd()
        glLineWidth(1.0)

    def _desenhar_retangulo(self, x1, y1, x2, y2, cor):
        """Desenha um retângulo preenchido (ou quadrilátero) a partir de suas coordenadas diagonais."""
        if len(cor) == 4:
            glColor4f(cor[0], cor[1], cor[2], cor[3])
        else:
            glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_QUADS)
        glVertex2f(x1, y1)
        glVertex2f(x2, y1)
        glVertex2f(x2, y2)
        glVertex2f(x1, y2)
        glEnd()

    def _desenhar_circulo(self, cx, cy, raio, cor, segmentos=32):
        """Desenha um círculo preenchido aproximando-o por um leque de triângulos (GL_TRIANGLE_FAN)."""
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(cx, cy)
        for i in range(segmentos + 1):
            angulo = 2.0 * math.pi * i / segmentos
            x = cx + raio * math.cos(angulo)
            y = cy + raio * math.sin(angulo)
            glVertex2f(x, y)
        glEnd()

    def _desenhar_circulo_contorno(self, cx, cy, raio, cor, segmentos=32, largura=2.0):
        """Desenha apenas a linha de contorno de um círculo."""
        glLineWidth(largura)
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_LINE_LOOP)
        for i in range(segmentos):
            angulo = 2.0 * math.pi * i / segmentos
            x = cx + raio * math.cos(angulo)
            y = cy + raio * math.sin(angulo)
            glVertex2f(x, y)
        glEnd()
        glLineWidth(1.0)

    # Desenho dos elementos do jogo

    def _desenhar_cenario(self, pista):
        """Desenha o cenário do jogo: laterais verdes, acostamento de terra e a pista com faixas."""
        # 1. Gramado (fundo verde)
        self._desenhar_retangulo(0, 0, LARGURA_TELA, ALTURA_TELA, (0.18, 0.55, 0.18))

        # Faixas de textura no gramado lateral
        for i in range(0, LARGURA_TELA, 40):
            if (i // 40) % 2 == 0:
                if i + 20 < pista.esquerda - 15:
                    self._desenhar_retangulo(i, 0, i + 20, ALTURA_TELA, (0.15, 0.48, 0.15))
                elif i > pista.direita + 15:
                    self._desenhar_retangulo(i, 0, i + 20, ALTURA_TELA, (0.15, 0.48, 0.15))

        # 2. Acostamento (faixas de terra/areia)
        largura_acostamento = 15
        self._desenhar_retangulo(pista.esquerda - largura_acostamento, 0, pista.esquerda, ALTURA_TELA, (0.45, 0.38, 0.25))
        self._desenhar_retangulo(pista.direita, 0, pista.direita + largura_acostamento, ALTURA_TELA, (0.45, 0.38, 0.25))

        # 3. Pista de asfalto
        self._desenhar_retangulo(pista.esquerda, 0, pista.direita, ALTURA_TELA, (0.28, 0.28, 0.32))

        # 4. Bordas brancas da pista
        largura_borda = 4
        self._desenhar_retangulo(pista.esquerda - largura_borda // 2, 0, pista.esquerda + largura_borda // 2, ALTURA_TELA, (1.0, 1.0, 1.0))
        self._desenhar_retangulo(pista.direita - largura_borda // 2, 0, pista.direita + largura_borda // 2, ALTURA_TELA, (1.0, 1.0, 1.0))

        # 5. Faixas tracejadas centrais
        self._desenhar_faixas_tracejadas(pista, pista.faixa_esquerda_x)
        self._desenhar_faixas_tracejadas(pista, pista.faixa_direita_x)

    def _desenhar_faixas_tracejadas(self, pista, posicao_x):
        """Desenha uma linha tracejada vertical que se desloca de cima para baixo."""
        y = -pista.deslocamento_faixas
        meia_largura = pista.largura_faixa

        while y < ALTURA_TELA + pista.espacamento_faixas:
            self._desenhar_retangulo(
                posicao_x - meia_largura, y,
                posicao_x + meia_largura, y + pista.comprimento_faixa,
                (1.0, 0.9, 0.3)
            )
            y += pista.espacamento_faixas

    def _desenhar_carro_jogador(self, jogador):
        """Desenha todas as partes do carro do jogador aplicando as transformações de posição e rotação."""
        if jogador.invencivel:
            # Efeito visual de piscar
            if int(jogador.tempo_invencibilidade * 10) % 2 == 0:
                return

        posicao = (jogador.x, jogador.y)
        angulo = jogador.angulo

        # 1. Rodas
        for roda in jogador.modelo_rodas:
            vertices_roda = transformar(roda, posicao, angulo)
            self._desenhar_poligono(vertices_roda, (0.12, 0.12, 0.12))

        # 2. Corpo do carro
        vertices_corpo = transformar(jogador.modelo_corpo, posicao, angulo)
        self._desenhar_poligono(vertices_corpo, (0.10, 0.30, 0.85))
        self._desenhar_poligono_contorno(vertices_corpo, (0.05, 0.15, 0.50))

        # 3. Faixa de corrida central
        vertices_faixa = transformar(MODELO_JOGADOR_FAIXA, posicao, angulo)
        self._desenhar_poligono(vertices_faixa, (0.20, 0.50, 1.0))

        # 4. Cabine (para-brisa)
        vertices_cabine = transformar(jogador.modelo_cabine, posicao, angulo)
        self._desenhar_poligono(vertices_cabine, (0.35, 0.60, 0.95))

        # 5. Faróis traseiros
        vertices_farol_esq = transformar(MODELO_JOGADOR_FAROL_ESQ, posicao, angulo)
        vertices_farol_dir = transformar(MODELO_JOGADOR_FAROL_DIR, posicao, angulo)
        self._desenhar_poligono(vertices_farol_esq, (0.9, 0.1, 0.1))
        self._desenhar_poligono(vertices_farol_dir, (0.9, 0.1, 0.1))

    def _desenhar_carro_inimigo(self, inimigo):
        """Desenha o carro inimigo usando suas cores personalizadas e aplicando rotação manual de 180 graus."""
        posicao = (inimigo.x, inimigo.y)
        angulo = inimigo.angulo

        # 1. Rodas
        for roda in inimigo.modelo_rodas:
            vertices_roda = transformar(roda, posicao, angulo)
            self._desenhar_poligono(vertices_roda, (0.12, 0.12, 0.12))

        # 2. Corpo do carro
        vertices_corpo = transformar(inimigo.modelo_corpo, posicao, angulo)
        self._desenhar_poligono(vertices_corpo, inimigo.cor_corpo)

        cor_contorno = tuple(c * 0.5 for c in inimigo.cor_corpo)
        self._desenhar_poligono_contorno(vertices_corpo, cor_contorno)

        # 3. Grade dianteira
        vertices_grade = transformar(MODELO_INIMIGO_GRADE, posicao, angulo)
        self._desenhar_poligono(vertices_grade, (0.6, 0.6, 0.6))

        # 4. Cabine
        vertices_cabine = transformar(inimigo.modelo_cabine, posicao, angulo)
        self._desenhar_poligono(vertices_cabine, inimigo.cor_cabine)

    # Desenho de Interface do Usuário (HUD) e overlays

    def _desenhar_hud(self, modelo):
        """Desenha a interface de display das vidas, velocidade, pontuação e barra visual de velocidade."""
        jogador = modelo.jogador

        # 1. Círculos de vidas no canto superior direito
        for i in range(3):
            centro_x = LARGURA_TELA - 30 - i * 35
            centro_y = ALTURA_TELA - 30

            if i < jogador.vidas:
                self._desenhar_circulo(centro_x, centro_y, 13, (0.15, 0.70, 0.15))
                self._desenhar_circulo(centro_x - 3, centro_y + 3, 4, (0.30, 0.90, 0.30))
            else:
                self._desenhar_circulo(centro_x, centro_y, 13, (0.70, 0.15, 0.15))
                self._desenhar_circulo(centro_x, centro_y, 5, (0.50, 0.10, 0.10))

            self._desenhar_circulo_contorno(centro_x, centro_y, 13, (1.0, 1.0, 1.0))

        # 2. Painel textual de velocidade e pontuação no canto superior esquerdo
        self._desenhar_retangulo(5, ALTURA_TELA - 70, 220, ALTURA_TELA - 5, (0, 0, 0, 0.5))

        texto_vel = f"Velocidade: {int(jogador.velocidade)} km/h"
        self._renderizar_texto(texto_vel, 12, ALTURA_TELA - 28, self.fonte_pequena)

        texto_pontos = f"Pontuacao: {int(modelo.pontuacao)}"
        self._renderizar_texto(texto_pontos, 12, ALTURA_TELA - 50, self.fonte_pequena)

        # 3. Barra visual da velocidade
        self._desenhar_barra_velocidade(jogador)

    def _desenhar_barra_velocidade(self, jogador):
        """Desenha a barra de velocidade com transição de cor do verde (lento) para o vermelho (rápido)."""
        barra_x = 12
        barra_y = ALTURA_TELA - 65
        barra_largura = 195
        barra_altura = 10

        # Fundo cinza da barra
        self._desenhar_retangulo(barra_x, barra_y, barra_x + barra_largura, barra_y + barra_altura, (0.2, 0.2, 0.2))

        # Proporção preenchida
        proporcao = (jogador.velocidade - jogador.velocidade_minima) / \
                    (jogador.velocidade_maxima - jogador.velocidade_minima)
        proporcao = max(0.0, min(1.0, proporcao))

        # Cor interpolada
        if proporcao < 0.5:
            r = proporcao * 2
            g = 0.8
        else:
            r = 1.0
            g = 0.8 * (1.0 - (proporcao - 0.5) * 2)

        self._desenhar_retangulo(barra_x, barra_y, barra_x + barra_largura * proporcao, barra_y + barra_altura, (r, g, 0.1))

        # Contorno da barra
        glColor3f(0.6, 0.6, 0.6)
        glBegin(GL_LINE_LOOP)
        glVertex2f(barra_x, barra_y)
        glVertex2f(barra_x + barra_largura, barra_y)
        glVertex2f(barra_x + barra_largura, barra_y + barra_altura)
        glVertex2f(barra_x, barra_y + barra_altura)
        glEnd()

    def _desenhar_tela_game_over(self, modelo):
        """Desenha um painel sobre a tela com a mensagem de fim de jogo, pontuação final e comando para recomeçar."""
        # 1. Overlay escuro de transparência
        self._desenhar_retangulo(0, 0, LARGURA_TELA, ALTURA_TELA, (0, 0, 0, 0.65))

        # 2. Painel central
        painel_x = LARGURA_TELA // 2 - 180
        painel_y = ALTURA_TELA // 2 - 80
        painel_r = LARGURA_TELA // 2 + 180
        painel_t = ALTURA_TELA // 2 + 80

        self._desenhar_retangulo(painel_x, painel_y, painel_r, painel_t, (0.1, 0.1, 0.15, 0.9))

        # Contorno do painel
        glLineWidth(2.0)
        glColor3f(0.8, 0.2, 0.2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(painel_x, painel_y)
        glVertex2f(painel_r, painel_y)
        glVertex2f(painel_r, painel_t)
        glVertex2f(painel_x, painel_t)
        glEnd()
        glLineWidth(1.0)

        # 3. Textos do Game Over
        self._renderizar_texto("GAME OVER", LARGURA_TELA // 2 - 130, ALTURA_TELA // 2 + 20, self.fonte_titulo, (255, 60, 60))
        self._renderizar_texto(f"Pontuacao Final: {int(modelo.pontuacao)}", LARGURA_TELA // 2 - 95, ALTURA_TELA // 2 - 15, self.fonte_media, (255, 255, 255))
        self._renderizar_texto("Pressione  R  para reiniciar", LARGURA_TELA // 2 - 120, ALTURA_TELA // 2 - 55, self.fonte_media, (200, 200, 200))

    # Renderização de texto (Pygame Surface -> OpenGL Texture)

    def _renderizar_texto(self, texto, x, y, fonte=None, cor=(255, 255, 255)):
        """Gera o texto usando o Pygame, carrega os bytes em uma textura OpenGL dinâmica e a projeta em um retângulo."""
        if fonte is None:
            font = self.fonte_media
        else:
            font = fonte

        # Renderiza a imagem do texto
        superficie_texto = font.render(texto, True, cor)

        # Converte para formato RGBA suportado pelo canal alpha do OpenGL
        superficie_rgba = pygame.Surface(superficie_texto.get_size(), pygame.SRCALPHA)
        superficie_rgba.blit(superficie_texto, (0, 0))

        dados = pygame.image.tostring(superficie_rgba, "RGBA", True)
        largura = superficie_rgba.get_width()
        altura = superficie_rgba.get_height()

        # Envia e vincula os dados da textura na GPU
        textura_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, textura_id)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        glTexImage2D(
            GL_TEXTURE_2D, 0, GL_RGBA,
            largura, altura, 0, GL_RGBA,
            GL_UNSIGNED_BYTE, dados
        )

        # Habilita texturização e desenha o quad com mapeamento de coordenadas (0-1)
        glEnable(GL_TEXTURE_2D)
        glColor4f(1, 1, 1, 1)

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(x, y)
        glTexCoord2f(1, 0); glVertex2f(x + largura, y)
        glTexCoord2f(1, 1); glVertex2f(x + largura, y + altura)
        glTexCoord2f(0, 1); glVertex2f(x, y + altura)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glDeleteTextures(1, [textura_id])
