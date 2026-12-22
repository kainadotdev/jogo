# Guia de conteúdo (data/)

**Condições** (`if`, dict = E lógico; lista = vários dicts): `flag`, `not_flag`, `has_item`, `not_has_item`, `has_clue`, `not_has_clue`,
`affinity_min/max {id,value}`, `tampinhas_min`, `quest_state {id,state: none|active|completed}`, `objective_done {quest,objective}`,
`period [manha|tarde|noite]`, `day_min`, `suspicion_min/max`, `reputation_min/max {group,value}`, `deduction`.

**Efeitos**: `add_clue`, `give_item`, `remove_item`, `tampinhas {amount}`, `affinity {id,amount}`, `reputation {group,amount}`, `suspicion`,
`set_flag {flag,value}`, `start_quest`, `complete_objective {quest,objective}`, `complete_quest`, `toast`, `open_shop`, `show_hint`, `advance_time {minutes}`, `start_minigame {id: "athletics"}` (abre o minigame quando o diálogo termina).

**Diálogo** (`data/dialogues/<id>.json`, nó `start` obrigatório). Nó: `speaker`, `text`, `effects`, `branch [{if,next}]`, `next`,
`choices [{text,if,effects,next}]`. Nó sem `text` é roteador. `next` vazio encerra. `{player}` vira o nome do jogador.
Dialogue id do NPC = `<character_id>_main` (ou `dialogue_id` no nó).

**Itens**: `categories` (consumivel, missao, colecionavel, investigacao), `use_effects`, `clue_id` (registra pista ao obter),
`discardable`, `giftable`. Lojas nunca vendem itens de investigação (o validador reclama).

**Pistas**: `type` (objeto, pessoa, local, acontecimento), `extra [{flag,text}]` (descrição que se libera). `deductions` ligam duas pistas.

Depois de editar, rode o teste de fumaça: ele aponta qualquer referência quebrada.
