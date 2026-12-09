# INF1771 – Desafio dos Drones

## Integrantes

- Gabriel Farias - 2320463
- Kalline Barreto - 2320623
- Lúcio Campos - 2320955
- Maria Laura - 2320467

## Repositório

https://github.com/Gabriel-Farias-Azevedo/INF1771_trabalho_final

## Sobre o projeto

Trabalho final de INF1771 - Inteligência Artificial (PUC-Rio). O objetivo é programar a inteligência de um drone que se conecta ao servidor do jogo por socket TCP/IP (porta 8888) e disputa a partida contra os drones dos outros grupos. O drone não conhece o mapa: a cada passo ele só recebe o que os sensores percebem (brisa perto de poço, flash perto de teletransporte, luzes de itens, passos e inimigo na mira). Com isso ele precisa juntar o maior número de pontos pegando tesouros, evitando poços e enfrentando os outros drones. O programa mostra na tela um log de todas as ações.

Dividimos o trabalho em quatro partes, uma por integrante, cada uma num commit:

1. Gabriel Farias: conexão com o servidor e log das ações.
2. Kalline Barreto: base de conhecimento do mapa (Lógica).
3. Lúcio Campos: busca A\* e exploração do mapa.
4. Maria Laura: máquina de estados, combate e documentação.

Bot que joga o Desafio dos Drones no servidor da disciplina: explora o mapa sem cair em poços, pega tesouros e powerups e enfrenta os outros bots.

## Técnicas de IA usadas

- **Lógica (base de conhecimento estilo Wumpus):** `mapa.py` deduz, a partir de `breeze`, `flash` e `blocked`, quais casas são seguras, quais podem ter poço ou teletransporte e quais têm com certeza.
- **Busca A\*:** `busca.py` acha o caminho mais barato até um destino, contando que virar também custa uma ação.
- **Máquina de estados:** `agente.py` escolhe a cada ação um modo (FUGIR, ATACAR, COLETAR, RECUPERAR, REVISITAR, EXPLORAR, ARRISCAR ou PARADO), e cada modo decide a ação.

## Arquivos

- `main.py`: ponto de entrada.
- `bot.py`: conversa com o servidor, chama o agente e envia a ação.
- `agente.py`: máquina de estados.
- `mapa.py`: base de conhecimento do mapa.
- `busca.py`: A\*.
- `config.py`: parâmetros.
- `log.py`: log na tela e em arquivo.
- `devkit/`: arquivos do professor.
- `testes/`: testes do mapa, da busca e do agente.

## Como rodar

Usamos **Python 3.11**, porque os arquivos do devkit da disciplina vêm compilados (`.pyc`) e só rodam nessa versão.

Na pasta do repositório:

```powershell
py -3.11 main.py
```

Os parâmetros ficam em `config.py`. O log aparece na tela e também é salvo em `logs/partida_<data>.log`.

### Formato do log

```
15:15:59 [0:03:26] (26,0) east - energia=100 - pontos=0 - obs=- - modo=EXPLORAR - acao=andar
```

Cada linha mostra: tempo de jogo, posição e direção, energia, pontos, observações, modo do agente e ação enviada.

No fim de cada partida o log também mostra o mapa que o bot conhece.

### Testes

Na pasta do repositório:

```powershell
py -3.11 -m unittest discover testes
```

Ou, de qualquer pasta, rodando um arquivo de teste direto (no VS Code, botão ▶ com o arquivo aberto):

```powershell
py -3.11 testes/teste_mapa.py
py -3.11 testes/teste_busca.py
py -3.11 testes/teste_agente.py
```

Os testes não usam o servidor.

### Pasta `devkit/`

Esses arquivos vieram com o devkit da disciplina, só compilados (`.pyc`), por isso funcionam apenas no Python 3.11.

- `HandleClient.pyc`: cliente TCP. Conecta ao servidor, envia os comandos e recebe as respostas numa thread própria. Usado em `bot.py`.
- `ScoreBoard.pyc`: uma linha do placar (nome, conectado, pontos, energia). Usado em `bot.py`.
- `Position.pyc`: posição `x`, `y`. Ainda não usado.
- `PlayerInfo.pyc`: dados de um jogador. Ainda não usado.
- `ShotInfo.pyc`: dados de um tiro. Ainda não usado.

## Ciclo do bot

1. Pede o estado do jogo (`g`) e espera a resposta.
2. Se o jogo está em `Game` e o agente não está morto, pede o status (`q`) e as observações (`o`) e espera as duas respostas.
3. Atualiza o agente, pede uma decisão, escreve a linha de log e envia a ação.
4. Espera `INTERVALO` (0,1 s) e repete.

O `HandleClient` recebe as mensagens numa thread própria; o `bot.py` só coloca cada mensagem numa fila e lê dessa fila no ciclo acima. Mensagens que chegam fora de ordem (`hit`, `damage`, entrada de jogadores, placar) são tratadas enquanto o bot espera a resposta que pediu.

A luz fraca aparece no enunciado como `weaklight`, tudo minúsculo; o bot aceita `weaklight` e `weakLight`.

## Mapa (base de conhecimento)

`mapa.py` guarda o que o bot sabe de cada casa do mapa e deduz onde é seguro andar, como no mundo do Wumpus:

- A casa onde o bot está fica `visitada`.
- Sem `breeze` na casa atual, nenhuma vizinha é poço. Sem `flash`, nenhuma vizinha é teletransporte. Uma casa livre das duas suspeitas fica `segura`.
- Com `breeze`, as vizinhas que ainda podem ser poço ficam `talvez_poco`. Se, em volta de uma casa com brisa, só sobrar uma vizinha possível, ela é `poco` com certeza. O mesmo vale para `flash` e `teleporte`.
- `blocked` depois de andar marca a casa da frente como `parede` (de ré, a de trás). Fora dos limites do mapa também conta como parede.
- Se a posição pula mais de uma casa depois de andar, a casa em que o bot ia entrar é `teleporte`.
- Os lugares onde já apareceu tesouro (`blueLight`) ou powerup (`redLight`) ficam guardados até o fim da partida, porque os itens reaparecem no mesmo lugar depois de um tempo.

O agente só passa por casas `segura` ou `visitada`. A única exceção é o modo ARRISCAR, explicado mais abaixo.

Símbolos do mapa no log:

- `@` bot
- `$` item visto
- `.` visitada
- `:` segura, ainda não visitada
- `#` parede
- `?` talvez poço ou talvez teletransporte
- `P` poço
- `T` teletransporte
- espaço: desconhecida

## Busca A\*

`busca.py` acha o caminho mais barato com A\*:

- O estado é `(x, y, direção)`, porque virar também custa uma ação.
- Ações: andar, andar de ré, virar à esquerda e virar à direita, todas com custo 1.
- Passar ao lado de uma casa suspeita custa `CUSTO_EXTRA_PERTO_DE_PERIGO` (1) a mais.
- Só passa por casas seguras; a casa de destino pode não ser segura (usado no modo ARRISCAR).
- Heurística: distância de Manhattan até o destino mais próximo. A busca aceita vários destinos e devolve o caminho para o mais barato.

## Máquina de estados

A cada ação o agente confere os modos de cima para baixo e fica no primeiro que se aplica:

```
FUGIR       levou tiro, energia < 40 e nenhum inimigo na mira
   ↓ senão
ATACAR      inimigo na mira a até 6 casas e energia >= 40: atira
            ouviu passos ou levou tiro sem ver ninguém: vira para procurar (até 3 vezes)
   ↓ senão
COLETAR     em cima de tesouro, de powerup (se falta energia) ou de luz fraca ainda não tentada
   ↓ senão
RECUPERAR   energia < 40 e há lugar de powerup conhecido
   ↓ senão
REVISITAR   lugar de tesouro a até 8 casas, que não foi visitado nas últimas 150 ações
   ↓ senão
EXPLORAR    casa segura ainda não visitada
   ↓ senão
REVISITAR   qualquer lugar de tesouro alcançável, que não foi visitado nas últimas 150 ações
   ↓ senão
ARRISCAR    casa suspeita de menor risco
   ↓ senão
PARADO      não faz nada
```

- **FUGIR:** vai pelo A\* até uma casa segura a pelo menos `DISTANCIA_DE_FUGA` (6) casas de distância e segue esse caminho até o fim.
- **ATACAR:** cada tiro custa 10 pontos e matar dá 1000, então vale atirar quando o inimigo está perto. Com energia baixa o bot não entra em troca de tiros.
- **COLETAR:** pegar custa 5 pontos mesmo sem item, por isso o bot não pega powerup com energia cheia e tenta cada luz fraca uma única vez.
- **RECUPERAR, REVISITAR e EXPLORAR:** escolhem um destino e vão até ele pelo A\*. O plano é refeito quando aparece `blocked`, quando a posição ou a direção não são as esperadas, ou quando alguma casa do caminho deixou de ser segura. Se o bot fica `LIMITE_DE_ACOES_PARADO` (8) ações sem sair da casa, desiste do destino até o fim da partida.
- **ARRISCAR:** só entra quando não há mais nada a fazer. Ordem de risco: talvez teletransporte, depois teletransporte conhecido, depois talvez poço. Talvez poço só é arriscado se o bot não conhece nenhum tesouro para revisitar. Nunca entra em poço certo.

## Parâmetros

Todos ficam em `config.py`:

- `ENERGIA_BAIXA = 40`: abaixo disso o bot foge de tiros, não ataca e procura powerup.
- `ALCANCE_TIRO = 6`: distância máxima do inimigo para atirar.
- `VIRADAS_PARA_PROCURAR = 3`: quantas vezes vira para procurar quem atirou ou quem está perto.
- `DISTANCIA_DE_FUGA = 6`: distância mínima da casa escolhida para fugir.
- `DISTANCIA_PARA_DESVIAR = 8`: até que distância um tesouro conhecido interrompe a exploração.
- `ESPERA_PARA_VOLTAR_AO_ITEM = 150`: ações até voltar a um lugar de item já visitado.
- `CUSTO_EXTRA_PERTO_DE_PERIGO = 1`: custo a mais, no A\*, de passar ao lado de casa suspeita.
- `ALVOS_CANDIDATOS = 10`: quantas casas mais próximas entram na busca de cada vez.
- `LIMITE_DE_ACOES_PARADO = 8`: ações sem sair da casa até desistir do destino.

## Resultados das partidas de teste

No servidor de treino, partidas de cerca de 5 min:

- **Commit 2** (só o mapa, andando ao acaso por casas seguras): 4438 pontos na partida.
- **Commit 3** (A\* e exploração): 6917 pontos, explorando quase o mapa inteiro sem cair em poço.
- **Commit 4** (máquina de estados): 16102 pontos, entrando na partida já com 1 min 23 s de jogo. Na partida seguinte, 14673 pontos com 2 min 23 s de jogo, com 10 tiros acertados em outro bot e nenhum recebido. O bot voltou 22 vezes a lugares de tesouro conhecidos e pegou o item de novo.

Os modos FUGIR e RECUPERAR não chegaram a ser usados no servidor, porque a energia não caiu abaixo de 40. Eles foram conferidos pelos testes em `testes/teste_agente.py`.

## Comportamento do servidor

Medido no servidor de treino (`atari.icad.puc-rio.br`):

- **Coordenadas:** começam em 0. O mapa vai de x = 0 a 58 e de y = 0 a 33, e `north` diminui o y.
- **Início da partida:** o bot nasce numa posição aleatória, virado para `north`, com 100 de energia e 0 pontos.
- **Estados do agente:** `ready` (fora de partida), `game` (vivo) e `dead`.
- **Morte:** cair num poço (cerca de −1000 pontos) ou perder toda a energia com tiros deixa o bot `dead` até o fim da partida. Não há renascimento.
- **Tiros:** cada tiro recebido tira 10 de energia, então 10 tiros matam.
- **Duração:** cerca de 5 min de `Game`, depois 30 s de `Gameover` e 30 s de `Ready`. O enunciado fala em 10 min na competição.
- **Respostas:** os comandos de ação (andar, virar, atirar, pegar) não têm resposta; o resultado aparece nas próximas observações. Em `Ready` o servidor não responde ao pedido de observações.
- **Placar:** o servidor envia o placar a todos os jogadores sempre que alguém o pede; por isso o bot só imprime o placar a cada 5 s.
- **Ritmo:** com `INTERVALO = 0,1` o bot faz cerca de 9 ações por segundo, e o servidor aceita todas.
- **Itens:** tesouros e powerups reaparecem no mesmo lugar depois de algum tempo (o mesmo lugar foi coletado duas vezes com 22 s de diferença).