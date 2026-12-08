# INF1771 – Desafio dos Drones

## Como rodar

Requer **Python 3.11**: 
    `.pyc` do devkit do professor só funcionam nessa versão.

Na pasta do repositório:

```powershell
py -3.11 main.py
```
parâmetros ficam em `config.py`.
Log aparece na tela e também é gravado em `logs/partida_<data>.log`.

### Formato do log

```
15:15:59 [0:03:26] (26,0) east - energia=100 - pontos=0 - obs=- - modo=PROVISORIO - acao=andar
```

Cada linha mostra: tempo de jogo, posição e direção, energia, pontos, observações, modo do agente e ação enviada.

### Pasta `devkit/`

O professor disponibilizou estes arquivos apenas compilados (`.pyc`), por isso só funcionam no Python 3.11.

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