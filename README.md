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

## Como rodar

Usamos **Python 3.11**, porque os arquivos do devkit da disciplina vêm compilados (`.pyc`) e só rodam nessa versão.

Na pasta do repositório:

```powershell
py -3.11 main.py
```

Os parâmetros ficam em `config.py`. O log aparece na tela e também é salvo em `logs/partida_<data>.log`.

### Formato do log

```
15:15:59 [0:03:26] (26,0) east - energia=100 - pontos=0 - obs=- - modo=PROVISORIO - acao=andar
```

Cada linha mostra: tempo de jogo, posição e direção, energia, pontos, observações, modo do agente e ação enviada.

No fim de cada partida o log também mostra o mapa que o bot conhece.

### Testes

Na pasta do repositório:

```powershell
py -3.11 -m unittest discover testes
```

Ou, de qualquer pasta, rodando o arquivo de teste direto (no VS Code, botão ▶ com `testes/teste_mapa.py` aberto):

```powershell
py -3.11 testes/teste_mapa.py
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

## Mapa (base de conhecimento)

`mapa.py` guarda o que o bot sabe de cada casa do mapa e deduz onde é seguro andar, como no mundo do Wumpus:

- A casa onde o bot está fica `visitada`.
- Sem `breeze` na casa atual, nenhuma vizinha é poço. Sem `flash`, nenhuma vizinha é teletransporte. Uma casa livre das duas suspeitas fica `segura`.
- Com `breeze`, as vizinhas que ainda podem ser poço ficam `talvez_poco`. Se, em volta de uma casa com brisa, só sobrar uma vizinha possível, ela é `poco` com certeza. O mesmo vale para `flash` e `teleporte`.
- `blocked` depois de andar marca a casa da frente como `parede` (de ré, a de trás). Fora dos limites do mapa também conta como parede.
- Se a posição pula mais de uma casa depois de andar, a casa em que o bot ia entrar é `teleporte`.
- Powerups (`redLight`) vistos ficam guardados até o bot passar pela casa e não ver mais a luz.

O agente só anda para casas `segura` ou `visitada`. Se nenhuma vizinha é segura, ele fica parado.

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