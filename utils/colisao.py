"""
colisao.py - Módulo de detecção de colisão utilizando caixas envolventes (AABB).
"""

def calcular_aabb(vertices):
    """
    Calcula a Axis-Aligned Bounding Box (AABB) de uma lista de vértices.
    Retorna uma tupla (min_x, min_y, max_x, max_y).
    """
    coordenadas_x = [v[0] for v in vertices]
    coordenadas_y = [v[1] for v in vertices]

    min_x = min(coordenadas_x)
    min_y = min(coordenadas_y)
    max_x = max(coordenadas_x)
    max_y = max(coordenadas_y)

    return (min_x, min_y, max_x, max_y)


def verificar_colisao_aabb(aabb1, aabb2):
    """
    Verifica se duas Bounding Boxes AABB estão se sobrepondo nos eixos X e Y.
    Retorna True se houver colisão, False caso contrário.
    """
    min_x1, min_y1, max_x1, max_y1 = aabb1
    min_x2, min_y2, max_x2, max_y2 = aabb2

    sobreposicao_x = min_x1 < max_x2 and max_x1 > min_x2
    sobreposicao_y = min_y1 < max_y2 and max_y1 > min_y2

    return sobreposicao_x and sobreposicao_y


def reduzir_aabb(aabb, margem):
    """
    Reduz o tamanho de uma AABB por uma margem de pixels em todos os lados.
    """
    min_x, min_y, max_x, max_y = aabb
    return (
        min_x + margem,
        min_y + margem,
        max_x - margem,
        max_y - margem
    )
