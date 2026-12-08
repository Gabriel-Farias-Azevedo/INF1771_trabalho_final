import os
import sys
import unittest

pasta_do_projeto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, pasta_do_projeto)

import config
from busca import a_estrela, simular
from mapa import Mapa


def criar_mapa_seguro(casas_seguras):
    mapa = Mapa()
    for x, y in casas_seguras:
        mapa.tipos[x][y] = "segura"
    return mapa


def retangulo(x_inicial, y_inicial, x_final, y_final):
    casas = []
    for x in range(x_inicial, x_final + 1):
        for y in range(y_inicial, y_final + 1):
            casas.append((x, y))
    return casas


def posicao_final(x, y, direcao, acoes):
    for acao in acoes:
        x, y, direcao = simular(x, y, direcao, acao)
    return x, y


class TesteBusca(unittest.TestCase):

    def test_anda_reto_quando_o_destino_esta_na_frente(self):
        mapa = criar_mapa_seguro(retangulo(5, 0, 5, 10))

        acoes = a_estrela(mapa, 5, 5, "north", [(5, 3)])

        self.assertEqual(acoes, [config.ANDAR, config.ANDAR])

    def test_anda_de_re_quando_o_destino_esta_atras(self):
        mapa = criar_mapa_seguro(retangulo(5, 0, 5, 10))

        acoes = a_estrela(mapa, 5, 5, "north", [(5, 6)])

        self.assertEqual(acoes, [config.ANDAR_RE])

    def test_vira_antes_de_andar_para_o_lado(self):
        mapa = criar_mapa_seguro(retangulo(0, 0, 10, 10))

        acoes = a_estrela(mapa, 5, 5, "north", [(6, 5)])

        self.assertEqual(len(acoes), 2)
        self.assertIn(acoes[0], [config.VIRAR_ESQUERDA, config.VIRAR_DIREITA])
        self.assertEqual(posicao_final(5, 5, "north", acoes), (6, 5))

    def test_custo_de_virar_faz_preferir_menos_curvas(self):
        mapa = criar_mapa_seguro(retangulo(0, 0, 10, 10))

        acoes = a_estrela(mapa, 2, 2, "east", [(5, 5)])

        self.assertEqual(len(acoes), 7)
        self.assertEqual(posicao_final(2, 2, "east", acoes), (5, 5))

    def test_desvia_de_parede(self):
        casas = retangulo(0, 0, 4, 2)
        casas.remove((2, 1))
        mapa = criar_mapa_seguro(casas)
        mapa.tipos[2][1] = "parede"

        acoes = a_estrela(mapa, 0, 1, "east", [(4, 1)])

        self.assertIsNotNone(acoes)
        self.assertEqual(posicao_final(0, 1, "east", acoes), (4, 1))
        x, y, direcao = 0, 1, "east"
        for acao in acoes:
            x, y, direcao = simular(x, y, direcao, acao)
            self.assertNotEqual((x, y), (2, 1))

    def test_nao_passa_por_casa_suspeita(self):
        mapa = criar_mapa_seguro([(0, 0), (1, 0), (3, 0)])
        mapa.tipos[2][0] = "talvez_poco"

        acoes = a_estrela(mapa, 0, 0, "east", [(3, 0)])

        self.assertIsNone(acoes)

    def test_pode_entrar_em_destino_suspeito(self):
        mapa = criar_mapa_seguro([(0, 0), (1, 0)])
        mapa.tipos[2][0] = "talvez_teleporte"

        acoes = a_estrela(mapa, 0, 0, "east", [(2, 0)])

        self.assertEqual(acoes, [config.ANDAR, config.ANDAR])

    def test_escolhe_o_destino_mais_barato(self):
        mapa = criar_mapa_seguro(retangulo(0, 0, 10, 10))

        acoes = a_estrela(mapa, 5, 5, "north", [(5, 9), (5, 2)])

        self.assertEqual(posicao_final(5, 5, "north", acoes), (5, 2))

    def test_ja_esta_no_destino(self):
        mapa = criar_mapa_seguro([(5, 5)])

        acoes = a_estrela(mapa, 5, 5, "north", [(5, 5)])

        self.assertEqual(acoes, [])

    def test_sem_destinos_nao_tem_caminho(self):
        mapa = criar_mapa_seguro([(5, 5)])

        self.assertIsNone(a_estrela(mapa, 5, 5, "north", []))


if __name__ == "__main__":
    unittest.main()
