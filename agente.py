import busca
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

        self.modo = "EXPLORAR"
        self.mapa = Mapa()
        self.nova_partida()

    def nova_partida(self):
        self.estado = "ready"
        self.modo = "EXPLORAR"
        self.ultima_acao = config.NENHUMA
        self.ultima_posicao_que_peguei = None
        self.ultima_posicao = None
        self.acoes_parado = 0
        self.alvos_ignorados = set()
        self.luzes_fracas_tentadas = set()
        self.esquecer_plano()
        self.mapa.nova_partida()

    def esquecer_plano(self):
        self.plano = []
        self.alvo = None
        self.estado_esperado = None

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
            acao = self.escolher_acao(observacoes)
        else:
            acao = config.NENHUMA

        self.ultima_acao = acao
        return acao

    def escolher_acao(self, observacoes):
        self.contar_acoes_parado()
        posicao = (self.x, self.y)

        ve_item = "blueLight" in observacoes or "redLight" in observacoes
        ve_item_incerto = "weakLight" in observacoes

        if ve_item and self.ultima_posicao_que_peguei != posicao:
            return self.pegar()

        if ve_item_incerto and posicao not in self.luzes_fracas_tentadas:
            self.luzes_fracas_tentadas.add(posicao)
            return self.pegar()

        if self.plano_precisa_ser_refeito(observacoes):
            self.esquecer_plano()

        if self.acoes_parado >= config.LIMITE_DE_ACOES_PARADO and self.alvo is not None:
            log.escrever("Travado em " + str(posicao) + ", desistindo do alvo " + str(self.alvo))
            self.alvos_ignorados.add(self.alvo)
            self.esquecer_plano()
            self.acoes_parado = 0

        if len(self.plano) == 0:
            self.planejar()

        if len(self.plano) == 0:
            self.modo = "PARADO"
            return config.NENHUMA

        acao = self.plano.pop(0)
        self.estado_esperado = busca.simular(self.x, self.y, self.direcao, acao)
        return acao

    def pegar(self):
        self.ultima_posicao_que_peguei = (self.x, self.y)
        self.estado_esperado = (self.x, self.y, self.direcao)
        self.modo = "COLETAR"
        return config.PEGAR

    def contar_acoes_parado(self):
        posicao = (self.x, self.y)
        if posicao == self.ultima_posicao:
            self.acoes_parado += 1
        else:
            self.acoes_parado = 0
        self.ultima_posicao = posicao

    def plano_precisa_ser_refeito(self, observacoes):
        if len(self.plano) == 0:
            return False

        if "blocked" in observacoes:
            return True

        if self.estado_esperado is not None:
            if self.estado_esperado != (self.x, self.y, self.direcao):
                return True

        return not self.plano_continua_seguro()

    def plano_continua_seguro(self):
        if self.mapa.tipo(self.alvo[0], self.alvo[1]) == "poco":
            return False

        x, y, direcao = self.x, self.y, self.direcao
        for acao in self.plano:
            x, y, direcao = busca.simular(x, y, direcao, acao)
            if (x, y) == self.alvo:
                continue
            if not self.mapa.eh_seguro(x, y):
                return False
        return True

    def planejar(self):
        self.esquecer_plano()
        alcancaveis = self.mapa.casas_seguras_alcancaveis(self.x, self.y)

        fronteira = []
        for casa in self.mapa.fronteira():
            if casa in alcancaveis and casa not in self.alvos_ignorados:
                fronteira.append(casa)

        if self.planejar_ate(fronteira):
            self.modo = "EXPLORAR"
            return

        for tipo in ["talvez_teleporte", "teleporte", "talvez_poco"]:
            arriscadas = []
            for casa in self.mapa.casas_do_tipo(tipo):
                if casa in self.alvos_ignorados:
                    continue
                if self.tem_vizinha_alcancavel(casa, alcancaveis):
                    arriscadas.append(casa)

            if self.planejar_ate(arriscadas):
                self.modo = "ARRISCAR"
                log.escrever("Sem casa segura para explorar, arriscando " + tipo + " em " + str(self.alvo))
                return

    def tem_vizinha_alcancavel(self, casa, alcancaveis):
        for vizinha in self.mapa.vizinhas(casa[0], casa[1]):
            if vizinha in alcancaveis:
                return True
        return False

    def planejar_ate(self, casas):
        if len(casas) == 0:
            return False

        casas_mais_perto = sorted(casas, key=self.distancia_ate)
        casas_mais_perto = casas_mais_perto[:config.ALVOS_CANDIDATOS]

        acoes = busca.a_estrela(self.mapa, self.x, self.y, self.direcao, casas_mais_perto)
        if acoes is None or len(acoes) == 0:
            return False

        x, y, direcao = self.x, self.y, self.direcao
        for acao in acoes:
            x, y, direcao = busca.simular(x, y, direcao, acao)

        self.plano = acoes
        self.alvo = (x, y)
        return True

    def distancia_ate(self, casa):
        return abs(casa[0] - self.x) + abs(casa[1] - self.y)
