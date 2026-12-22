# Minigame de atletismo — teste de 100 m

Primeiro minigame do DVD. Uma corrida curta em que o jogador aperta uma tecla repetidamente para ganhar
velocidade; o tempo define quantas **tampinhas** ele recebe. Cena, mapa e mecânica próprios; o jogador volta
ao mapa principal sem reiniciar a partida.

## Como jogar
1. No mapa principal, vá ao **portal "ATLETISMO"** no extremo direito (calçada, depois da cerca de testes).
2. Aproxime-se (aparece um balão `!` e o prompt "E Entrar") e interaja. Responda **"Participar do teste"**.
3. Na introdução, aperte **ESPAÇO** (ou o botão) para iniciar. Contagem 3-2-1-VAI.
4. Aperte **ESPAÇO (ou E) repetidamente**. Cruze a linha de chegada quadriculada.
5. Veja o resultado e as tampinhas recebidas. **Voltar ao mapa** (botão libera ~1,2 s depois do resultado) —
   você reaparece em frente ao portal.

`Esc` na introdução volta ao mapa sem correr (sem recompensa e sem gastar tentativa).

## Arquitetura
| Arquivo | Papel |
|---|---|
| `scenes/maps/athletics/athletics_minigame.tscn` | Cena independente: pista (TileMapLayer), arquibancadas e props (y-sort), corredor, câmera, UI |
| `scenes/ui/athletics/race_ui.tscn` + `scripts/minigames/athletics/race_ui.gd` | Introdução, contagem, HUD (tempo, progresso, velocidade), banner de chegada, resultado |
| `scripts/minigames/athletics/race_controller.gd` | Máquina de estados INTRO → COUNTDOWN → RUNNING → FINISHED → RESULT; movimento, animação, câmera |
| `scripts/minigames/athletics/race_model.gd` | Modelo puro da corrida (velocidade, atrito, toques); `simulate()` serve para testes/calibragem |
| `scripts/minigames/athletics/track_floor.gd` | Pinta a pista a partir de `data/athletics_track.json` |
| `scripts/systems/athletics_manager.gd` | Autoload: entrada, recompensa única, limite diário, retorno ao mapa |
| `scripts/world/minigame_entrance.gd` | Interagível do portal no mapa principal |
| `data/athletics.json` | Todos os números (distância, modelo, limiares, recompensas) |
| `data/dialogues/atletismo_entrada.json` | Confirmação (reutiliza o sistema de diálogo) |

**Reuso (nada duplicado):** `Dialogue` (confirmação + efeito novo `start_minigame` em `Rules`), `Inventory` (tampinhas),
`Clock` (custa tempo de jogo), `GameState` (novo modo `MINIGAME`, flags), `Interactable`/indicadores, `Fx` (poeira),
`UIKit` + tema, `Assets`. O estado da partida vive nos autoloads, então trocar de cena **não** o reinicia.

### Entrada e retorno
- Interagir com o portal grava o **ponto de retorno** (`AthleticsManager.set_return_point`, em frente ao portal).
- O diálogo aplica `start_minigame`; quando ele termina, o gerenciador muda para a cena do minigame (modo `MINIGAME`:
  o relógio para e o mapa principal é descarregado).
- Voltar usa o caminho "carregar posição" do `Game` (`start_from_save` + `player_position`), que só reposiciona o
  jogador: tampinhas, inventário, missões, afinidades e flags continuam intactos.

## Mecânica
Modelo (`RaceModel`, unidades em px e s; 12,8 px = 1 m):
- Cada toque soma `tap_gain × (1 − v/v_max)` à velocidade (impulso menor perto do máximo).
- Atrito contínuo: `drag_base + drag_lin × v` por segundo.
- Valores: `v_max=170`, `tap_gain=15`, `drag_base=5`, `drag_lin=0,30`.
- Toques antes da largada e durante a contagem são ignorados (sem "queimar a largada").
- O tempo de chegada é interpolado dentro do quadro em que se cruza a linha (resultado preciso).

Tempos simulados (taps/s constantes, 100 m): 5 → 14,5 s · 6 → 13,4 s · 8 → 12,0 s · 9 → 11,5 s · 11 → 10,8 s · 14 → 10,1 s.

## Recompensas (decisão de balanceamento)
| Resultado | Condição | Tampinhas |
|---|---|---|
| Participação | concluir a prova | **2** |
| Bom tempo | ≤ **13,0 s** (~6,5+ toques/s) | **+4** (total 6) |
| Excelente | ≤ **11,5 s** (~9+ toques/s sustentados) | **+4** (total 10) |

Justificativa: a economia atual tem rosquinha = 3, caderno = 8, lixeira = 2–3, missão principal = 10. Uma corrida
boa paga o preço de ~2 rosquinhas; a excelente, o de uma missão pequena. Participar sempre paga algo, para não punir
quem tem pouca coordenação. Cada tentativa custa **10 min** de tempo de jogo.

**Anti-farm:** a partir da 4ª tentativa **no mesmo dia** do jogo só a recompensa de participação é paga (a tela
avisa). O contador usa flags (`atletismo_tentativas_dia_<dia>`) e portanto é salvo no save normal.

**Recompensa única:** `AthleticsManager.finish_race()` só paga se houver uma tentativa aberta (`begin_attempt()`
é chamado ao dar a largada). Chamadas repetidas (ficar no resultado, teclar mais) devolvem o mesmo resultado
sem pagar de novo. O botão de voltar só libera ~1,2 s após o resultado, para não sair sem ver o placar.

## Arte (tools/art/athletics.py)
Tileset da pista (18 tiles: pista, faixas, curbs com marcas de 10 m, largada, chegada quadriculada, cercas, painéis
IFRN/CNAT), arquibancada com torcida, placar, blocos de largada, barreiras, colchão de salto, caixa de areia, portal
de entrada (`assets/props/portal_atletismo.png`), corredor em 5 frames (agachado + ciclo de corrida), contagem
3-2-1-VAI, banner CHEGADA!, barras, medalhas (ouro/prata/bronze), cronômetro, tecla ESPAÇO. Tudo gerado por código.

## Testes
`tests/smoke_test.gd` cobre: tempos por ritmo, faixas de recompensa, pagamento único, limite diário, entrada
(foco, confirmar/recusar, ponto de retorno), contagem, corrida até a chegada, resultado, bloqueio de reentrada,
retorno com posição/tampinhas/inventário/missões preservados. `tests/screenshots_athletics.gd` captura telas reais.

## Fora do escopo (de propósito)
Torneios, ranking, adversários (NPCs correndo), treinamento, outras modalidades, recordes complexos.
Ideias futuras: raias com NPCs, modalidades (salto, arremesso — os props de colchão/areia já estão no cenário),
bônus de ritmo, ranking local.
