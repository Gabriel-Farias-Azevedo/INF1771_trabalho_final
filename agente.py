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
        self.acoes_na_partida = 0
        self.ultima_visita_ao_local = {}
        self.viradas_procurando = 0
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
        self.acoes_na_partida += 1
        self.contar_acoes_parado()
        self.lembrar_visita_a_itens()
        if (self.x, self.y) != self.ultima_posicao_que_peguei:
            self.ultima_posicao_que_peguei = None

        distancia_do_inimigo = self.distancia_do_inimigo(observacoes)
        energia_baixa = self.energia < config.ENERGIA_BAIXA
        levou_tiro = "damage" in observacoes
        ouviu_passos = "steps" in observacoes

        if self.plano_precisa_ser_refeito(observacoes):
            self.esquecer_plano()

        if self.acoes_parado >= config.LIMITE_DE_ACOES_PARADO and self.alvo is not None:
            log.escrever("Travado em " + str((self.x, self.y)) + ", desistindo do alvo " + str(self.alvo))
            self.alvos_ignorados.add(self.alvo)
            self.esquecer_plano()
            self.acoes_parado = 0

        if levou_tiro and energia_baixa and distancia_do_inimigo is None:
            if self.modo != "FUGIR" or len(self.plano) == 0:
                self.planejar_fuga()

        if self.modo == "FUGIR" and len(self.plano) > 0:
            return self.seguir_plano()

        if not energia_baixa:
            if distancia_do_inimigo is not None and distancia_do_inimigo <= config.ALCANCE_TIRO:
                self.esquecer_plano()
                self.modo = "ATACAR"
                return config.ATIRAR

            if levou_tiro or ouviu_passos:
                if self.viradas_procurando < config.VIRADAS_PARA_PROCURAR:
                    self.viradas_procurando += 1
                    self.esquecer_plano()
                    self.modo = "ATACAR"
                    return config.VIRAR_DIREITA

        if not levou_tiro and not ouviu_passos:
            self.viradas_procurando = 0

        if self.deve_pegar_item(observacoes):
            return self.pegar()

        if energia_baixa:
            if self.modo != "RECUPERAR" or len(self.plano) == 0:
                powerups = self.locais_prontos(self.mapa.powerups_conhecidos())
                if self.planejar_ate(powerups):
                    self.modo = "RECUPERAR"

            if self.modo == "RECUPERAR" and len(self.plano) > 0:
                return self.seguir_plano()

        if len(self.plano) == 0 or self.modo not in ("EXPLORAR", "REVISITAR", "ARRISCAR"):
            self.planejar()

        if len(self.plano) == 0:
            self.modo = "PARADO"
            return config.NENHUMA

        return self.seguir_plano()

    def seguir_plano(self):
        acao = self.plano.pop(0)
        self.estado_esperado = busca.simular(self.x, self.y, self.direcao, acao)
        return acao

    def distancia_do_inimigo(self, observacoes):
        for observacao in observacoes:
            if observacao.startswith("enemy#"):
                return int(observacao.split("#")[1])
        return None

    def deve_pegar_item(self, observacoes):
        posicao = (self.x, self.y)

        if "blueLight" in observacoes and self.ultima_posicao_que_peguei != posicao:
            return True

        if "redLight" in observacoes and self.energia < 100 and self.ultima_posicao_que_peguei != posicao:
            return True

        if "weakLight" in observacoes and posicao not in self.luzes_fracas_tentadas:
            self.luzes_fracas_tentadas.add(posicao)
            return True

        return False

    def lembrar_visita_a_itens(self):
        posicao = (self.x, self.y)
        if posicao in self.mapa.locais_de_tesouro or posicao in self.mapa.locais_de_powerup:
            self.ultima_visita_ao_local[posicao] = self.acoes_na_partida

    def locais_prontos(self, locais):
        prontos = []
        for local in locais:
            if local not in self.ultima_visita_ao_local:
                prontos.append(local)
            elif self.acoes_na_partida - self.ultima_visita_ao_local[local] >= config.ESPERA_PARA_VOLTAR_AO_ITEM:
                prontos.append(local)
        return prontos

    def planejar_fuga(self):
        self.esquecer_plano()
        alcancaveis = self.mapa.casas_seguras_alcancaveis(self.x, self.y)

        longe = []
        for casa in alcancaveis:
            if self.distancia_ate(casa) >= config.DISTANCIA_DE_FUGA:
                longe.append(casa)

        if self.planejar_ate(longe):
            self.modo = "FUGIR"
            log.escrever("Energia baixa e levando tiro, fugindo para " + str(self.alvo))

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

        tesouros = []
        tesouros_perto = []
        for local in self.locais_prontos(self.mapa.tesouros_conhecidos()):
            if local in alcancaveis:
                tesouros.append(local)
                if self.distancia_ate(local) <= config.DISTANCIA_PARA_DESVIAR:
                    tesouros_perto.append(local)

        if self.planejar_ate(tesouros_perto):
            self.modo = "REVISITAR"
            return

        fronteira = []
        for casa in self.mapa.fronteira():
            if casa in alcancaveis and casa not in self.alvos_ignorados:
                fronteira.append(casa)

        if self.planejar_ate(fronteira):
            self.modo = "EXPLORAR"
            return

        if self.planejar_ate(tesouros):
            self.modo = "REVISITAR"
            return

        tipos_arriscados = ["talvez_teleporte", "teleporte"]
        if len(self.mapa.tesouros_conhecidos()) == 0:
            tipos_arriscados.append("talvez_poco")

        for tipo in tipos_arriscados:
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
