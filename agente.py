import random

import config
import log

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

    def nova_partida(self):
        self.estado = "ready"
        self.ultima_acao = config.NENHUMA
        self.proximas_acoes = []
        self.ultima_posicao_que_peguei = None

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
        sente_perigo = "breeze" in observacoes or "flash" in observacoes

        if ve_item and self.ultima_posicao_que_peguei != posicao:
            self.proximas_acoes = []
            self.ultima_posicao_que_peguei = posicao
            return config.PEGAR

        if "blocked" in observacoes:
            self.proximas_acoes = []
            return self.virar_para_um_lado_qualquer()

        if sente_perigo:
            if self.ultima_acao == config.ANDAR:
                self.proximas_acoes = [self.virar_para_um_lado_qualquer()]
                return config.ANDAR_RE

            if self.ultima_acao == config.VIRAR_ESQUERDA or self.ultima_acao == config.VIRAR_DIREITA:
                return config.ANDAR

            self.proximas_acoes = []
            return self.virar_para_um_lado_qualquer()

        if len(self.proximas_acoes) > 0:
            return self.proximas_acoes.pop(0)

        if random.random() < 0.1:
            return self.virar_para_um_lado_qualquer()

        return config.ANDAR

    def virar_para_um_lado_qualquer(self):
        return random.choice([config.VIRAR_ESQUERDA, config.VIRAR_DIREITA])
