"""
==========================================================================
visao.py - Camada de Visão (View) do padrão MVC
==========================================================================

Este módulo é responsável por toda a renderização gráfica do jogo
utilizando PyOpenGL com primitivas geométricas. Nenhuma imagem
externa (PNG, JPG, sprite bitmap) é carregada.

Todos os elementos visuais são desenhados usando primitivas OpenGL:
    - GL_POLYGON:       Polígonos preenchidos (carros, formas)
    - GL_QUADS:         Retângulos (pista, faixas, barras)
    - GL_TRIANGLE_FAN:  Círculos (vidas, detalhes)
    - GL_LINE_LOOP:     Contornos (bordas de polígonos)
    - GL_LINES:         Linhas simples (detalhes)

Projeção: Ortográfica 2D
    - (0, 0) = canto inferior esquerdo
    - (800, 600) = canto superior direito
    - Sem perspectiva (projeção paralela)

A renderização de texto utiliza o Pygame para gerar a imagem
do texto programaticamente (NÃO carrega arquivos externos) e
a converte em textura OpenGL temporária.

Autor: Computação Gráfica - UFU 2026/1
==========================================================================
"""
import math
import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

from modelo import (
    LARGURA_TELA, ALTURA_TELA, EstadoJogo,
    MODELO_JOGADOR_FAIXA,
    MODELO_JOGADOR_FAROL_ESQ, MODELO_JOGADOR_FAROL_DIR,
    MODELO_INIMIGO_GRADE,
)
from transformacoes import transformar


class Renderizador:
    """
    Classe responsável por toda a renderização do jogo com PyOpenGL.

    Implementa a projeção ortográfica 2D e desenha todos os
    elementos visuais usando exclusivamente primitivas geométricas.

    Na arquitetura MVC, a Visão apenas LÊ os dados do Modelo
    para renderizar. Ela NÃO modifica o estado do jogo.
    """

    def __init__(self):
        """Configura o OpenGL e inicializa as fontes para texto."""
        self._configurar_opengl()
        self._inicializar_fontes()

    def _configurar_opengl(self):
        """
        Configura o contexto OpenGL para renderização 2D ortográfica.

        Projeção Ortográfica (Paralela):
            - Não há efeito de perspectiva (objetos distantes
              têm o mesmo tamanho que objetos próximos)
            - Ideal para jogos 2D
            - Coordenadas mapeiam diretamente para pixels

        Configurações:
            - Matriz de projeção: gluOrtho2D(0, 800, 0, 600)
            - Cor de fundo: preto (0, 0, 0)
            - Blending habilitado para transparência alfa
        """
        # === Configura a Matriz de Projeção ===
        # Seleciona a matriz de projeção para configuração
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()

        # Define projeção ortográfica 2D:
        # gluOrtho2D(esquerda, direita, baixo, cima)
        # Mapeia coordenadas de pixel diretamente
        gluOrtho2D(0, LARGURA_TELA, 0, ALTURA_TELA)

        # === Volta para a Matriz de Modelo/Visão ===
        # Todas as transformações subsequentes afetam os objetos
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        # === Configurações de Renderização ===
        # Cor de fundo (usado pelo glClear)
        glClearColor(0.0, 0.0, 0.0, 1.0)

        # Habilita blending para suporte a transparência (canal alfa)
        # Fórmula: cor_final = cor_fonte * alfa_fonte + cor_destino * (1 - alfa_fonte)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def _inicializar_fontes(self):
        """
        Inicializa as fontes do Pygame para renderização de texto.

        As fontes são usadas para gerar imagens de texto programaticamente
        (sem carregar arquivos de imagem externos).
        """
        pygame.font.init()
        self.fonte_titulo = pygame.font.SysFont('Arial', 52, bold=True)
        self.fonte_media = pygame.font.SysFont('Arial', 22)
        self.fonte_pequena = pygame.font.SysFont('Arial', 16)

    # ====================================================================
    # MÉTODO PRINCIPAL DE RENDERIZAÇÃO (chamado a cada frame)
    # ====================================================================

    def renderizar(self, modelo):
        """
        Renderiza um frame completo do jogo.

        A ordem de desenho é importante para a sobreposição correta
        (painter's algorithm): elementos desenhados por último
        aparecem por cima dos anteriores.

        Ordem (de trás para frente):
            1. Cenário (gramado, pista, faixas) - camada mais ao fundo
            2. Inimigos - sobre a pista
            3. Jogador - sobre os inimigos
            4. HUD (vidas, velocidade) - interface sobre tudo
            5. Game Over (se aplicável) - overlay sobre tudo

        Parâmetros:
            modelo: Instância de ModeloJogo com todo o estado atual
        """
        # Limpa o buffer de cor com a cor de fundo definida
        glClear(GL_COLOR_BUFFER_BIT)
        glLoadIdentity()

        # 1. CENÁRIO: gramado, asfalto, bordas, faixas animadas
        self._desenhar_cenario(modelo.pista)

        # 2. INIMIGOS: carros vilões descendo pela pista
        for inimigo in modelo.inimigos:
            self._desenhar_carro_inimigo(inimigo)

        # 3. JOGADOR: carro do protagonista (por cima dos inimigos)
        self._desenhar_carro_jogador(modelo.jogador)

        # 4. HUD: informações na tela (vidas, velocidade, pontuação)
        self._desenhar_hud(modelo)

        # 5. GAME OVER: tela de fim de jogo (overlay escuro + texto)
        if modelo.estado == EstadoJogo.GAME_OVER:
            self._desenhar_tela_game_over(modelo)

    # ====================================================================
    # PRIMITIVAS DE DESENHO (métodos auxiliares reutilizáveis)
    # ====================================================================

    def _desenhar_poligono(self, vertices, cor):
        """
        Desenha um polígono preenchido a partir de uma lista de vértices.

        Utiliza a primitiva GL_POLYGON do OpenGL, que preenche a área
        delimitada pelos vértices com a cor especificada.

        IMPORTANTE: GL_POLYGON só funciona corretamente com polígonos
        CONVEXOS. Para polígonos côncavos, seria necessário triangulação.

        Parâmetros:
            vertices: Lista de tuplas (x, y) em ordem (horária ou anti-horária)
            cor: Tupla (r, g, b) com componentes de 0.0 a 1.0
        """
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_POLYGON)
        for x, y in vertices:
            glVertex2f(x, y)
        glEnd()

    def _desenhar_poligono_contorno(self, vertices, cor, largura_linha=1.5):
        """
        Desenha apenas o contorno (borda) de um polígono.

        Utiliza GL_LINE_LOOP que conecta todos os vértices em
        sequência e fecha o loop (último vértice → primeiro).

        Parâmetros:
            vertices: Lista de tuplas (x, y)
            cor: Tupla (r, g, b)
            largura_linha: Espessura da linha em pixels
        """
        glLineWidth(largura_linha)
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_LINE_LOOP)
        for x, y in vertices:
            glVertex2f(x, y)
        glEnd()
        glLineWidth(1.0)  # Restaura largura padrão

    def _desenhar_retangulo(self, x1, y1, x2, y2, cor):
        """
        Desenha um retângulo preenchido definido por dois cantos opostos.

        Utiliza GL_QUADS que espera exatamente 4 vértices para
        formar um quadrilátero.

        Parâmetros:
            x1, y1: Canto inferior esquerdo
            x2, y2: Canto superior direito
            cor: Tupla (r, g, b) ou (r, g, b, a) para transparência
        """
        if len(cor) == 4:
            glColor4f(cor[0], cor[1], cor[2], cor[3])
        else:
            glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_QUADS)
        glVertex2f(x1, y1)  # Inferior esquerdo
        glVertex2f(x2, y1)  # Inferior direito
        glVertex2f(x2, y2)  # Superior direito
        glVertex2f(x1, y2)  # Superior esquerdo
        glEnd()

    def _desenhar_circulo(self, cx, cy, raio, cor, segmentos=32):
        """
        Desenha um círculo preenchido usando aproximação poligonal.

        O círculo é aproximado por um polígono regular com N segmentos
        usando GL_TRIANGLE_FAN: um vértice central conectado a vértices
        na circunferência calculados pela equação paramétrica:

            x(t) = cx + raio × cos(t)
            y(t) = cy + raio × sin(t)

        onde t varia de 0 a 2π.

        Quanto mais segmentos, mais suave o círculo aparenta:
            - 8 segmentos: octógono
            - 16 segmentos: círculo razoável
            - 32 segmentos: círculo suave (padrão)

        Parâmetros:
            cx, cy: Centro do círculo
            raio: Raio em pixels
            cor: Tupla (r, g, b)
            segmentos: Número de lados do polígono aproximador
        """
        glColor3f(cor[0], cor[1], cor[2])
        glBegin(GL_TRIANGLE_FAN)
        # Vértice central do leque de triângulos
        glVertex2f(cx, cy)
        # Gera vértices ao redor da circunferência
        for i in range(segmentos + 1):
            angulo = 2.0 * math.pi * i / segmentos
            x = cx + raio * math.cos(angulo)
            y = cy + raio * math.sin(angulo)
            glVertex2f(x, y)
        glEnd()

    def _desenhar_circulo_contorno(self, cx, cy, raio, cor, segmentos=32, largura=2.0):
        """
        Desenha apenas o contorno de um círculo.

        Usa GL_LINE_LOOP para conectar os pontos na circunferência.

        Parâmetros:
            cx, cy: Centro do círculo
            raio: Raio em pixels
            cor: Tupla (r, g, b)
            segmentos: Número de segmentos do polígono
            largura: Espessura da linha em pixels
        """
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

    # ====================================================================
    # DESENHO DO CENÁRIO (gramado, pista, faixas)
    # ====================================================================

    def _desenhar_cenario(self, pista):
        """
        Desenha todo o cenário de fundo do jogo.

        Estrutura visual (da esquerda para a direita):
            [Gramado] [Acostamento] [== PISTA ==] [Acostamento] [Gramado]
                                    ↓  faixas  ↓

        A pista é dividida em 3 faixas de rolamento por faixas
        tracejadas animadas que descem conforme a velocidade.

        Parâmetros:
            pista: Instância de Pista com o estado da animação
        """
        # === 1. GRAMADO (fundo verde cobrindo toda a tela) ===
        self._desenhar_retangulo(
            0, 0, LARGURA_TELA, ALTURA_TELA,
            (0.18, 0.55, 0.18)      # Verde gramado
        )

        # Detalhes do gramado: faixas alternadas mais escuras para textura visual
        for i in range(0, LARGURA_TELA, 40):
            if (i // 40) % 2 == 0:
                # Aplica textura apenas fora da pista (no gramado)
                if i + 20 < pista.esquerda - 15:
                    self._desenhar_retangulo(
                        i, 0, i + 20, ALTURA_TELA,
                        (0.15, 0.48, 0.15)  # Verde um pouco mais escuro
                    )
                elif i > pista.direita + 15:
                    self._desenhar_retangulo(
                        i, 0, i + 20, ALTURA_TELA,
                        (0.15, 0.48, 0.15)
                    )

        # === 2. ACOSTAMENTO (faixas de terra nas bordas da pista) ===
        largura_acostamento = 15
        # Acostamento esquerdo
        self._desenhar_retangulo(
            pista.esquerda - largura_acostamento, 0,
            pista.esquerda, ALTURA_TELA,
            (0.45, 0.38, 0.25)      # Cor de terra/areia
        )
        # Acostamento direito
        self._desenhar_retangulo(
            pista.direita, 0,
            pista.direita + largura_acostamento, ALTURA_TELA,
            (0.45, 0.38, 0.25)
        )

        # === 3. PISTA DE ASFALTO (retângulo cinza escuro) ===
        self._desenhar_retangulo(
            pista.esquerda, 0,
            pista.direita, ALTURA_TELA,
            (0.28, 0.28, 0.32)      # Cinza escuro (asfalto)
        )

        # === 4. BORDAS DA PISTA (linhas brancas contínuas) ===
        largura_borda = 4
        # Borda esquerda
        self._desenhar_retangulo(
            pista.esquerda - largura_borda // 2, 0,
            pista.esquerda + largura_borda // 2, ALTURA_TELA,
            (1.0, 1.0, 1.0)        # Branco puro
        )
        # Borda direita
        self._desenhar_retangulo(
            pista.direita - largura_borda // 2, 0,
            pista.direita + largura_borda // 2, ALTURA_TELA,
            (1.0, 1.0, 1.0)
        )

        # === 5. FAIXAS CENTRAIS TRACEJADAS ANIMADAS ===
        # Duas colunas de faixas tracejadas dividem a pista em 3 faixas
        self._desenhar_faixas_tracejadas(pista, pista.faixa_esquerda_x)
        self._desenhar_faixas_tracejadas(pista, pista.faixa_direita_x)

    def _desenhar_faixas_tracejadas(self, pista, posicao_x):
        """
        Desenha uma coluna de faixas tracejadas com animação vertical.

        As faixas começam abaixo da tela (offset negativo baseado no
        deslocamento) e se repetem até acima da tela, criando o
        efeito visual de estrada em movimento contínuo.

        A cada frame, o deslocamento aumenta proporcionalmente à
        velocidade do jogador, fazendo as faixas "descerem".

        Parâmetros:
            pista: Instância de Pista com o deslocamento atual
            posicao_x: Coordenada X central da coluna de faixas
        """
        # Inicia a primeira faixa abaixo da tela (baseado no deslocamento)
        y = -pista.deslocamento_faixas
        meia_largura = pista.largura_faixa

        # Desenha faixas de baixo para cima até cobrir toda a tela
        while y < ALTURA_TELA + pista.espacamento_faixas:
            # Cada faixa é um retângulo amarelo estreito
            self._desenhar_retangulo(
                posicao_x - meia_largura, y,
                posicao_x + meia_largura, y + pista.comprimento_faixa,
                (1.0, 0.9, 0.3)    # Amarelo (cor padrão de faixa central)
            )
            # Avança para a próxima faixa (espaçamento entre traços)
            y += pista.espacamento_faixas

    # ====================================================================
    # DESENHO DOS CARROS
    # ====================================================================

    def _desenhar_carro_jogador(self, jogador):
        """
        Desenha o carro do jogador com todos os seus componentes visuais.

        O carro é composto por múltiplas camadas de polígonos:
            1. Rodas (4 retângulos escuros nas extremidades)
            2. Corpo principal (polígono azul aerodinâmico)
            3. Contorno do corpo (borda mais escura para definição)
            4. Faixa decorativa central (racing stripe azul claro)
            5. Cabine/para-brisa (polígono azul claro translúcido)
            6. Faróis traseiros (2 retângulos vermelhos)

        Quando invencível após uma colisão, o carro pisca (alterna
        entre visível e invisível) como feedback visual.

        Todas as transformações geométricas são aplicadas MANUALMENTE
        usando o módulo transformacoes.py.

        Parâmetros:
            jogador: Instância de Jogador com posição e ângulo atuais
        """
        # --- Efeito de piscar durante invencibilidade ---
        if jogador.invencivel:
            # Alterna visibilidade a cada ~0.1 segundo
            # int(tempo * 10) gera uma sequência 0, 1, 2, 3...
            # O módulo 2 alterna entre par (mostra) e ímpar (esconde)
            if int(jogador.tempo_invencibilidade * 10) % 2 == 0:
                return  # Não desenha neste frame → efeito de piscar

        # Posição e ângulo atuais do jogador
        posicao = (jogador.x, jogador.y)
        angulo = jogador.angulo

        # 1. RODAS: 4 retângulos escuros (camada mais ao fundo do carro)
        for roda in jogador.modelo_rodas:
            # Aplica transformação manual (rotação + translação) em cada roda
            vertices_roda = transformar(roda, posicao, angulo)
            self._desenhar_poligono(vertices_roda, (0.12, 0.12, 0.12))

        # 2. CORPO PRINCIPAL: polígono azul escuro
        vertices_corpo = transformar(jogador.modelo_corpo, posicao, angulo)
        self._desenhar_poligono(vertices_corpo, (0.10, 0.30, 0.85))

        # 3. CONTORNO DO CORPO: borda mais escura para destacar a forma
        self._desenhar_poligono_contorno(vertices_corpo, (0.05, 0.15, 0.50))

        # 4. FAIXA DECORATIVA: "racing stripe" central (azul mais claro)
        vertices_faixa = transformar(MODELO_JOGADOR_FAIXA, posicao, angulo)
        self._desenhar_poligono(vertices_faixa, (0.20, 0.50, 1.0))

        # 5. CABINE / PARA-BRISA: polígono azul claro (simula vidro)
        vertices_cabine = transformar(jogador.modelo_cabine, posicao, angulo)
        self._desenhar_poligono(vertices_cabine, (0.35, 0.60, 0.95))

        # 6. FARÓIS TRASEIROS: 2 retângulos vermelhos na traseira
        vertices_farol_esq = transformar(MODELO_JOGADOR_FAROL_ESQ, posicao, angulo)
        vertices_farol_dir = transformar(MODELO_JOGADOR_FAROL_DIR, posicao, angulo)
        self._desenhar_poligono(vertices_farol_esq, (0.9, 0.1, 0.1))
        self._desenhar_poligono(vertices_farol_dir, (0.9, 0.1, 0.1))

    def _desenhar_carro_inimigo(self, inimigo):
        """
        Desenha um carro inimigo com todos os seus componentes visuais.

        O inimigo é rotacionado 180° (π radianos) em relação ao modelo
        original, pois está vindo na direção oposta (contra o jogador).
        Esta rotação demonstra a aplicação manual da transformação de
        rotação sobre os vértices.

        Estrutura visual:
            1. Rodas (4 retângulos escuros)
            2. Corpo principal (polígono com cor aleatória)
            3. Contorno do corpo (borda escura)
            4. Grade dianteira (detalhe cinza)
            5. Cabine (versão escurecida da cor do corpo)

        Parâmetros:
            inimigo: Instância de Inimigo com posição, ângulo e cor
        """
        posicao = (inimigo.x, inimigo.y)
        angulo = inimigo.angulo  # π radianos = 180° (virado para baixo)

        # 1. RODAS: retângulos escuros nas extremidades
        for roda in inimigo.modelo_rodas:
            vertices_roda = transformar(roda, posicao, angulo)
            self._desenhar_poligono(vertices_roda, (0.12, 0.12, 0.12))

        # 2. CORPO PRINCIPAL: polígono com a cor aleatória do inimigo
        vertices_corpo = transformar(inimigo.modelo_corpo, posicao, angulo)
        self._desenhar_poligono(vertices_corpo, inimigo.cor_corpo)

        # 3. CONTORNO: versão escurecida (50%) da cor do corpo
        cor_contorno = tuple(c * 0.5 for c in inimigo.cor_corpo)
        self._desenhar_poligono_contorno(vertices_corpo, cor_contorno)

        # 4. GRADE DIANTEIRA: retângulo cinza (detalhe decorativo)
        vertices_grade = transformar(MODELO_INIMIGO_GRADE, posicao, angulo)
        self._desenhar_poligono(vertices_grade, (0.6, 0.6, 0.6))

        # 5. CABINE: versão mais escura (60%) da cor do corpo
        vertices_cabine = transformar(inimigo.modelo_cabine, posicao, angulo)
        self._desenhar_poligono(vertices_cabine, inimigo.cor_cabine)

    # ====================================================================
    # DESENHO DO HUD (Heads-Up Display / Interface do Usuário)
    # ====================================================================

    def _desenhar_hud(self, modelo):
        """
        Desenha a interface do usuário sobreposta ao jogo.

        Elementos do HUD:
            - Canto superior direito: 3 indicadores de vida (círculos)
            - Canto superior esquerdo: painel com velocidade e pontuação
            - Abaixo do painel: barra visual de velocidade

        Parâmetros:
            modelo: Instância de ModeloJogo com estado atual
        """
        jogador = modelo.jogador

        # === INDICADOR DE VIDAS (canto superior direito) ===
        # 3 círculos: verde = vida ativa, vermelho = vida perdida
        for i in range(3):
            # Posiciona os círculos da direita para a esquerda
            centro_x = LARGURA_TELA - 30 - i * 35
            centro_y = ALTURA_TELA - 30

            if i < jogador.vidas:
                # VIDA ATIVA: círculo verde com efeito de brilho
                self._desenhar_circulo(centro_x, centro_y, 13, (0.15, 0.70, 0.15))
                # Pequeno reflexo de luz (círculo menor e mais claro)
                self._desenhar_circulo(centro_x - 3, centro_y + 3, 4, (0.30, 0.90, 0.30))
            else:
                # VIDA PERDIDA: círculo vermelho com interior escuro
                self._desenhar_circulo(centro_x, centro_y, 13, (0.70, 0.15, 0.15))
                self._desenhar_circulo(centro_x, centro_y, 5, (0.50, 0.10, 0.10))

            # Contorno branco ao redor de cada indicador
            self._desenhar_circulo_contorno(centro_x, centro_y, 13, (1.0, 1.0, 1.0))

        # === PAINEL DE INFORMAÇÕES (canto superior esquerdo) ===
        # Fundo semi-transparente para melhorar legibilidade do texto
        self._desenhar_retangulo(
            5, ALTURA_TELA - 70,
            220, ALTURA_TELA - 5,
            (0, 0, 0, 0.5)         # Preto com 50% de transparência
        )

        # Texto: Velocidade atual
        texto_vel = f"Velocidade: {int(jogador.velocidade)} km/h"
        self._renderizar_texto(texto_vel, 12, ALTURA_TELA - 28, self.fonte_pequena)

        # Texto: Pontuação acumulada
        texto_pontos = f"Pontuacao: {int(modelo.pontuacao)}"
        self._renderizar_texto(texto_pontos, 12, ALTURA_TELA - 50, self.fonte_pequena)

        # === BARRA VISUAL DE VELOCIDADE ===
        self._desenhar_barra_velocidade(jogador)

    def _desenhar_barra_velocidade(self, jogador):
        """
        Desenha uma barra de progresso representando a velocidade atual.

        A barra muda de cor conforme a velocidade aumenta:
            - Verde:    velocidade baixa (seguro)
            - Amarelo:  velocidade média
            - Vermelho: velocidade alta (perigoso)

        Este gradiente de cor é calculado usando interpolação linear
        baseada na proporção da velocidade atual em relação aos limites.

        Parâmetros:
            jogador: Instância de Jogador com velocidade atual
        """
        # Posição e dimensões da barra
        barra_x = 12
        barra_y = ALTURA_TELA - 65
        barra_largura = 195
        barra_altura = 10

        # Fundo da barra (cinza escuro = capacidade total)
        self._desenhar_retangulo(
            barra_x, barra_y,
            barra_x + barra_largura, barra_y + barra_altura,
            (0.2, 0.2, 0.2)
        )

        # Calcula a proporção da velocidade (0.0 = mínima, 1.0 = máxima)
        proporcao = (jogador.velocidade - jogador.velocidade_minima) / \
                    (jogador.velocidade_maxima - jogador.velocidade_minima)
        proporcao = max(0.0, min(1.0, proporcao))  # Limita entre 0 e 1

        # Calcula a cor usando interpolação linear (gradiente)
        if proporcao < 0.5:
            # De VERDE para AMARELO (primeira metade)
            r = proporcao * 2       # 0.0 → 1.0
            g = 0.8                 # Constante
        else:
            # De AMARELO para VERMELHO (segunda metade)
            r = 1.0                 # Constante
            g = 0.8 * (1.0 - (proporcao - 0.5) * 2)  # 0.8 → 0.0

        # Preenchimento da barra (largura proporcional à velocidade)
        self._desenhar_retangulo(
            barra_x, barra_y,
            barra_x + barra_largura * proporcao, barra_y + barra_altura,
            (r, g, 0.1)
        )

        # Contorno da barra (borda cinza)
        glLineWidth(1.0)
        glColor3f(0.6, 0.6, 0.6)
        glBegin(GL_LINE_LOOP)
        glVertex2f(barra_x, barra_y)
        glVertex2f(barra_x + barra_largura, barra_y)
        glVertex2f(barra_x + barra_largura, barra_y + barra_altura)
        glVertex2f(barra_x, barra_y + barra_altura)
        glEnd()

    # ====================================================================
    # TELA DE GAME OVER
    # ====================================================================

    def _desenhar_tela_game_over(self, modelo):
        """
        Desenha a tela de Game Over sobre o jogo congelado.

        Elementos:
            1. Overlay escuro semi-transparente cobrindo toda a tela
            2. Painel central com borda vermelha
            3. Texto "GAME OVER" em vermelho grande
            4. Pontuação final
            5. Instrução para reiniciar

        Parâmetros:
            modelo: Instância de ModeloJogo com pontuação final
        """
        # 1. OVERLAY: retângulo escuro semi-transparente sobre toda a tela
        self._desenhar_retangulo(
            0, 0, LARGURA_TELA, ALTURA_TELA,
            (0, 0, 0, 0.65)        # Preto com 65% de opacidade
        )

        # 2. PAINEL CENTRAL: retângulo escuro com borda
        painel_x = LARGURA_TELA // 2 - 180
        painel_y = ALTURA_TELA // 2 - 80
        painel_r = LARGURA_TELA // 2 + 180
        painel_t = ALTURA_TELA // 2 + 80

        # Fundo do painel
        self._desenhar_retangulo(
            painel_x, painel_y, painel_r, painel_t,
            (0.1, 0.1, 0.15, 0.9)
        )

        # Borda do painel (vermelha para indicar perigo/fim)
        glLineWidth(2.0)
        glColor3f(0.8, 0.2, 0.2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(painel_x, painel_y)
        glVertex2f(painel_r, painel_y)
        glVertex2f(painel_r, painel_t)
        glVertex2f(painel_x, painel_t)
        glEnd()
        glLineWidth(1.0)

        # 3. TEXTO "GAME OVER" (grande, vermelho, centralizado)
        self._renderizar_texto(
            "GAME OVER",
            LARGURA_TELA // 2 - 130,
            ALTURA_TELA // 2 + 20,
            self.fonte_titulo,
            (255, 60, 60)
        )

        # 4. PONTUAÇÃO FINAL
        self._renderizar_texto(
            f"Pontuacao Final: {int(modelo.pontuacao)}",
            LARGURA_TELA // 2 - 95,
            ALTURA_TELA // 2 - 15,
            self.fonte_media,
            (255, 255, 255)
        )

        # 5. INSTRUÇÃO PARA REINICIAR
        self._renderizar_texto(
            "Pressione  R  para reiniciar",
            LARGURA_TELA // 2 - 120,
            ALTURA_TELA // 2 - 55,
            self.fonte_media,
            (200, 200, 200)
        )

    # ====================================================================
    # RENDERIZAÇÃO DE TEXTO (Pygame → Textura OpenGL)
    # ====================================================================

    def _renderizar_texto(self, texto, x, y, fonte=None, cor=(255, 255, 255)):
        """
        Renderiza texto na tela usando Pygame + textura OpenGL.

        Como OpenGL não possui suporte nativo a texto, utilizamos
        a engine de fontes do Pygame para gerar a imagem do texto
        PROGRAMATICAMENTE (sem carregar arquivos de imagem externos),
        e então convertemos essa imagem em uma textura OpenGL para
        desenhar como um quad texturizado.

        Processo detalhado:
            1. Pygame renderiza o texto em uma Surface (imagem na RAM)
            2. A Surface é convertida para formato RGBA (com alpha)
            3. Os bytes são extraídos e enviados para a GPU como textura
            4. Um quad (retângulo) texturizado é desenhado na posição
            5. A textura temporária é deletada para liberar memória

        NOTA: Este método NÃO viola a restrição de "proibido carregar
        imagens externas", pois o texto é gerado internamente pelo
        Pygame usando fontes do sistema operacional.

        Parâmetros:
            texto: String com o texto a ser exibido
            x, y: Posição do canto inferior esquerdo na tela
            fonte: Objeto pygame.font.Font (None = fonte_media)
            cor: Tupla (R, G, B) com valores de 0 a 255
        """
        if fonte is None:
            fonte = self.fonte_media

        # === PASSO 1: Renderiza o texto com Pygame ===
        # font.render(texto, antialias, cor) → retorna Surface
        # antialias=True suaviza as bordas das letras
        # Sem cor de fundo → fundo transparente (alpha = 0)
        superficie_texto = fonte.render(texto, True, cor)

        # === PASSO 2: Converte para formato RGBA com canal alpha ===
        # Cria uma nova superfície com flag SRCALPHA para garantir
        # que o canal alpha funcione corretamente
        superficie_rgba = pygame.Surface(
            superficie_texto.get_size(),
            pygame.SRCALPHA    # Habilita transparência per-pixel
        )
        superficie_rgba.blit(superficie_texto, (0, 0))

        # Extrai os bytes da superfície no formato RGBA
        # O parâmetro True inverte verticalmente (Y-flip) porque:
        #   - Pygame: Y cresce para BAIXO (0 = topo)
        #   - OpenGL: Y cresce para CIMA (0 = base)
        dados = pygame.image.tostring(superficie_rgba, "RGBA", True)
        largura = superficie_rgba.get_width()
        altura = superficie_rgba.get_height()

        # === PASSO 3: Cria textura OpenGL temporária ===
        textura_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, textura_id)

        # Configura filtros de textura (interpolação linear para suavidade)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        # Envia os pixels para a GPU como textura 2D
        glTexImage2D(
            GL_TEXTURE_2D,      # Tipo de textura
            0,                  # Nível de mipmap (0 = base)
            GL_RGBA,            # Formato interno (com alpha)
            largura, altura,    # Dimensões
            0,                  # Borda (sempre 0)
            GL_RGBA,            # Formato dos dados de entrada
            GL_UNSIGNED_BYTE,   # Tipo de cada componente (0-255)
            dados               # Bytes da imagem
        )

        # === PASSO 4: Desenha um quad texturizado ===
        glEnable(GL_TEXTURE_2D)     # Habilita mapeamento de textura
        glColor4f(1, 1, 1, 1)       # Branco = sem alteração na cor da textura

        glBegin(GL_QUADS)
        # Mapeia coordenadas de textura (0-1) para coordenadas de tela (pixels)
        # (s, t) → coordenadas de textura; (x, y) → coordenadas de tela
        glTexCoord2f(0, 0); glVertex2f(x, y)                       # Inferior esquerdo
        glTexCoord2f(1, 0); glVertex2f(x + largura, y)             # Inferior direito
        glTexCoord2f(1, 1); glVertex2f(x + largura, y + altura)    # Superior direito
        glTexCoord2f(0, 1); glVertex2f(x, y + altura)              # Superior esquerdo
        glEnd()

        glDisable(GL_TEXTURE_2D)    # Desabilita texturas para primitivas seguintes

        # === PASSO 5: Limpa a textura temporária (libera memória GPU) ===
        glDeleteTextures(1, [textura_id])
