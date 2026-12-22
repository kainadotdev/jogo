# Introdução: catraca, porteiro e cadastro

Área **isolada** (não usa o mapa principal nem o exterior da portaria) que apresenta o cadastro inicial e a
criação do personagem. Ainda **não está conectada** ao mapa principal.

## Como testar
Menu principal → **"Testar: introdução (cadastro)"**. Ou: `GameState.pending_level = "res://scenes/onboarding/registration_area.tscn"`
antes de carregar `scenes/game.tscn`. Controles normais (WASD, E).

## Sequência
1. Você aparece no saguão, perto da porta de vidro. Balcão do porteiro à esquerda, 3 catracas no centro, sala de cadastro à direita (placa "CADASTRO").
2. Interagir com uma catraca: **acesso negado** (LED vermelho piscando, "X" na tela, som de erro, aviso).
3. O porteiro (atrás do balcão): **exclamação** sobre a cabeça, vira-se para você, a exclamação some quando a conversa começa.
   Diálogo: "Ei! Você ainda não fez seu cadastro?" / "Entre na sala à sua direita...".
4. Na sala, usar o **terminal** abre o criador: nome, gênero, tom de pele, cabelo, cor do cabelo e roupa, com prévia (corpo girável + rosto).
5. Confirmar: valida o nome, salva, mostra **"Cadastro realizado com sucesso!"** e o porteiro avisa pelo interfone que a catraca já libera.
6. Voltar à catraca: o cadastro é reconhecido, **luz verde**, tela OK e passagem livre. Ao empurrar a catraca liberada, os **três braços giram juntos 120°** (um único eixo, com aceleração/desaceleração, som de roquete) e param na nova posição; funciona nos dois sentidos. Atravessar registra o fim da sequência.

## Estados (`RegistrationSequence`)
`pending → blocked → alerted → registering → registered → granted`. Só as transições da tabela `ALLOWED` são aceitas
(ex.: o terminal não abre antes do aviso; o cadastro não repete; a catraca não libera sem cadastro).
O estado vive em `GameState.flags` (`onb_state`, `onb_alerted`, `onb_registered`, `onb_granted`, `onb_crossed`) → é salvo
pelo `SaveSystem` e usado pelos diálogos (`porteiro_cadastro` muda de fala conforme a etapa).
A catraca **confere o cadastro real** (`PlayerProfile.is_registered()`), não só o estado: adulterar a flag não libera.
Cancelar o criador (Esc) não grava nada e volta a `alerted`. Salvar no meio: `registering` volta a `alerted`, `blocked` volta a `pending`.

## Dados do personagem (`PlayerProfile`, autoload)
Nome, aparência (`gender, skin, hair, hair_color, outfit`) e `registered`. Salvo em `user://savegame.json` (chave `profile`,
saves antigos sem ela carregam normalmente). `GameState.player_name` é atualizado (usado pelos diálogos). Qualquer cena pega a
aparência por `PlayerProfile.walk_texture()` / `run_texture()` / `face_texture(emoção)`: o jogador do mapa, o corredor do atletismo,
o rosto nos diálogos e o retrato do perfil já usam.

## Personagem modular (`CharacterComposer`)
Camadas separadas por molde (`walk` 64x96, `run` 80x24, `face` 192x48): `body_<gênero>`, `outfit_<roupa>_<forma>`, `hair_<estilo>`
em `assets/characters/parts/<molde>/`. Compostas **em tempo de execução**: pele e cabelo usam cores-família (vermelho/verde puros)
recoloridas pelas escolhas; o contorno é refeito sobre a união; resultado em cache. Sem sprite por combinação (5 tons × 7 cores × 7 cabelos
× 5 roupas × 3 corpos = milhares de combinações a partir de ~60 PNGs).
Opções iniciais: 3 gêneros, 5 tons de pele, 7 estilos (curto, raspado, chanel, longo, cacheado, coque, rabo), 7 cores, 5 roupas
(farda do IFRN, moletom, camiseta e bermuda, jaqueta azul/verde).
**Adicionar opção:** colocar os PNGs das 3 camadas em `parts/` + entrada em `data/character_parts.json` (o criador lista sozinho).
Acessórios futuros: nova camada no mesmo molde (basta incluir na lista de camadas do compositor).

## Arquivos
`scenes/onboarding/{registration_area,registration_room,character_creator}.tscn` · `scripts/onboarding/{registration_sequence,turnstile,
registration_terminal,registration_room,character_creator}.gd` · `scripts/characters/{player_profile,character_composer}.gd` ·
`data/character_parts.json`, `data/dialogues/porteiro_cadastro*.json`, `data/dialogues/porteiro_interfone.json` ·
arte: `tools/art/{parts,onboarding}.py` (props em `assets/onboarding/`, sons em `assets/audio/sfx/`) · `tools/build_onboarding.py`.

## Fora do escopo
Matrícula real, documentos, integração externa, outros funcionários, conexão com o mapa principal, acessórios (estrutura pronta).

## Conexão com o exterior da portaria
`scenes/levels/portaria_exterior.tscn` (gerada por `tools/build_portaria.py`; arte por `tools/art/portaria_exterior.py`,
partindo de `assets/maps/portaria_base.png`, a arte original preservada). O jogador começa na calçada; o porteiro (NPC) fica
ao lado da guarita. Entrar pela **abertura esquerda** da portaria (depois da guarita e do bloco azul) aciona a `AreaTransition`
`EntradaPortaria` → `registration_area.tscn` (fade curto, aparece junto à porta). A `SaidaPortaria` na porta do saguão volta
à calçada. O menu "Testar: introdução" agora começa no exterior. A mecânica de cadastro/catraca não foi alterada.
Museu e grades: referência em `docs/portaria_referencia_museu.png`. O vão do muro vermelho virou portão fechado (com colisão).


## Catraca tripé (arte e animação)
- Arte na escala do jogo (frame 32x40, mesma âncora e mesma faixa de passagem de antes): `tools/art/turnstile.py`
  gera `catraca_estados.png` (corpo fixo, 4 estados: espera | negado A | negado B | liberado),
  `catraca_braco_tras.png` e `catraca_braco_frente.png` (mecanismo: 24 frames = 120°) e `catraca_giro.wav`.
  `tools/art/onboarding.py` chama esse gerador. Rodar só a catraca: `cd tools/art && python3 turnstile.py`.
- Visual montado em `turnstile.gd`: braços atrás -> corpo -> braços na frente + cubo. As duas camadas dos braços usam
  sempre o mesmo frame, então os três braços giram como um conjunto rígido.
- Gatilho: `PassZone` (criada em código) na faixa da catraca. Liberada, o jogador que anda em direção ao braço (de baixo
  para cima = sentido +1; de cima para baixo = -1) dispara `spin()`. `spin()` também pode ser chamado direto (ex.: NPC).
  Sinal `passed(turnstile, direction)` ao terminar. Teste: `res://tests/turnstile_pass_test.tscn`.

## Paredes e sala de cadastro (lado direito)
- **Colisão das paredes**: `Paredes` (StaticBody2D, na origem) é gerado por `tools/build_portaria_colisoes.py`, que lê as cores de
  `assets/maps/portaria_interior.png` (topo oliva + faces azulejadas) e reescreve o nó na cena e `data/portaria_paredes.json`.
  Ajustes manuais: `EXTRAS` (parede a mais) e `PORTAS` (vãos livres; a porta da sala de cadastro fica em x 229..258, y 303..350).
  Trocou o mapa? Rode o script de novo (`--preview img.png` só gera uma imagem de conferência).
- **Mesa de cadastro virada para a esquerda**: a atendente fica no lado leste, olhando para o oeste (para quem entra pela porta).
  `RegistrationClerk` ganhou `facing` (0 baixo, 1 esquerda, 2 direita, 3 cima) e `seat_drop` (corpo desce para parecer sentada).
- **Funcionários**: `OfficeWorker` (`scripts/world/office_worker.gd`) = AmbientStudent sentado, com cadeira de lado e animação de
  digitar. 6 mesas de trabalho (`MesaE1..3`, `MesaW1..3`, as do lado oeste espelhadas com `flip_h`) em duas fileiras frente a frente.
  Arte: `tools/art/mesas_laterais.py`. Teste: `res://tests/walls_and_office_test.tscn`.
