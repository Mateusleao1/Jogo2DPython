"""
==========================================================================
controlador.py - Camada de Controlador (Controller) do padrão MVC
==========================================================================

Este módulo gerencia toda a lógica do jogo e o processamento de entrada,
servindo como intermediário entre o Modelo (dados) e a Visão (renderização).

Responsabilidades do Controlador:
    - Processar eventos de entrada do Pygame (teclado, fechar janela)
    - Atualizar o estado do Modelo a cada frame (posições, velocidades)
    - Gerenciar o ciclo de vida dos inimigos (spawning e remoção)
    - Executar a detecção de colisão MANUAL (AABB)
    - Controlar a progressão de dificuldade
    - Gerenciar transições de estado (jogando ↔ game over)

Todos os movimentos utilizam DELTA TIME (tempo entre frames) para
garantir velocidade consistente independente do FPS.

Fórmula de movimento com delta time:
    nova_posição = posição_atual + velocidade × delta_time

Autor: Computação Gráfica - UFU 2026/1
==========================================================================
"""
import random
import math
import pygame

from modelo import (
    LARGURA_TELA, ALTURA_TELA,
    PISTA_ESQUERDA, PISTA_DIREITA,
    EstadoJogo, Inimigo
)
from colisao import calcular_aabb, verificar_colisao_aabb, reduzir_aabb


class Controlador:
    """
    Classe principal do Controlador no padrão MVC.

    Recebe uma referência ao Modelo (dados do jogo) e é responsável
    por processar toda a entrada do jogador e atualizar a lógica.

    O Controlador NÃO desenha nada na tela (isso é tarefa da Visão).
    """

    def __init__(self, modelo):
        """
        Inicializa o controlador com uma referência ao modelo do jogo.

        Parâmetros:
            modelo: Instância de ModeloJogo contendo todo o estado
        """
        self.modelo = modelo

    # ====================================================================
    # PROCESSAMENTO DE ENTRADA (EVENTOS DISCRETOS)
    # ====================================================================

    def processar_entrada(self, eventos):
        """
        Processa os eventos discretos de entrada do Pygame.

        Eventos discretos são aqueles que acontecem uma única vez
        (pressionar uma tecla, fechar a janela), diferente de
        teclas mantidas pressionadas que são verificadas continuamente
        no método atualizar().

        Tipos de eventos tratados:
            - QUIT: Jogador fechou a janela → encerra o jogo
            - KEYDOWN + ESC: Jogador pressionou Escape → encerra
            - KEYDOWN + R: Jogador pressionou R no Game Over → reinicia

        Parâmetros:
            eventos: Lista de eventos pygame.event.Event

        Retorna:
            True se o jogo deve continuar rodando
            False se o jogo deve encerrar
        """
        for evento in eventos:
            # Verifica se o jogador fechou a janela (clicou no X)
            if evento.type == pygame.QUIT:
                return False

            # Verifica teclas pressionadas (eventos de KEYDOWN)
            if evento.type == pygame.KEYDOWN:
                # ESC → Sair do jogo
                if evento.key == pygame.K_ESCAPE:
                    return False

                # R → Reiniciar (somente quando em Game Over)
                if evento.key == pygame.K_r:
                    if self.modelo.estado == EstadoJogo.GAME_OVER:
                        self.modelo.reiniciar()

        return True  # Jogo continua rodando

    # ====================================================================
    # ATUALIZAÇÃO DA LÓGICA DO JOGO (chamada a cada frame)
    # ====================================================================

    def atualizar(self, delta_time):
        """
        Atualiza toda a lógica do jogo para o frame atual.

        Esta é a função central do game loop, responsável por:
            1. Processar movimento contínuo do jogador (teclas mantidas)
            2. Limitar o jogador dentro da pista
            3. Atualizar a animação das faixas da pista
            4. Gerenciar a invencibilidade temporária
            5. Gerar novos inimigos (sistema de spawn)
            6. Mover inimigos e remover os que saíram da tela
            7. Detectar colisões (AABB manual)
            8. Atualizar pontuação e progressão de dificuldade

        DELTA TIME: Todos os cálculos de posição utilizam delta_time
        para garantir velocidade consistente. Exemplo:
            posição += velocidade × delta_time
        Se delta_time = 1/60 (60 FPS), o deslocamento é pequeno.
        Se delta_time = 1/30 (30 FPS), o deslocamento é o dobro.
        Em ambos os casos, a distância por segundo é a mesma.

        Parâmetros:
            delta_time: Tempo em segundos desde o último frame
        """
        # Não atualiza nada se o jogo está em Game Over
        if self.modelo.estado != EstadoJogo.JOGANDO:
            return

        modelo = self.modelo
        jogador = modelo.jogador

        # ================================================================
        # 1. PROCESSAMENTO DE TECLAS MANTIDAS (movimento contínuo)
        # ================================================================
        # pygame.key.get_pressed() retorna um dicionário com o estado
        # atual de TODAS as teclas (True = pressionada, False = solta)
        teclas = pygame.key.get_pressed()

        # --- Aceleração (W) e Frenagem (S) ---
        if teclas[pygame.K_w]:
            # W pressionado → Acelera (aumenta velocidade até o máximo)
            # velocidade_nova = velocidade_atual + aceleração × Δt
            jogador.velocidade += jogador.aceleracao * delta_time
            jogador.velocidade = min(jogador.velocidade, jogador.velocidade_maxima)
        elif teclas[pygame.K_s]:
            # S pressionado → Freia (diminui velocidade até o mínimo)
            # velocidade_nova = velocidade_atual - frenagem × Δt
            jogador.velocidade -= jogador.frenagem * delta_time
            jogador.velocidade = max(jogador.velocidade, jogador.velocidade_minima)

        # --- Movimento Lateral (A/D) com rotação visual ---
        # As teclas A e D movem o carro lateralmente para desviar
        # dos inimigos, e aplicam uma pequena rotação visual para
        # simular o esterçamento do carro (inclinação)
        movendo_lateral = False

        if teclas[pygame.K_a]:
            # A pressionado → Move para a ESQUERDA
            # x_novo = x_atual - velocidade_lateral × Δt
            jogador.x -= jogador.velocidade_lateral * delta_time
            movendo_lateral = True

            # Aplica rotação visual (inclina para a esquerda)
            # O ângulo positivo rotaciona no sentido anti-horário
            jogador.angulo += 3.0 * delta_time
            jogador.angulo = min(jogador.angulo, 0.15)  # Limite de ~8.6°

        if teclas[pygame.K_d]:
            # D pressionado → Move para a DIREITA
            # x_novo = x_atual + velocidade_lateral × Δt
            jogador.x += jogador.velocidade_lateral * delta_time
            movendo_lateral = True

            # Aplica rotação visual (inclina para a direita)
            # O ângulo negativo rotaciona no sentido horário
            jogador.angulo -= 3.0 * delta_time
            jogador.angulo = max(jogador.angulo, -0.15)  # Limite de ~-8.6°

        # Retorna o ângulo gradualmente a zero quando não está virando
        # Isso cria um efeito suave de "endireitamento" do carro
        if not movendo_lateral:
            if jogador.angulo > 0.01:
                jogador.angulo -= 5.0 * delta_time
                jogador.angulo = max(0, jogador.angulo)
            elif jogador.angulo < -0.01:
                jogador.angulo += 5.0 * delta_time
                jogador.angulo = min(0, jogador.angulo)
            else:
                jogador.angulo = 0.0

        # ================================================================
        # 2. LIMITAR JOGADOR DENTRO DA PISTA (barreiras laterais)
        # ================================================================
        # A margem garante que as rodas do carro não ultrapassem as bordas
        margem_pista = 18  # Aproximadamente metade da largura do carro
        jogador.x = max(PISTA_ESQUERDA + margem_pista, jogador.x)
        jogador.x = min(PISTA_DIREITA - margem_pista, jogador.x)

        # ================================================================
        # 3. ATUALIZAR ANIMAÇÃO DAS FAIXAS DA PISTA
        # ================================================================
        # As faixas tracejadas descem proporcionalmente à velocidade,
        # criando a ilusão visual de movimento para frente
        modelo.pista.atualizar(jogador.velocidade, delta_time)

        # ================================================================
        # 4. GERENCIAR INVENCIBILIDADE TEMPORÁRIA
        # ================================================================
        # Após uma colisão, o jogador fica invencível por um período
        # para ter tempo de se recuperar antes da próxima colisão
        if jogador.invencivel:
            jogador.tempo_invencibilidade += delta_time
            if jogador.tempo_invencibilidade >= jogador.duracao_invencibilidade:
                # Tempo de invencibilidade expirou → desativa proteção
                jogador.invencivel = False
                jogador.tempo_invencibilidade = 0.0

        # ================================================================
        # 5. SISTEMA DE SPAWN (geração de inimigos)
        # ================================================================
        # Acumula o tempo desde o último spawn e gera um novo inimigo
        # quando o intervalo é atingido
        modelo.tempo_desde_spawn += delta_time
        if modelo.tempo_desde_spawn >= modelo.intervalo_spawn:
            self._gerar_inimigo()
            modelo.tempo_desde_spawn = 0.0

        # ================================================================
        # 6. ATUALIZAR POSIÇÃO DOS INIMIGOS
        # ================================================================
        for inimigo in modelo.inimigos:
            # A velocidade relativa na tela é a soma da velocidade do
            # jogador com a velocidade própria do inimigo.
            # Isso simula o efeito de carros vindo na contra-mão:
            # quanto mais rápido o jogador vai, mais rápido os inimigos
            # parecem se aproximar
            velocidade_tela = jogador.velocidade + inimigo.velocidade_propria
            inimigo.y -= velocidade_tela * delta_time

        # Remove inimigos que já passaram abaixo da tela (otimização)
        # Sem isso, a lista cresceria indefinidamente e degradaria performance
        modelo.inimigos = [
            inimigo for inimigo in modelo.inimigos
            if inimigo.y > -60  # 60px de margem abaixo da tela
        ]

        # ================================================================
        # 7. DETECÇÃO DE COLISÕES (AABB Manual)
        # ================================================================
        # Só verifica colisões se o jogador NÃO está invencível
        if not jogador.invencivel:
            self._verificar_colisoes()

        # ================================================================
        # 8. ATUALIZAR PONTUAÇÃO E DIFICULDADE
        # ================================================================
        # Pontuação: aumenta proporcionalmente à velocidade
        # Quanto mais rápido, mais pontos por segundo
        modelo.pontuacao += jogador.velocidade * delta_time * 0.01

        # Tempo total de jogo (para cálculo de dificuldade)
        modelo.tempo_total += delta_time
        modelo.distancia += jogador.velocidade * delta_time

        # PROGRESSÃO DE DIFICULDADE:
        # O intervalo entre spawns diminui gradualmente ao longo do tempo,
        # fazendo com que mais inimigos apareçam conforme o jogo avança.
        # Fórmula: intervalo = max(mínimo, 1.8 - tempo × 0.015)
        modelo.intervalo_spawn = max(
            modelo.intervalo_spawn_minimo,  # Nunca menor que 0.6s
            1.8 - modelo.tempo_total * 0.015
        )

    # ====================================================================
    # GERAÇÃO DE INIMIGOS
    # ====================================================================

    def _gerar_inimigo(self):
        """
        Gera um novo carro inimigo em posição aleatória no topo da tela.

        O inimigo é posicionado aleatoriamente na largura da pista
        (com margem para não ficar nas bordas) e recebe uma velocidade
        intrínseca aleatória.

        Antes de criar o inimigo, verifica se a posição escolhida
        não está muito próxima de outro inimigo já existente no topo
        da tela, evitando sobreposição visual.
        """
        # Margem das bordas da pista (evita inimigos colados nas bordas)
        margem = 25

        # Gera posição X aleatória dentro da área válida da pista
        x = random.uniform(
            PISTA_ESQUERDA + margem,
            PISTA_DIREITA - margem
        )

        # Verifica proximidade com inimigos existentes no topo da tela
        # para evitar que dois inimigos apareçam lado a lado (sobrepostos)
        distancia_minima = 45   # Distância mínima em pixels entre inimigos
        for inimigo_existente in self.modelo.inimigos:
            # Só verifica inimigos que ainda estão perto do topo
            if inimigo_existente.y > ALTURA_TELA - 80:
                if abs(inimigo_existente.x - x) < distancia_minima:
                    # Posição muito próxima → cancela spawn deste frame
                    return

        # Define velocidade intrínseca aleatória do inimigo
        # Varia de lento (40 px/s) a rápido (180 px/s)
        velocidade = random.uniform(40, 180)

        # Cria o novo inimigo e adiciona à lista do modelo
        novo_inimigo = Inimigo(x, velocidade)
        self.modelo.inimigos.append(novo_inimigo)

    # ====================================================================
    # DETECÇÃO DE COLISÃO MANUAL (AABB)
    # ====================================================================

    def _verificar_colisoes(self):
        """
        Verifica colisões entre o jogador e todos os inimigos ativos.

        Utiliza o método de Bounding Boxes AABB implementado
        manualmente no módulo colisao.py:

            1. Obtém os vértices do jogador no espaço do mundo
               (aplicando transformações geométricas manuais)
            2. Calcula a AABB do jogador
            3. Para cada inimigo:
               a. Obtém vértices transformados do inimigo
               b. Calcula a AABB do inimigo
               c. Testa interseção AABB com o jogador
            4. Se houve colisão → aplica consequências

        Uma margem de tolerância é aplicada (reduzir_aabb) para
        tornar o teste mais justo/generoso com o jogador.

        Nota: Apenas UMA colisão é processada por frame (break)
        para evitar perder múltiplas vidas instantaneamente.
        """
        jogador = self.modelo.jogador

        # --- Calcula AABB do Jogador ---
        # 1. Obtém vértices do corpo do jogador transformados para o mundo
        #    (aplica rotação + translação manuais via transformacoes.py)
        vertices_jogador = jogador.obter_vertices_mundo()

        # 2. Calcula a AABB (retângulo envolvente alinhado aos eixos)
        aabb_jogador = calcular_aabb(vertices_jogador)

        # 3. Reduz a AABB por uma margem para tornar a colisão mais justa
        #    Sem essa redução, colisões ocorreriam nos "cantos" da AABB
        #    mesmo quando os polígonos visuais não se tocam
        aabb_jogador = reduzir_aabb(aabb_jogador, 5)

        # --- Testa colisão com cada inimigo ---
        for inimigo in self.modelo.inimigos:
            # Obtém vértices transformados do inimigo
            # (inclui rotação de 180° + translação para posição atual)
            vertices_inimigo = inimigo.obter_vertices_mundo()
            aabb_inimigo = calcular_aabb(vertices_inimigo)
            aabb_inimigo = reduzir_aabb(aabb_inimigo, 5)

            # Verifica interseção entre as duas AABBs
            if verificar_colisao_aabb(aabb_jogador, aabb_inimigo):
                # COLISÃO DETECTADA! Aplica consequências
                self._aplicar_colisao(inimigo)
                break  # Processa apenas uma colisão por frame

    def _aplicar_colisao(self, inimigo):
        """
        Aplica as consequências de uma colisão entre jogador e inimigo.

        Consequências:
            1. Remove o inimigo que colidiu da lista
            2. Diminui uma vida do jogador
            3. Ativa o período de invencibilidade temporária
            4. Verifica se as vidas acabaram → Game Over

        O período de invencibilidade (2 segundos) impede que o jogador
        perca múltiplas vidas em sequência por estar em contato
        prolongado com um inimigo.

        Parâmetros:
            inimigo: Instância do Inimigo que colidiu com o jogador
        """
        jogador = self.modelo.jogador

        # 1. Remove o inimigo que colidiu da cena
        if inimigo in self.modelo.inimigos:
            self.modelo.inimigos.remove(inimigo)

        # 2. Diminui uma vida do jogador
        jogador.vidas -= 1

        # 3. Ativa invencibilidade temporária (proteção pós-colisão)
        jogador.invencivel = True
        jogador.tempo_invencibilidade = 0.0

        # 4. Verifica Game Over (todas as vidas perdidas)
        if jogador.vidas <= 0:
            self.modelo.estado = EstadoJogo.GAME_OVER
