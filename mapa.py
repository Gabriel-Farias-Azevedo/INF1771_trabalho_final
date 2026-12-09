import config


class Mapa:

    def __init__(self):
        self.nova_partida()

    def nova_partida(self):
        self.tipos = []
        for x in range(config.LARGURA_MAPA):
            coluna = []
            for y in range(config.ALTURA_MAPA):
                coluna.append("desconhecida")
            self.tipos.append(coluna)

        self.visitadas = set()
        self.paredes = set()
        self.sem_poco = set()
        self.sem_teleporte = set()
        self.casas_com_brisa = set()
        self.casas_com_flash = set()
        self.pocos = set()
        self.teleportes = set()
        self.itens = set()
        self.locais_de_tesouro = set()
        self.locais_de_powerup = set()
        self.posicao_atual = None

    def atualizar(self, x, y, direcao, ultima_acao, observacoes):
        posicao_anterior = self.posicao_atual
        self.posicao_atual = (x, y)

        self.verificar_teleporte(posicao_anterior, x, y, direcao, ultima_acao)

        self.visitadas.add((x, y))
        self.sem_poco.add((x, y))
        self.sem_teleporte.add((x, y))

        if "blocked" in observacoes:
            self.marcar_parede(x, y, direcao, ultima_acao)

        if "breeze" in observacoes:
            self.casas_com_brisa.add((x, y))
        else:
            for vizinha in self.vizinhas(x, y):
                self.sem_poco.add(vizinha)

        if "flash" in observacoes:
            self.casas_com_flash.add((x, y))
        else:
            for vizinha in self.vizinhas(x, y):
                self.sem_teleporte.add(vizinha)

        self.lembrar_itens(x, y, observacoes)
        self.deduzir_pocos_e_teleportes()
        self.recalcular_tipos()

    def verificar_teleporte(self, posicao_anterior, x, y, direcao, ultima_acao):
        if posicao_anterior is None:
            return

        x_anterior, y_anterior = posicao_anterior
        distancia = abs(x - x_anterior) + abs(y - y_anterior)
        if distancia <= 1:
            return

        dx, dy = config.DIRECOES[direcao]
        if ultima_acao == config.ANDAR:
            destino = (x_anterior + dx, y_anterior + dy)
        elif ultima_acao == config.ANDAR_RE:
            destino = (x_anterior - dx, y_anterior - dy)
        else:
            return

        if self.dentro_do_mapa(destino[0], destino[1]):
            self.teleportes.add(destino)
            self.sem_poco.add(destino)

    def marcar_parede(self, x, y, direcao, ultima_acao):
        dx, dy = config.DIRECOES[direcao]
        if ultima_acao == config.ANDAR:
            casa = (x + dx, y + dy)
        elif ultima_acao == config.ANDAR_RE:
            casa = (x - dx, y - dy)
        else:
            return

        if self.dentro_do_mapa(casa[0], casa[1]) and casa not in self.visitadas:
            self.paredes.add(casa)

    def lembrar_itens(self, x, y, observacoes):
        tem_item = ("blueLight" in observacoes
                    or "redLight" in observacoes
                    or "weakLight" in observacoes)

        if tem_item:
            self.itens.add((x, y))
        else:
            self.itens.discard((x, y))

        if "blueLight" in observacoes:
            self.locais_de_tesouro.add((x, y))

        if "redLight" in observacoes:
            self.locais_de_powerup.add((x, y))

    def deduzir_pocos_e_teleportes(self):
        for casa in self.casas_com_brisa:
            suspeitas = self.suspeitas_ao_redor(casa, self.sem_poco)
            if len(suspeitas) == 1:
                self.pocos.add(suspeitas[0])

        for casa in self.casas_com_flash:
            suspeitas = self.suspeitas_ao_redor(casa, self.sem_teleporte)
            if len(suspeitas) == 1:
                self.teleportes.add(suspeitas[0])

    def suspeitas_ao_redor(self, casa, casas_livres):
        suspeitas = []
        for vizinha in self.vizinhas(casa[0], casa[1]):
            if vizinha in casas_livres:
                continue
            if vizinha in self.paredes:
                continue
            suspeitas.append(vizinha)
        return suspeitas

    def recalcular_tipos(self):
        for x in range(config.LARGURA_MAPA):
            for y in range(config.ALTURA_MAPA):
                self.tipos[x][y] = self.descobrir_tipo(x, y)

    def descobrir_tipo(self, x, y):
        casa = (x, y)

        if casa in self.visitadas:
            return "visitada"
        if casa in self.paredes:
            return "parede"
        if casa in self.pocos:
            return "poco"
        if casa in self.teleportes:
            return "teleporte"
        if casa in self.sem_poco and casa in self.sem_teleporte:
            return "segura"

        perto_de_brisa = False
        perto_de_flash = False
        for vizinha in self.vizinhas(x, y):
            if vizinha in self.casas_com_brisa:
                perto_de_brisa = True
            if vizinha in self.casas_com_flash:
                perto_de_flash = True

        if casa not in self.sem_poco and perto_de_brisa:
            return "talvez_poco"
        if casa not in self.sem_teleporte and perto_de_flash:
            return "talvez_teleporte"
        return "desconhecida"

    def vizinhas(self, x, y):
        resultado = []
        for dx, dy in config.DIRECOES.values():
            if self.dentro_do_mapa(x + dx, y + dy):
                resultado.append((x + dx, y + dy))
        return resultado

    def dentro_do_mapa(self, x, y):
        return 0 <= x < config.LARGURA_MAPA and 0 <= y < config.ALTURA_MAPA

    def tipo(self, x, y):
        if not self.dentro_do_mapa(x, y):
            return "parede"
        return self.tipos[x][y]

    def eh_seguro(self, x, y):
        tipo = self.tipo(x, y)
        return tipo == "segura" or tipo == "visitada"

    def tem_perigo_ao_lado(self, x, y):
        for vizinha_x, vizinha_y in self.vizinhas(x, y):
            tipo = self.tipos[vizinha_x][vizinha_y]
            if tipo in ("talvez_poco", "poco", "talvez_teleporte", "teleporte"):
                return True
        return False

    def casas_do_tipo(self, tipo_procurado):
        casas = []
        for x in range(config.LARGURA_MAPA):
            for y in range(config.ALTURA_MAPA):
                if self.tipos[x][y] == tipo_procurado:
                    casas.append((x, y))
        return casas

    def casas_seguras_alcancaveis(self, x, y):
        alcancaveis = set()
        alcancaveis.add((x, y))
        para_visitar = [(x, y)]

        while len(para_visitar) > 0:
            atual_x, atual_y = para_visitar.pop()
            for vizinha in self.vizinhas(atual_x, atual_y):
                if vizinha in alcancaveis:
                    continue
                if self.eh_seguro(vizinha[0], vizinha[1]):
                    alcancaveis.add(vizinha)
                    para_visitar.append(vizinha)

        return alcancaveis

    def fronteira(self):
        return self.casas_do_tipo("segura")

    def powerups_conhecidos(self):
        return sorted(self.locais_de_powerup)

    def tesouros_conhecidos(self):
        return sorted(self.locais_de_tesouro)

    def desenhar(self):
        simbolos = {
            "desconhecida": " ",
            "segura": ":",
            "visitada": ".",
            "parede": "#",
            "talvez_poco": "?",
            "poco": "P",
            "talvez_teleporte": "?",
            "teleporte": "T",
        }

        borda = "-" * config.LARGURA_MAPA
        linhas = ["Mapa:", borda]
        for y in range(config.ALTURA_MAPA):
            linha = ""
            for x in range(config.LARGURA_MAPA):
                if (x, y) == self.posicao_atual:
                    linha += "@"
                elif (x, y) in self.itens:
                    linha += "$"
                else:
                    linha += simbolos[self.tipos[x][y]]
            linhas.append(linha)
        linhas.append(borda)
        return "\n".join(linhas)
