"""
main.py - Ponto de entrada do jogo. Inicializa o Pygame, configura o contexto OpenGL e executa o game loop principal.
"""
import pygame
from pygame.locals import DOUBLEBUF, OPENGL

from modelo import ModeloJogo, LARGURA_TELA, ALTURA_TELA
from visao import Renderizador
from controlador import Controlador


def main():
    """Função principal que inicializa o jogo e roda o loop contínuo de renderização e lógica."""
    # 1. Inicializa o Pygame
    pygame.init()

    # 2. Configura a janela com double buffering e suporte a OpenGL
    tela = pygame.display.set_mode(
        (LARGURA_TELA, ALTURA_TELA),
        DOUBLEBUF | OPENGL
    )
    pygame.display.set_caption("Corrida Top-Down - Computacao Grafica UFU")

    # 3. Cria as instâncias das camadas MVC
    modelo = ModeloJogo()
    visao = Renderizador()
    controlador = Controlador(modelo)

    # 4. Configura o relógio limitador de FPS
    relogio = pygame.time.Clock()
    FPS_ALVO = 60

    rodando = True
    while rodando:
        # Calcula o delta time em segundos
        delta_time_ms = relogio.tick(FPS_ALVO)
        delta_time = delta_time_ms / 1000.0
        delta_time = min(delta_time, 0.05)  # Limite máximo de segurança

        # ETAPA 1: Processar eventos discretos de entrada
        eventos = pygame.event.get()
        rodando = controlador.processar_entrada(eventos)

        # ETAPA 2: Atualizar a lógica do modelo com base no tempo decorrido
        controlador.atualizar(delta_time)

        # ETAPA 3: Renderizar os elementos gráficos com PyOpenGL
        visao.renderizar(modelo)

        # ETAPA 4: Trocar os buffers de tela (Double Buffering)
        pygame.display.flip()

    # Encerra o Pygame ao sair do loop
    pygame.quit()


if __name__ == "__main__":
    main()
