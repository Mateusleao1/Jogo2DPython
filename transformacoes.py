"""
==========================================================================
transformacoes.py - Módulo de Transformações Geométricas 2D Manuais
==========================================================================

Este módulo implementa as transformações geométricas fundamentais
(translação, rotação e escala) de forma MANUAL, aplicando as fórmulas
matemáticas diretamente sobre os vértices dos objetos.

NÃO são utilizadas funções embutidas de transformação do OpenGL ou
Pygame. Todas as operações são feitas com multiplicação de matrizes
aplicadas explicitamente sobre cada vértice.

Fórmulas matemáticas utilizadas:

TRANSLAÇÃO:
    x' = x + tx
    y' = y + ty

ROTAÇÃO (em torno da origem):
    x' = x * cos(θ) - y * sin(θ)
    y' = x * sin(θ) + y * cos(θ)

ESCALA (em torno da origem):
    x' = x * sx
    y' = y * sy

Ordem de composição (SRT): Escala → Rotação → Translação

Autor: Computação Gráfica - UFU 2026/1
==========================================================================
"""
import math


def translacao(vertices, tx, ty):
    """
    Aplica uma translação (deslocamento) a todos os vértices.

    A translação move cada ponto (x, y) para uma nova posição
    (x + tx, y + ty), onde tx e ty são os deslocamentos nos
    eixos X e Y respectivamente.

    Matematicamente, equivale a multiplicar pela matriz:
        | 1  0  tx |   | x |   | x + tx |
        | 0  1  ty | × | y | = | y + ty |
        | 0  0   1 |   | 1 |   |    1   |

    Parâmetros:
        vertices: Lista de tuplas (x, y) representando os vértices
        tx: Deslocamento no eixo X (positivo = direita)
        ty: Deslocamento no eixo Y (positivo = cima)

    Retorna:
        Lista de tuplas com os vértices transladados
    """
    vertices_transladados = []
    for x, y in vertices:
        # Aplica a fórmula de translação: x' = x + tx, y' = y + ty
        x_novo = x + tx
        y_novo = y + ty
        vertices_transladados.append((x_novo, y_novo))
    return vertices_transladados


def rotacao(vertices, angulo, centro_x=0, centro_y=0):
    """
    Aplica uma rotação aos vértices em torno de um ponto central.

    Para rotacionar em torno de um ponto arbitrário (cx, cy),
    a operação é decomposta em três passos:
        1. Translada o ponto para a origem: (x - cx, y - cy)
        2. Aplica a rotação pela fórmula trigonométrica
        3. Translada de volta: (x + cx, y + cy)

    A matriz de rotação 2D é:
        | cos(θ)  -sin(θ) |
        | sin(θ)   cos(θ) |

    Parâmetros:
        vertices: Lista de tuplas (x, y)
        angulo: Ângulo de rotação em RADIANOS (positivo = anti-horário)
        centro_x: Coordenada X do centro de rotação (padrão: origem)
        centro_y: Coordenada Y do centro de rotação (padrão: origem)

    Retorna:
        Lista de tuplas com os vértices rotacionados
    """
    # Pré-calcula seno e cosseno para otimização
    # (evita recalcular para cada vértice)
    cos_angulo = math.cos(angulo)
    sin_angulo = math.sin(angulo)

    vertices_rotacionados = []
    for x, y in vertices:
        # Passo 1: Translada para a origem (subtrai o centro de rotação)
        x_rel = x - centro_x
        y_rel = y - centro_y

        # Passo 2: Aplica a multiplicação pela matriz de rotação 2D
        # | cos(θ)  -sin(θ) |   | x_rel |   | x_rel*cos(θ) - y_rel*sin(θ) |
        # | sin(θ)   cos(θ) | × | y_rel | = | x_rel*sin(θ) + y_rel*cos(θ) |
        x_rot = x_rel * cos_angulo - y_rel * sin_angulo
        y_rot = x_rel * sin_angulo + y_rel * cos_angulo

        # Passo 3: Translada de volta (soma o centro de rotação)
        x_novo = x_rot + centro_x
        y_novo = y_rot + centro_y

        vertices_rotacionados.append((x_novo, y_novo))
    return vertices_rotacionados


def escala(vertices, sx, sy, centro_x=0, centro_y=0):
    """
    Aplica uma transformação de escala aos vértices em torno de um ponto central.

    Similar à rotação, para escalar em torno de um ponto arbitrário:
        1. Translada para a origem
        2. Multiplica pelos fatores de escala
        3. Translada de volta

    A matriz de escala 2D é:
        | sx  0 |
        | 0  sy |

    Parâmetros:
        vertices: Lista de tuplas (x, y)
        sx: Fator de escala no eixo X (1.0 = sem alteração, 2.0 = dobro)
        sy: Fator de escala no eixo Y (1.0 = sem alteração, 0.5 = metade)
        centro_x: Coordenada X do centro de escala
        centro_y: Coordenada Y do centro de escala

    Retorna:
        Lista de tuplas com os vértices escalados
    """
    vertices_escalados = []
    for x, y in vertices:
        # Fórmula de escala em torno do ponto (cx, cy):
        # x' = cx + (x - cx) * sx
        # y' = cy + (y - cy) * sy
        x_novo = centro_x + (x - centro_x) * sx
        y_novo = centro_y + (y - centro_y) * sy
        vertices_escalados.append((x_novo, y_novo))
    return vertices_escalados


def transformar(vertices, posicao=(0, 0), angulo=0, fator_escala=(1, 1)):
    """
    Aplica uma sequência completa de transformações: Escala → Rotação → Translação.

    A ordem das transformações é fundamental (SRT - Scale, Rotate, Translate):
        1. Primeiro aplica a ESCALA ao redor da origem do modelo
        2. Depois aplica a ROTAÇÃO ao redor da origem do modelo
        3. Por último aplica a TRANSLAÇÃO para mover à posição final

    Esta ordem garante que a escala e rotação sejam aplicadas em
    relação ao centro do próprio objeto, e depois o objeto é
    posicionado no mundo.

    Exemplo de uso:
        # Posiciona um carro em (400, 100), rotacionado 30°, escala 1.5x
        vertices_mundo = transformar(
            modelo_carro,
            posicao=(400, 100),
            angulo=math.radians(30),
            fator_escala=(1.5, 1.5)
        )

    Parâmetros:
        vertices: Lista de tuplas (x, y) - vértices do modelo centrado na origem
        posicao: Tupla (tx, ty) - posição final no espaço do mundo
        angulo: Ângulo de rotação em radianos (positivo = anti-horário)
        fator_escala: Tupla (sx, sy) - fatores de escala nos eixos X e Y

    Retorna:
        Lista de tuplas com os vértices completamente transformados
        para o espaço do mundo
    """
    resultado = list(vertices)

    # Passo 1: ESCALA ao redor da origem do modelo
    sx, sy = fator_escala
    if sx != 1.0 or sy != 1.0:
        resultado = escala(resultado, sx, sy)

    # Passo 2: ROTAÇÃO ao redor da origem do modelo
    if angulo != 0:
        resultado = rotacao(resultado, angulo)

    # Passo 3: TRANSLAÇÃO para a posição final no mundo
    tx, ty = posicao
    resultado = translacao(resultado, tx, ty)

    return resultado
