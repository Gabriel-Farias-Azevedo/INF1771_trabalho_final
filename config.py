NOME = "GKLM"
COR = (30, 144, 255)

HOST = "atari.icad.puc-rio.br"
PORTA = 8888

INTERVALO = 0.1
TEMPO_MAXIMO_RESPOSTA = 2.0

LARGURA_MAPA = 59
ALTURA_MAPA = 34

DIRECOES = {
    "north": (0, -1),
    "east": (1, 0),
    "south": (0, 1),
    "west": (-1, 0),
}

ESQUERDA_DE = {
    "north": "west",
    "west": "south",
    "south": "east",
    "east": "north",
}

DIREITA_DE = {
    "north": "east",
    "east": "south",
    "south": "west",
    "west": "north",
}

ANDAR = "andar"
ANDAR_RE = "andar_re"
VIRAR_ESQUERDA = "virar_esquerda"
VIRAR_DIREITA = "virar_direita"
PEGAR = "pegar"
ATIRAR = "atirar"
NENHUMA = "nenhuma"

SALVAR_LOG_EM_ARQUIVO = True

CUSTO_EXTRA_PERTO_DE_PERIGO = 1
ALVOS_CANDIDATOS = 10
LIMITE_DE_ACOES_PARADO = 8

ENERGIA_BAIXA = 40
ALCANCE_TIRO = 6
VIRADAS_PARA_PROCURAR = 3
DISTANCIA_DE_FUGA = 6
DISTANCIA_PARA_DESVIAR = 8
ESPERA_PARA_VOLTAR_AO_ITEM = 150
