"""Script temporário para criar os __init__.py dos pacotes MVC."""
import os

base = os.path.dirname(os.path.abspath(__file__))

# model/__init__.py
content = '''\
"""
model - Pacote da camada de Modelo (Model) no padrao MVC.

Reexporta todas as classes e constantes publicas para manter a compatibilidade
de imports simplificados.
"""
from model.constantes import *
from model.entidades import Carro, Jogador, Inimigo
from model.pista import Pista
from model.jogo import EstadoJogo, ModeloJogo
'''
with open(os.path.join(base, 'model', '__init__.py'), 'w', encoding='utf-8') as f:
    f.write(content)
print('model/__init__.py criado')

# view/__init__.py
content = '''\
"""
view - Pacote da camada de Visao (View) no padrao MVC.
"""
from view.renderizador import Renderizador
'''
with open(os.path.join(base, 'view', '__init__.py'), 'w', encoding='utf-8') as f:
    f.write(content)
print('view/__init__.py criado')

# controller/__init__.py
content = '''\
"""
controller - Pacote da camada de Controlador (Controller) no padrao MVC.
"""
from controller.controlador import Controlador
'''
with open(os.path.join(base, 'controller', '__init__.py'), 'w', encoding='utf-8') as f:
    f.write(content)
print('controller/__init__.py criado')

# utils/__init__.py
content = '''\
"""
utils - Pacote de modulos utilitarios.
"""
from utils.transformacoes import translacao, rotacao, escala, transformar
from utils.colisao import calcular_aabb, verificar_colisao_aabb, reduzir_aabb
'''
with open(os.path.join(base, 'utils', '__init__.py'), 'w', encoding='utf-8') as f:
    f.write(content)
print('utils/__init__.py criado')

print('Todos os __init__.py criados com sucesso!')
