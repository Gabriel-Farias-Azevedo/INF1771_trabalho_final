import heapq

import config

ACOES_DE_MOVIMENTO = [
    config.ANDAR,
    config.VIRAR_ESQUERDA,
    config.VIRAR_DIREITA,
    config.ANDAR_RE,
]


def simular(x, y, direcao, acao):
    dx, dy = config.DIRECOES[direcao]

    if acao == config.ANDAR:
        return x + dx, y + dy, direcao
    if acao == config.ANDAR_RE:
        return x - dx, y - dy, direcao
    if acao == config.VIRAR_ESQUERDA:
        return x, y, config.ESQUERDA_DE[direcao]
    if acao == config.VIRAR_DIREITA:
        return x, y, config.DIREITA_DE[direcao]
    return x, y, direcao


def a_estrela(mapa, x, y, direcao, destinos):
    destinos = set(destinos)
    if len(destinos) == 0:
        return None

    inicio = (x, y, direcao)
    custo_ate = {inicio: 0}
    veio_de = {inicio: None}
    ja_expandidos = set()

    fila = []
    desempate = 0
    heapq.heappush(fila, (heuristica(x, y, destinos), desempate, inicio))

    while len(fila) > 0:
        _, _, estado = heapq.heappop(fila)
        if estado in ja_expandidos:
            continue
        ja_expandidos.add(estado)

        estado_x, estado_y, estado_direcao = estado
        if (estado_x, estado_y) in destinos:
            return montar_caminho(veio_de, estado)

        for acao in ACOES_DE_MOVIMENTO:
            novo_x, novo_y, nova_direcao = simular(estado_x, estado_y, estado_direcao, acao)
            mudou_de_casa = (novo_x, novo_y) != (estado_x, estado_y)

            if mudou_de_casa and not pode_entrar(mapa, novo_x, novo_y, destinos):
                continue

            novo_estado = (novo_x, novo_y, nova_direcao)
            novo_custo = custo_ate[estado] + 1
            if mudou_de_casa and mapa.tem_perigo_ao_lado(novo_x, novo_y):
                novo_custo += config.CUSTO_EXTRA_PERTO_DE_PERIGO

            if novo_estado not in custo_ate or novo_custo < custo_ate[novo_estado]:
                custo_ate[novo_estado] = novo_custo
                veio_de[novo_estado] = (estado, acao)
                prioridade = novo_custo + heuristica(novo_x, novo_y, destinos)
                desempate += 1
                heapq.heappush(fila, (prioridade, desempate, novo_estado))

    return None


def pode_entrar(mapa, x, y, destinos):
    if (x, y) in destinos:
        return True
    return mapa.eh_seguro(x, y)


def heuristica(x, y, destinos):
    menor = None
    for destino_x, destino_y in destinos:
        distancia = abs(destino_x - x) + abs(destino_y - y)
        if menor is None or distancia < menor:
            menor = distancia
    return menor


def montar_caminho(veio_de, estado_final):
    acoes = []
    estado = estado_final
    while veio_de[estado] is not None:
        estado_anterior, acao = veio_de[estado]
        acoes.append(acao)
        estado = estado_anterior
    acoes.reverse()
    return acoes
