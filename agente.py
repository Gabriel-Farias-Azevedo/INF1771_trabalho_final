import random

import config
import log
from mapa import Mapa

class Agente:

    def __init__(self):
        self.x = 0
        self.y = 0
        self.direcao = "north"
        self.estado = "ready"
        self.pontos = 0
        self.energia = 100

        self.modo = "PROVISORIO"
        self.ultima_acao = config.NENHUMA
        self.proximas_acoes = []
        self.ultima_posicao_que_peguei = None
        self.mapa = Mapa()

    def nova_partida(self):
        self.estado = "ready"
        self.ultima_acao = config.NENHUMA
        self.proximas_acoes = []
        self.ultima_posicao_que_peguei = None
        self.mapa.nova_partida()

    def atualizar_status(self, mensagem):
        self.x = int(mensagem[1])
        self.y = int(mensagem[2])
        self.direcao = mensagem[3].lower()

        novo_estado = mensagem[4]
        if novo_estado != self.estado:
            log.escrever("Agente passou de " + self.estado + " para " + novo_estado)
        self.estado = novo_estado

        self.pontos = int(mensagem[5])
        self.energia = int(mensagem[6])

    def decidir(self, observacoes):
        if self.estado == "game":
            self.mapa.atualizar(self.x, self.y, self.direcao, self.ultima_acao, observacoes)
            acao = self.decisao_provisoria(observacoes)
        else:
            acao = config.NENHUMA

        self.ultima_acao = acao
        return acao

    def decisao_provisoria(self, observacoes):
        posicao = (self.x, self.y)

        ve_item = ("blueLight" in observacoes
                   or "redLight" in observacoes
                   or "weakLight" in observacoes)

        if ve_item and self.ultima_posicao_que_peguei != posicao:
            self.proximas_acoes = []
            self.ultima_posicao_que_peguei = posicao
            return config.PEGAR

        if len(self.proximas_acoes) > 0:
            return self.proximas_acoes.pop(0)

        frente_segura = self.casa_segura_para(self.direcao)
        if frente_segura and random.random() >= 0.1:
            return config.ANDAR

        lados_seguros = []
        if self.casa_segura_para(config.ESQUERDA_DE[self.direcao]):
            lados_seguros.append(config.VIRAR_ESQUERDA)
        if self.casa_segura_para(config.DIREITA_DE[self.direcao]):
            lados_seguros.append(config.VIRAR_DIREITA)

        if len(lados_seguros) > 0:
            return random.choice(lados_seguros)

        if frente_segura:
            return config.ANDAR

        atras = config.DIREITA_DE[config.DIREITA_DE[self.direcao]]
        if self.casa_segura_para(atras):
            self.proximas_acoes = [config.VIRAR_DIREITA]
            return config.VIRAR_DIREITA

        return config.NENHUMA

    def casa_segura_para(self, direcao):
        dx, dy = config.DIRECOES[direcao]
        return self.mapa.eh_seguro(self.x + dx, self.y + dy)
