import datetime
import os

import config

arquivo = None

if config.SALVAR_LOG_EM_ARQUIVO:
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
    os.makedirs(pasta, exist_ok=True)
    nome = "partida_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".log"
    arquivo = open(os.path.join(pasta, nome), "a", encoding="utf-8")


def escrever(mensagem):
    hora = datetime.datetime.now().strftime("%H:%M:%S")
    linha = hora + " " + mensagem
    print(linha, flush=True)

    if arquivo is not None:
        arquivo.write(linha + "\n")
        arquivo.flush()


def acao(tempo_de_jogo, agente, observacoes, acao_escolhida):
    relogio = str(datetime.timedelta(seconds=tempo_de_jogo))

    if len(observacoes) > 0:
        texto_observacoes = ",".join(observacoes)
    else:
        texto_observacoes = "-"

    mensagem = "[" + relogio + "]"
    mensagem += " (" + str(agente.x) + "," + str(agente.y) + ") " + agente.direcao
    mensagem += " - energia=" + str(agente.energia)
    mensagem += " - pontos=" + str(agente.pontos)
    mensagem += " - obs=" + texto_observacoes
    mensagem += " - modo=" + agente.modo
    mensagem += " - acao=" + acao_escolhida

    escrever(mensagem)
