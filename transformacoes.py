"""
transformacoes.py - Módulo de transformações geométricas 2D aplicadas de forma manual.
"""
import math


def translacao(vertices, tx, ty):
    """
    Aplica uma translação (deslocamento) horizontal e vertical a uma lista de vértices.
    """
    vertices_transladados = []
    for x, y in vertices:
        x_novo = x + tx
        y_novo = y + ty
        vertices_transladados.append((x_novo, y_novo))
    return vertices_transladados


def rotacao(vertices, angulo, centro_x=0, centro_y=0):
    """
    Rotaciona uma lista de vértices em torno de um ponto central (centro_x, centro_y) usando o ângulo em radianos.
    """
    cos_angulo = math.cos(angulo)
    sin_angulo = math.sin(angulo)

    vertices_rotacionados = []
    for x, y in vertices:
        # Translada para a origem, rotaciona e translada de volta
        x_rel = x - centro_x
        y_rel = y - centro_y

        x_rot = x_rel * cos_angulo - y_rel * sin_angulo
        y_rot = x_rel * sin_angulo + y_rel * cos_angulo

        x_novo = x_rot + centro_x
        y_novo = y_rot + centro_y

        vertices_rotacionados.append((x_novo, y_novo))
    return vertices_rotacionados


def escala(vertices, sx, sy, centro_x=0, centro_y=0):
    """
    Aplica uma escala em X e Y a uma lista de vértices em relação a um ponto de referência.
    """
    vertices_escalados = []
    for x, y in vertices:
        x_novo = centro_x + (x - centro_x) * sx
        y_novo = centro_y + (y - centro_y) * sy
        vertices_escalados.append((x_novo, y_novo))
    return vertices_escalados


def transformar(vertices, posicao=(0, 0), angulo=0, fator_escala=(1, 1)):
    """
    Aplica a sequência completa de transformações (Escala -> Rotação -> Translação) a um conjunto de vértices.
    """
    resultado = list(vertices)

    # 1. Escala
    sx, sy = fator_escala
    if sx != 1.0 or sy != 1.0:
        resultado = escala(resultado, sx, sy)

    # 2. Rotação
    if angulo != 0:
        resultado = rotacao(resultado, angulo)

    # 3. Translação
    tx, ty = posicao
    resultado = translacao(resultado, tx, ty)

    return resultado
