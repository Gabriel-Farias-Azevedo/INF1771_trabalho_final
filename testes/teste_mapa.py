import os
import sys
import unittest

pasta_do_projeto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, pasta_do_projeto)

import config
from mapa import Mapa


class TesteMapa(unittest.TestCase):

    def setUp(self):
        self.mapa = Mapa()

    def test_casa_atual_fica_visitada_e_vizinhas_seguras(self):
        self.mapa.atualizar(10, 10, "north", config.NENHUMA, [])

        self.assertEqual(self.mapa.tipo(10, 10), "visitada")
        self.assertEqual(self.mapa.tipo(10, 9), "segura")
        self.assertEqual(self.mapa.tipo(11, 10), "segura")
        self.assertEqual(self.mapa.tipo(10, 11), "segura")
        self.assertEqual(self.mapa.tipo(9, 10), "segura")
        self.assertEqual(self.mapa.tipo(12, 10), "desconhecida")

    def test_brisa_deixa_vizinhas_suspeitas(self):
        self.mapa.atualizar(10, 10, "north", config.NENHUMA, ["breeze"])

        self.assertEqual(self.mapa.tipo(10, 9), "talvez_poco")
        self.assertEqual(self.mapa.tipo(11, 10), "talvez_poco")
        self.assertFalse(self.mapa.eh_seguro(10, 9))

    def test_flash_deixa_vizinhas_suspeitas_de_teleporte(self):
        self.mapa.atualizar(10, 10, "north", config.NENHUMA, ["flash"])

        self.assertEqual(self.mapa.tipo(10, 9), "talvez_teleporte")
        self.assertFalse(self.mapa.eh_seguro(10, 9))

    def test_brisa_no_canto_com_uma_unica_suspeita_vira_poco(self):
        self.mapa.atualizar(0, 0, "east", config.NENHUMA, ["breeze"])
        self.assertEqual(self.mapa.tipo(0, 1), "talvez_poco")

        self.mapa.atualizar(1, 0, "east", config.ANDAR, [])

        self.assertEqual(self.mapa.tipo(0, 1), "poco")
        self.assertEqual(self.mapa.tipo(1, 1), "segura")

    def test_brisa_com_duas_suspeitas_nao_confirma_poco(self):
        self.mapa.atualizar(5, 5, "east", config.NENHUMA, [])
        self.mapa.atualizar(6, 5, "east", config.ANDAR, ["breeze"])

        self.assertEqual(self.mapa.tipo(7, 5), "talvez_poco")
        self.assertEqual(self.mapa.tipo(6, 4), "talvez_poco")
        self.assertEqual(self.mapa.tipo(6, 6), "talvez_poco")

    def test_parede_confirma_poco_ao_lado(self):
        self.mapa.atualizar(5, 5, "east", config.NENHUMA, [])
        self.mapa.atualizar(6, 5, "east", config.ANDAR, ["breeze"])
        self.mapa.atualizar(6, 5, "east", config.ANDAR, ["breeze", "blocked"])
        self.mapa.atualizar(6, 5, "north", config.VIRAR_ESQUERDA, ["breeze"])
        self.mapa.atualizar(6, 5, "north", config.ANDAR, ["breeze", "blocked"])

        self.assertEqual(self.mapa.tipo(7, 5), "parede")
        self.assertEqual(self.mapa.tipo(6, 4), "parede")
        self.assertEqual(self.mapa.tipo(6, 6), "poco")

    def test_bater_andando_marca_parede_na_frente(self):
        self.mapa.atualizar(5, 5, "north", config.NENHUMA, [])
        self.mapa.atualizar(5, 5, "north", config.ANDAR, ["blocked"])

        self.assertEqual(self.mapa.tipo(5, 4), "parede")
        self.assertFalse(self.mapa.eh_seguro(5, 4))

    def test_bater_de_re_marca_parede_atras(self):
        self.mapa.atualizar(5, 5, "north", config.NENHUMA, [])
        self.mapa.atualizar(5, 5, "north", config.ANDAR_RE, ["blocked"])

        self.assertEqual(self.mapa.tipo(5, 6), "parede")

    def test_salto_de_posicao_marca_teleporte(self):
        self.mapa.atualizar(5, 5, "east", config.NENHUMA, ["flash"])
        self.mapa.atualizar(30, 20, "east", config.ANDAR, [])

        self.assertEqual(self.mapa.tipo(6, 5), "teleporte")
        self.assertEqual(self.mapa.tipo(30, 20), "visitada")

    def test_fora_do_mapa_conta_como_parede(self):
        self.assertEqual(self.mapa.tipo(-1, 0), "parede")
        self.assertEqual(self.mapa.tipo(config.LARGURA_MAPA, 0), "parede")
        self.assertFalse(self.mapa.eh_seguro(0, -1))

    def test_local_de_powerup_fica_na_memoria_depois_de_pego(self):
        self.mapa.atualizar(3, 3, "east", config.NENHUMA, ["redLight"])
        self.mapa.atualizar(3, 3, "east", config.PEGAR, [])
        self.mapa.atualizar(4, 3, "east", config.ANDAR, [])

        self.assertEqual(self.mapa.powerups_conhecidos(), [(3, 3)])
        self.assertEqual(self.mapa.tesouros_conhecidos(), [])

    def test_local_de_tesouro_fica_na_memoria(self):
        self.mapa.atualizar(3, 3, "east", config.NENHUMA, ["blueLight"])
        self.mapa.atualizar(4, 3, "east", config.ANDAR, [])

        self.assertEqual(self.mapa.tesouros_conhecidos(), [(3, 3)])

    def test_fronteira_tem_so_casas_seguras_nao_visitadas(self):
        self.mapa.atualizar(10, 10, "north", config.NENHUMA, [])
        self.mapa.atualizar(10, 9, "north", config.ANDAR, [])

        fronteira = self.mapa.fronteira()

        self.assertIn((10, 8), fronteira)
        self.assertIn((10, 11), fronteira)
        self.assertNotIn((10, 10), fronteira)
        self.assertNotIn((10, 9), fronteira)

    def test_nova_partida_esquece_tudo(self):
        self.mapa.atualizar(10, 10, "north", config.NENHUMA, ["redLight"])
        self.mapa.nova_partida()

        self.assertEqual(self.mapa.tipo(10, 10), "desconhecida")
        self.assertEqual(self.mapa.fronteira(), [])
        self.assertEqual(self.mapa.powerups_conhecidos(), [])
        self.assertEqual(self.mapa.tesouros_conhecidos(), [])

    def test_desenho_mostra_bot_parede_e_item(self):
        self.mapa.atualizar(1, 0, "west", config.NENHUMA, ["blueLight"])
        self.mapa.atualizar(1, 0, "west", config.PEGAR, ["blueLight"])
        self.mapa.atualizar(1, 1, "south", config.ANDAR, [])
        self.mapa.atualizar(1, 1, "south", config.ANDAR, ["blocked"])

        linhas = self.mapa.desenhar().split("\n")

        self.assertEqual(linhas[2][1], "$")
        self.assertEqual(linhas[3][1], "@")
        self.assertEqual(linhas[4][1], "#")
        self.assertEqual(len(linhas), config.ALTURA_MAPA + 3)


if __name__ == "__main__":
    unittest.main()
