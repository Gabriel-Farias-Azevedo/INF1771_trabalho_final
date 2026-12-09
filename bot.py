import datetime
import queue
import time

import config
import log
from agente import Agente
from devkit.HandleClient import HandleClient
from devkit.ScoreBoard import ScoreBoard


class Bot:

    def __init__(self):
        self.cliente = HandleClient()
        self.cliente.append_cmd_handler(self.receber_mensagem)
        self.mensagens = queue.Queue()

        self.agente = Agente()
        self.estado_do_jogo = ""
        self.tempo_de_jogo = 0
        self.eventos = []
        self.ultima_vez_que_pedi_placar = 0
        self.ultima_vez_que_mostrei_placar = 0

    def receber_mensagem(self, mensagem):
        self.mensagens.put(mensagem)

    def executar(self):
        try:
            while True:
                if not self.cliente.connected:
                    self.conectar()

                self.jogar_uma_rodada()
                time.sleep(config.INTERVALO)
        except KeyboardInterrupt:
            log.escrever("Encerrando o bot")
            self.cliente.sendGoodbye()

    def conectar(self):
        log.escrever("Conectando em " + config.HOST + ":" + str(config.PORTA))
        while not self.cliente.connect(config.HOST, config.PORTA):
            log.escrever("Falha na conexão, tentando de novo em 5 segundos")
            time.sleep(5)

        vermelho, verde, azul = config.COR
        self.cliente.sendName(config.NOME)
        self.cliente.sendRGB(vermelho, verde, azul)
        log.escrever("Conectado como " + config.NOME)

    def jogar_uma_rodada(self):
        self.cliente.sendRequestGameStatus()
        resposta_do_jogo = self.esperar("g")
        if resposta_do_jogo is None:
            return
        self.atualizar_estado_do_jogo(resposta_do_jogo)

        if self.estado_do_jogo != "Game":
            self.mostrar_placar_de_vez_em_quando()
            return

        if self.agente.estado == "dead":
            return

        self.cliente.sendRequestUserStatus()
        self.cliente.sendRequestObservation()
        status = self.esperar("s")
        resposta_das_observacoes = self.esperar("o")
        if status is None or resposta_das_observacoes is None:
            return

        self.agente.atualizar_status(status)

        observacoes = self.ler_observacoes(resposta_das_observacoes)
        observacoes = observacoes + self.eventos
        self.eventos = []

        acao = self.agente.decidir(observacoes)
        log.acao(self.tempo_de_jogo, self.agente, observacoes, acao)
        self.enviar_acao(acao)

    def enviar_acao(self, acao):
        if acao == config.ANDAR:
            self.cliente.sendForward()
        elif acao == config.ANDAR_RE:
            self.cliente.sendBackward()
        elif acao == config.VIRAR_ESQUERDA:
            self.cliente.sendTurnLeft()
        elif acao == config.VIRAR_DIREITA:
            self.cliente.sendTurnRight()
        elif acao == config.PEGAR:
            self.cliente.sendGetItem()
        elif acao == config.ATIRAR:
            self.cliente.sendShoot()

    def esperar(self, tipo):
        limite = time.time() + config.TEMPO_MAXIMO_RESPOSTA

        while time.time() < limite:
            try:
                mensagem = self.mensagens.get(timeout=0.5)
            except queue.Empty:
                continue

            if mensagem[0] == tipo:
                return mensagem

            self.tratar_mensagem_avulsa(mensagem)

        log.escrever("O servidor não respondeu '" + tipo + "' a tempo")
        return None

    def atualizar_estado_do_jogo(self, mensagem):
        if len(mensagem) < 3:
            return

        novo_estado = mensagem[1]
        if novo_estado != self.estado_do_jogo:
            if self.estado_do_jogo == "Game":
                log.escrever(self.agente.mapa.desenhar())
            log.escrever("Jogo passou para " + novo_estado)
            self.agente.nova_partida()
            self.eventos = []

        self.estado_do_jogo = novo_estado
        self.tempo_de_jogo = int(mensagem[2])

    def ler_observacoes(self, mensagem):
        observacoes = []
        if len(mensagem) < 2:
            return observacoes

        for item in mensagem[1].split(","):
            item = item.strip()
            if item == "weaklight":
                item = "weakLight"
            if item != "":
                observacoes.append(item)
        return observacoes

    def tratar_mensagem_avulsa(self, mensagem):
        tipo = mensagem[0]

        if tipo == "h" and len(mensagem) > 1:
            self.eventos.append("hit")
            log.escrever("Acertei " + mensagem[1])

        elif tipo == "d" and len(mensagem) > 1:
            self.eventos.append("damage")
            log.escrever(mensagem[1] + " me acertou")

        elif tipo == "hello" and len(mensagem) > 1:
            log.escrever(mensagem[1] + " entrou no jogo")

        elif tipo == "goodbye" and len(mensagem) > 1:
            log.escrever(mensagem[1] + " saiu do jogo")

        elif tipo == "changename" and len(mensagem) > 2:
            log.escrever(mensagem[1] + " agora se chama " + mensagem[2])

        elif tipo == "notification" and len(mensagem) > 1:
            log.escrever(mensagem[1])

        elif tipo == "u":
            self.mostrar_placar(mensagem)

    def mostrar_placar_de_vez_em_quando(self):
        agora = time.time()
        if agora - self.ultima_vez_que_pedi_placar >= 5:
            self.ultima_vez_que_pedi_placar = agora
            self.cliente.sendRequestScoreboard()

    def mostrar_placar(self, mensagem):
        agora = time.time()
        if agora - self.ultima_vez_que_mostrei_placar < 5:
            return
        self.ultima_vez_que_mostrei_placar = agora

        placar = []
        for jogador in mensagem[1:]:
            partes = jogador.split("#")
            if len(partes) >= 4:
                placar.append(ScoreBoard(partes[0], partes[1] == "connected",
                                         int(partes[2]), int(partes[3]), None))

        relogio = str(datetime.timedelta(seconds=self.tempo_de_jogo))
        texto = self.estado_do_jogo + " " + relogio + "\nPlacar:"
        for linha in placar:
            if linha.connected:
                conexao = "conectado"
            else:
                conexao = "offline"
            texto += "\n  " + linha.name + " - " + conexao
            texto += " - pontos=" + str(linha.score)
            texto += " - energia=" + str(linha.energy)

        log.escrever(texto)
