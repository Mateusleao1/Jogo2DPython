"""
==========================================================================
colisao.py - Módulo de Detecção de Colisão Manual
==========================================================================

Este módulo implementa a detecção de colisão utilizando o método
de Bounding Boxes Alinhadas aos Eixos (AABB - Axis-Aligned Bounding Box).

Uma AABB é o menor retângulo alinhado aos eixos X e Y que contém
completamente um objeto. É definida por quatro valores:
    (min_x, min_y, max_x, max_y)

Duas AABBs colidem quando se sobrepõem em AMBOS os eixos simultaneamente:
    - Eixo X: min_x1 < max_x2  E  max_x1 > min_x2
    - Eixo Y: min_y1 < max_y2  E  max_y1 > min_y2

Se qualquer uma dessas condições for falsa, não há colisão.

Vantagens da AABB:
    - Cálculo muito rápido (apenas comparações)
    - Fácil de implementar e entender
    - Suficiente para objetos aproximadamente retangulares

Limitações:
    - Não é precisa para objetos rotacionados (a caixa não rotaciona)
    - Pode gerar falsos positivos em formas muito irregulares

Autor: Computação Gráfica - UFU 2026/1
==========================================================================
"""


def calcular_aabb(vertices):
    """
    Calcula a Axis-Aligned Bounding Box de uma lista de vértices.

    Encontra os valores mínimo e máximo das coordenadas X e Y
    entre todos os vértices para formar o retângulo envolvente.

    Visualmente:
        max_y ─────────────────────
              |                   |
              |   * vértice       |
              |      * vértice    |
              |  * vértice        |
        min_y ─────────────────────
             min_x              max_x

    Parâmetros:
        vertices: Lista de tuplas (x, y) - vértices JÁ TRANSFORMADOS
                  para o espaço do mundo (após aplicar translação,
                  rotação e escala)

    Retorna:
        Tupla (min_x, min_y, max_x, max_y) representando a AABB
    """
    # Extrai todas as coordenadas X e Y em listas separadas
    coordenadas_x = [v[0] for v in vertices]
    coordenadas_y = [v[1] for v in vertices]

    # A AABB é definida pelos extremos (mínimos e máximos)
    min_x = min(coordenadas_x)
    min_y = min(coordenadas_y)
    max_x = max(coordenadas_x)
    max_y = max(coordenadas_y)

    return (min_x, min_y, max_x, max_y)


def verificar_colisao_aabb(aabb1, aabb2):
    """
    Verifica se duas Bounding Boxes AABB estão colidindo (se sobrepõem).

    O teste de interseção AABB funciona pelo princípio da separação:
    duas caixas NÃO colidem se existe um eixo onde elas estão separadas.

    Condições de NÃO colisão (separação):
        - Caixa 1 está completamente à ESQUERDA da Caixa 2: max_x1 <= min_x2
        - Caixa 1 está completamente à DIREITA da Caixa 2:  min_x1 >= max_x2
        - Caixa 1 está completamente ABAIXO da Caixa 2:     max_y1 <= min_y2
        - Caixa 1 está completamente ACIMA da Caixa 2:      min_y1 >= max_y2

    Se nenhuma dessas condições de separação é verdadeira,
    então as caixas estão se sobrepondo (colisão).

    Parâmetros:
        aabb1: Tupla (min_x, min_y, max_x, max_y) da primeira caixa
        aabb2: Tupla (min_x, min_y, max_x, max_y) da segunda caixa

    Retorna:
        True se houver colisão (sobreposição), False caso contrário
    """
    # Desempacota as coordenadas de cada AABB
    min_x1, min_y1, max_x1, max_y1 = aabb1
    min_x2, min_y2, max_x2, max_y2 = aabb2

    # Verifica sobreposição em cada eixo separadamente
    # Há sobreposição no eixo X se os intervalos [min_x1, max_x1]
    # e [min_x2, max_x2] se intersectam
    sobreposicao_x = min_x1 < max_x2 and max_x1 > min_x2

    # Há sobreposição no eixo Y se os intervalos [min_y1, max_y1]
    # e [min_y2, max_y2] se intersectam
    sobreposicao_y = min_y1 < max_y2 and max_y1 > min_y2

    # Colisão ocorre SOMENTE se há sobreposição em AMBOS os eixos
    return sobreposicao_x and sobreposicao_y


def reduzir_aabb(aabb, margem):
    """
    Reduz (encolhe) o tamanho de uma AABB por uma margem em todos os lados.

    Útil para tornar a detecção de colisão mais "justa" (forgiving),
    permitindo que os carros quase se toquem visualmente sem registrar
    colisão. Isso melhora significativamente a experiência do jogador,
    pois evita colisões frustrantes em que os carros mal se encostam.

    Antes:                      Depois (margem = m):
    ┌──────────────┐            ┌──────────────┐
    |              |            |  ┌────────┐  |
    |              |     →      |  |        |  |
    |              |            |  └────────┘  |
    └──────────────┘            └──────────────┘

    Parâmetros:
        aabb: Tupla (min_x, min_y, max_x, max_y) original
        margem: Valor em pixels para reduzir de cada lado

    Retorna:
        Nova AABB com dimensões reduzidas
    """
    min_x, min_y, max_x, max_y = aabb
    return (
        min_x + margem,   # Borda esquerda se move para a direita
        min_y + margem,   # Borda inferior se move para cima
        max_x - margem,   # Borda direita se move para a esquerda
        max_y - margem    # Borda superior se move para baixo
    )
