"""
==========================================================================
main.py - Ponto de Entrada Principal do Jogo de Corrida Top-Down
==========================================================================

Este módulo implementa o GAME LOOP principal, que é o coração de
qualquer jogo. O loop segue o padrão clássico de 3 etapas:

    ┌─────────────────────────────────────────────┐
    │           GAME LOOP PRINCIPAL                │
    │                                             │
    │   1. PROCESSAR ENTRADA  (Input)             │
    │      → Captura teclas e eventos             │
    │      → Controlador processa                 │
    │                                             │
    │   2. ATUALIZAR LÓGICA   (Update)            │
    │      → Posições, velocidades, colisões      │
    │      → Controlador atualiza Modelo          │
    │                                             │
    │   3. RENDERIZAR         (Render)            │
    │      → Desenha tudo na tela                 │
    │      → Visão lê Modelo e renderiza          │
    │                                             │
    │   4. TROCAR BUFFERS     (Display Flip)      │
    │      → Mostra o frame pronto ao jogador     │
    │                                             │
    │   Repetir até o jogador fechar o jogo       │
    └─────────────────────────────────────────────┘

Tecnologias utilizadas:
    - Pygame: Gerenciamento da janela, eventos de entrada e controle de FPS
    - PyOpenGL: Renderização gráfica com primitivas OpenGL

Arquitetura MVC (Model-View-Controller):
    - Modelo (modelo.py):         Dados e estado do jogo
    - Visão (visao.py):           Renderização com OpenGL
    - Controlador (controlador.py): Lógica e processamento de entrada

Delta Time:
    O tempo entre frames (delta_time) é usado para fazer o movimento
    ser independente do FPS. Sem delta time, o jogo rodaria mais rápido
    em computadores mais potentes e mais lento em computadores antigos.

Autor: Computação Gráfica - UFU 2026/1
==========================================================================
"""
import pygame
from pygame.locals import DOUBLEBUF, OPENGL

from modelo import ModeloJogo, LARGURA_TELA, ALTURA_TELA
from visao import Renderizador
from controlador import Controlador


def main():
    """
    Função principal que inicializa e executa o jogo.

    Fluxo de execução:
        1. Inicializa Pygame com contexto OpenGL
        2. Cria os componentes MVC (Modelo, Visão, Controlador)
        3. Configura o relógio para controle de FPS
        4. Executa o game loop principal
        5. Encerra Pygame ao sair do loop
    """
    # ================================================================
    # FASE 1: INICIALIZAÇÃO DO PYGAME E OPENGL
    # ================================================================

    # Inicializa todos os módulos do Pygame (vídeo, áudio, fontes, etc.)
    pygame.init()

    # Cria a janela do jogo com suporte a OpenGL
    # Flags utilizadas:
    #   DOUBLEBUF: Double Buffering - Usa dois buffers de tela alternados
    #              para evitar flickering (cintilação). Enquanto um buffer
    #              é exibido, o outro é desenhado em background.
    #   OPENGL:    Cria um contexto OpenGL associado à janela Pygame,
    #              permitindo usar funções do PyOpenGL para renderização.
    tela = pygame.display.set_mode(
        (LARGURA_TELA, ALTURA_TELA),
        DOUBLEBUF | OPENGL
    )

    # Define o título da janela
    pygame.display.set_caption("Corrida Top-Down - Computacao Grafica UFU")

    # ================================================================
    # FASE 2: CRIAÇÃO DOS COMPONENTES MVC
    # ================================================================
    # A separação em Model-View-Controller permite que cada camada
    # seja desenvolvida e testada independentemente.

    # MODELO: Contém todos os dados e estado do jogo
    # (posições dos carros, vidas, pontuação, estado do jogo, etc.)
    modelo = ModeloJogo()

    # VISÃO: Responsável por toda a renderização gráfica com OpenGL
    # (desenhar pista, carros, HUD, tela de game over)
    # Inicializa o contexto OpenGL (projeção ortográfica, blending, etc.)
    visao = Renderizador()

    # CONTROLADOR: Gerencia a lógica do jogo e entrada do jogador
    # Recebe referência ao Modelo para atualizar seus dados
    controlador = Controlador(modelo)

    # ================================================================
    # FASE 3: CONFIGURAÇÃO DO CONTROLE DE TEMPO
    # ================================================================

    # Relógio do Pygame para controle preciso de tempo entre frames
    relogio = pygame.time.Clock()

    # FPS alvo: o jogo tentará manter 60 frames por segundo
    # O tick() do relógio adicionará delays para não ultrapassar este valor
    FPS_ALVO = 60

    # ================================================================
    # FASE 4: GAME LOOP PRINCIPAL
    # ================================================================
    # O loop repete as 3 etapas fundamentais (Input → Update → Render)
    # a cada frame até que o jogador decida sair.

    rodando = True
    while rodando:

        # --- Cálculo do DELTA TIME ---
        # relogio.tick(FPS_ALVO):
        #   - Limita o framerate para no máximo FPS_ALVO
        #   - Retorna o tempo decorrido desde a última chamada (em ms)
        #
        # Dividimos por 1000 para converter milissegundos → segundos
        # Exemplo: 60 FPS → tick retorna ~16.67ms → delta_time ≈ 0.01667s
        delta_time_ms = relogio.tick(FPS_ALVO)
        delta_time = delta_time_ms / 1000.0

        # Limite de segurança para o delta time:
        # Se o jogo travar momentaneamente (ao mover a janela, por exemplo),
        # o delta_time pode ser muito alto, causando "saltos" na física.
        # Limitamos a 50ms (equivalente a 20 FPS mínimos de simulação).
        delta_time = min(delta_time, 0.05)

        # --- ETAPA 1: PROCESSAR ENTRADA ---
        # Coleta todos os eventos acumulados do Pygame desde o último frame
        # (cliques, teclas, fechar janela, etc.)
        eventos = pygame.event.get()

        # O Controlador processa os eventos e retorna False para encerrar
        rodando = controlador.processar_entrada(eventos)

        # --- ETAPA 2: ATUALIZAR LÓGICA ---
        # O Controlador atualiza o Modelo com base no delta_time:
        # - Move o jogador conforme teclas pressionadas
        # - Move os inimigos
        # - Verifica colisões
        # - Atualiza pontuação e dificuldade
        controlador.atualizar(delta_time)

        # --- ETAPA 3: RENDERIZAR ---
        # A Visão lê o estado atual do Modelo e desenha tudo na tela
        # usando primitivas OpenGL (polígonos, linhas, círculos)
        visao.renderizar(modelo)

        # --- ETAPA 4: TROCAR BUFFERS (Double Buffering) ---
        # pygame.display.flip() troca o buffer traseiro (onde acabamos
        # de desenhar) com o buffer frontal (exibido na tela).
        # Isso garante que o jogador sempre veja um frame completo,
        # sem artefatos visuais de desenho parcial (tearing/flickering).
        pygame.display.flip()

    # ================================================================
    # FASE 5: ENCERRAMENTO
    # ================================================================
    # Libera todos os recursos do Pygame (janela, áudio, etc.)
    pygame.quit()


# ========================================================================
# PONTO DE ENTRADA DO SCRIPT
# ========================================================================
# A condição __name__ == "__main__" garante que o jogo só inicia
# quando este arquivo é executado diretamente (python main.py),
# e não quando é importado como módulo por outro arquivo.
if __name__ == "__main__":
    main()
