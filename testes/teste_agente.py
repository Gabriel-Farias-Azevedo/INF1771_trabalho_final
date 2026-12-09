import os
import sys
import unittest

pasta_do_projeto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, pasta_do_projeto)

import config

config.SALVAR_LOG_EM_ARQUIVO = False

from agente import Agente


def criar_agente(x, y, direcao, energia):
    agente = Agente()
    agente.atualizar_status(["s", x, y, direcao, "game", 0, energia])
    return agente


def visitar(agente, casas):
    for x, y in casas:
        agente.mapa.atualizar(x, y, "north", config.NENHUMA, [])


class TesteAgente(unittest.TestCase):

    def test_explora_quando_nao_acontece_nada(self):
        agente = criar_agente(10, 10, "north", 100)

        acao = agente.decidir([])

        self.assertEqual(agente.modo, "EXPLORAR")
        self.assertNotEqual(acao, config.NENHUMA)

    def test_atira_no_inimigo_perto(self):
        agente = criar_agente(10, 10, "north", 100)

        acao = agente.decidir(["enemy#3"])

        self.assertEqual(agente.modo, "ATACAR")
        self.assertEqual(acao, config.ATIRAR)

    def test_nao_atira_no_inimigo_longe(self):
        agente = criar_agente(10, 10, "north", 100)

        acao = agente.decidir(["enemy#9"])

        self.assertNotEqual(acao, config.ATIRAR)

    def test_nao_atira_com_energia_baixa(self):
        agente = criar_agente(10, 10, "north", 30)

        acao = agente.decidir(["enemy#3"])

        self.assertNotEqual(acao, config.ATIRAR)

    def test_vira_para_procurar_quem_esta_perto(self):
        agente = criar_agente(10, 10, "north", 100)

        acoes = []
        for vez in range(config.VIRADAS_PARA_PROCURAR + 1):
            acoes.append(agente.decidir(["steps"]))

        for vez in range(config.VIRADAS_PARA_PROCURAR):
            self.assertEqual(acoes[vez], config.VIRAR_DIREITA)
        self.assertNotEqual(agente.modo, "ATACAR")

    def test_foge_quando_leva_tiro_com_energia_baixa(self):
        agente = criar_agente(10, 10, "north", 30)
        visitar(agente, [(10, 10), (10, 9), (10, 8), (10, 7), (10, 6), (10, 5), (10, 4)])

        acao = agente.decidir(["damage"])

        self.assertEqual(agente.modo, "FUGIR")
        self.assertIn(acao, [config.ANDAR, config.ANDAR_RE, config.VIRAR_ESQUERDA, config.VIRAR_DIREITA])
        self.assertGreaterEqual(agente.distancia_ate(agente.alvo), config.DISTANCIA_DE_FUGA)

    def test_pega_tesouro(self):
        agente = criar_agente(10, 10, "north", 100)

        acao = agente.decidir(["blueLight"])

        self.assertEqual(agente.modo, "COLETAR")
        self.assertEqual(acao, config.PEGAR)

    def test_pega_tesouro_de_novo_ao_voltar_para_a_mesma_casa(self):
        agente = criar_agente(10, 10, "north", 100)

        self.assertEqual(agente.decidir(["blueLight"]), config.PEGAR)
        self.assertNotEqual(agente.decidir(["blueLight"]), config.PEGAR)

        agente.atualizar_status(["s", 10, 11, "north", "game", 1000, 100])
        agente.decidir([])

        agente.atualizar_status(["s", 10, 10, "north", "game", 1000, 100])
        self.assertEqual(agente.decidir(["blueLight"]), config.PEGAR)

    def test_nao_pega_powerup_com_energia_cheia(self):
        agente = criar_agente(10, 10, "north", 100)

        acao = agente.decidir(["redLight"])

        self.assertNotEqual(acao, config.PEGAR)

    def test_pega_powerup_com_energia_faltando(self):
        agente = criar_agente(10, 10, "north", 70)

        acao = agente.decidir(["redLight"])

        self.assertEqual(acao, config.PEGAR)

    def test_vai_ate_powerup_com_energia_baixa(self):
        agente = criar_agente(10, 10, "north", 30)
        visitar(agente, [(10, 12), (10, 11), (10, 10)])
        agente.mapa.locais_de_powerup.add((10, 12))

        acao = agente.decidir([])

        self.assertEqual(agente.modo, "RECUPERAR")
        self.assertEqual(agente.alvo, (10, 12))
        self.assertEqual(acao, config.ANDAR_RE)

    def test_volta_ao_tesouro_perto(self):
        agente = criar_agente(10, 10, "north", 100)
        visitar(agente, [(10, 13), (10, 12), (10, 11), (10, 10)])
        agente.mapa.locais_de_tesouro.add((10, 13))

        agente.decidir([])

        self.assertEqual(agente.modo, "REVISITAR")
        self.assertEqual(agente.alvo, (10, 13))

    def test_nao_volta_ao_tesouro_visitado_agora(self):
        agente = criar_agente(10, 10, "north", 100)
        visitar(agente, [(10, 13), (10, 12), (10, 11), (10, 10)])
        agente.mapa.locais_de_tesouro.add((10, 13))
        agente.ultima_visita_ao_local[(10, 13)] = 0

        agente.decidir([])

        self.assertNotEqual(agente.modo, "REVISITAR")

    def test_nao_faz_nada_fora_do_jogo(self):
        agente = Agente()

        self.assertEqual(agente.decidir(["enemy#1"]), config.NENHUMA)


if __name__ == "__main__":
    unittest.main()
