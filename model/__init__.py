"""
model - Pacote da camada de Modelo (Model) no padrao MVC.

Reexporta todas as classes e constantes publicas para manter a compatibilidade
de imports simplificados.
"""
from model.constantes import *
from model.entidades import Carro, Jogador, Inimigo
from model.pista import Pista
from model.jogo import EstadoJogo, ModeloJogo
