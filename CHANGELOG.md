# Changelog
## Portaria exterior reconstruída em L a partir das fotografias (Camera.zip)
- Mapa novo de 1948×960 com o percurso em L: trecho horizontal (calçada sob o muro, pista de paralelepípedo, avenida) que vira ao sul na quina azul e segue pela calçada da avenida. Piso visto de cima (calçada de blocos, meio-fio amarelo, paralelepípedo, asfalto, faixa de pedestres, marcações amarelas de vaga e de pista).
- Trecho do muro (oeste da guarita): quina com painel azul, muro branco com faixa vermelha e as 4 lixeiras, prédio ocre de cobertura branca e corrimão verde, vão com gradil verde, Museu de Minérios recuado e **250 px antes da guarita** (antes estava colado nela), muro liso. A guarita, a passagem e o muro do letreiro continuam sendo a arte original (preservados, deslocados 444 px para leste).
- Trecho vertical: gradil verde sobre canteiro de azulejo vermelho com sebe, ilha do totem do IFRN (meio-fio azul e branco), pilar de pedra com coluna azul, **rampa como superfície de piso inclinada vista de cima** (nervuras azul e branco, borda azul e branco, extremidades em cunha), prédio branco de janelas verdes e portão, parede de azulejo azul com prédio amarelo.
- Objetos com y-sort (nó `Entities`): árvore da quina, lixeiras, blocos de concreto e poste amarelo, totem, toco, árvores verdes (reuso de `arvore.png`), poste branco e o pórtico preto e amarelo (a viga fica sempre acima do jogador).
- Cena regenerada: `tools/portaria_exterior_cena.py` (lê `tools/art/portaria_exterior_layout.json`). Colisões do muro, gradil, rampa, prédios, ilha, blocos, árvores e limites do mapa; a entrada da portaria e a saída da portaria interior (`SaidaPortaria` -> (919,132)) acompanham a guarita.
- Geradores: `tools/art/portaria_exterior_L.py` (fonte original versionada em `tools/art/fontes/`). Não rode `tools/build_portaria.py` (pipeline antigo, reescreveria a cena). Prévia: `docs/portaria_exterior_L_preview.png`.
- `tests/smoke_test.gd` verifica o percurso em L, a rampa e a ilha bloqueando, o afastamento do museu, as pontas do mapa e o y-sort.

## Colisão das paredes + sala de cadastro
- `Paredes` volta a ter colisão (69 retângulos gerados do mapa por `tools/build_portaria_colisoes.py`); a porta da sala de cadastro fica livre.
- Mesa de cadastro e atendente viradas para a esquerda (arte nova de lado, cadeira de lado). `RegistrationClerk`: `facing` e `seat_drop`.
- 6 funcionários trabalhando sentados em 6 mesas, na sala da direita (novo `OfficeWorker`).
- Ajustes mínimos: `AlunoFila` passou para a fila oeste da mesa, `AlunoHall2` saiu de dentro da parede.
- Teste novo: `tests/walls_and_office_test.tscn`.
## Catracas tripé em escala + animação de passagem
- Corrige o `catraca_estados.png` (estava com uma imagem de pré-visualização de 1560x270, o que deixava as catracas gigantes): nova arte no estilo do jogo, frame 32x40 como a original (corpo de inox com tampa preta, tela de identificação, LED verde/vermelho, poste).
- Novo mecanismo giratório: 3 braços em um único eixo (24 frames = 120°, duas camadas para passar atrás/na frente do corpo). Ao empurrar a catraca liberada o conjunto gira junto, com aceleração/desaceleração, e para na nova posição (os dois sentidos). Som `catraca_giro.wav`.
- `Turnstile`: `spin(direction)`, sinal `passed`, `is_spinning`, `pass_count`. API anterior (`deny`, `grant`, `set_open`, `used`, `_spr`, `FRAME_*`) intacta; cena `registration_area.tscn` e colisões não mudaram.
- Teste novo: `tests/turnstile_pass_test.tscn`. Arte: `tools/art/turnstile.py`.
## [Não lançado] — dev-reinicio
- Reinício: remove protótipo com mapa SVG e script único.
- Adiciona base de mecânicas sem mapa (ver docs/DEVELOPMENT_STATUS.md), conteúdo em JSON e teste de fumaça headless.
- Assets: sprites de personagens, facesets e ícones de itens (tools/generate_assets.py) integrados ao jogador, NPCs, diálogo, inventário, loja e HUD.
- Arte completa da etapa 1: tileset do campus, 28 props (portão animado), itens, UI 9-slice com fonte bitmap própria, facesets com emoções, efeitos, menu ilustrado, luz por período do dia (ver ART_ASSET_PLAN.md).
- Mundo: entidades com origem nos pés e y-sort; jogador com sombra, respiração e poeira; indicadores de interação (balão, brilho, cadeado); fita zebrada em áreas restritas.
- Ferramentas: build_all.sh, build_sandbox.py, build_tileset.gd, build_theme.gd, audit_assets.py, tests/screenshots.tscn.
- Minigame de atletismo: portal de entrada no mapa principal (extensão à direita), cena própria com pista, corrida por toques, contagem/HUD/resultado, recompensa única em tampinhas (limite diário), retorno ao mapa preservando a partida. Ver docs/ATHLETICS_MINIGAME.md.
- Introdução: área isolada de cadastro (catraca com estados, porteiro reativo, sala de cadastro), criador de personagem modular (corpo/cabelo/roupa em camadas, composição em tempo de execução), `PlayerProfile` persistente usado em todas as cenas, efeitos sonoros. Ver docs/ONBOARDING.md.

## Portaria exterior
- Exterior da portaria finalizado a partir da arte existente: Museu de Minérios, grades à esquerda, portão no vão do muro e sombreamento discreto.
- Nova fase `portaria_exterior` com colisões, porteiro na calçada e entrada pela esquerda ligada à área de cadastro (`AreaTransition`); saída de volta na porta do saguão.

## Atualização da portaria (interna e externa)
- Interior: 4ª catraca (Catraca4), grades (cabine do porteiro e fechamento lateral da linha de catracas), porta aberta na parede da sala de cadastro, mesa principal com atendente sentada (`RegistrationClerk`), 3 mesas extras, cadeiras, estudantes de ambiente (`AmbientStudent`), colisões das paredes (`data/portaria_paredes.json`, geradas por `tools/art/portaria_interna.py`) e `AccessGoal` reposicionado para o lado das catracas.
- Cadastro: interagir com a atendente → diálogo (`atendente_cadastro`, termina em "Sorria!") → criador de personagem → flash branco (`ScreenFlash`) → tela de sucesso.
- Exterior: entrada principal redesenhada (`tools/art/portaria_externa.py`, parte de `portaria_final_original.png`); céu transparente + nuvens animadas atrás do mapa (`CloudDrift`, `ceu.png`, `nuvens.png`).
- Atenção: `tools/build_onboarding.py` NÃO deve ser executado — regenera `registration_area.tscn` do zero e apaga a montagem manual atual.
- Não validado no Godot (sem executável no ambiente de edição): abrir as cenas, rodar `tests/smoke_test.tscn` e conferir o fluxo.

## Personagens — mais detalhe (mesmo molde 16x24, mesma estrutura de sheets)
- `tools/art/parts.py`: corpo, roupa e cabelo redesenhados com sombreamento em 3 tons (pele e cabelo continuam recoloríveis em jogo): olhos 1x2 com íris/pupila, sobrancelhas, nariz, orelhas, mãos, pescoço; golas, punhos, emblema da farda, bolso/capuz do moletom, cintos, sapatos com brilho/sombra; cabelos com brilho, sombra e mechas nas 4 direções.
- `tools/art/characters.py`: personagens nomeados (kn, maria, sofia, porteiro, cantina, player, atendente) usam o mesmo desenho das peças, com acessórios próprios (óculos, gravata, avental, boné, bigode, pulseira, crachá). Facesets também atualizados.
- Regenerar: `python3 -c "import characters, parts; characters.build_all(); parts.build_all()"` dentro de `tools/art`. Dimensões, ordem de frames, origem nos pés e catálogo `data/character_parts.json` inalterados.
- Não validado no Godot (sem executável no ambiente): reabrir o projeto para reimportar os PNGs e conferir em jogo.

## Entrada principal para o campus (superior direita) + cena do campus
- Interior (`tools/art/portaria_interna.py`): vão de 64 px na parede leste, acima da sala de cadastro, com corredor de piso vermelho, soleira tátil e setas. Nó `EntradaCampus` (AreaTransition) leva a `scenes/levels/campus_praca.tscn`. Paredes e `Bounds/Right` atualizados para liberar o corredor.
- Nova cena `campus_praca.tscn` (`tools/art/campus_praca.py`): praça de tijolo com piso tátil, pátio de areia com árvore e poste, fundos da portaria com porta (`VoltarPortaria`, interativa) e pedra cinza com cones. Volta ao interior em (729,-161).
- Grades entre as catracas (`GradeEntre1..3`): fecham as frestas de 26 px; agora o lado norte só é alcançável pelas catracas liberadas.
- Saída inferior esquerda (`SaidaPortaria` → exterior) mantida sem alterações.
- Verificação feita: busca de caminho estática sobre as colisões das cenas (catracas fechadas/liberadas, sala, corredor, campus). Não foi executado no Godot.

## Interior da portaria v2 (`tools/build_interior_v2.py`)
- Chão: mapa de tiles de 16 px; todos os blocos do chão têm o mesmo tamanho e paredes/portas caem em múltiplos de 16 (sem blocos cortados). Gera `assets/maps/portaria_interior.png`, `data/portaria_paredes.json` e reposiciona as entidades das cenas. `tools/art/portaria_interna.py` ficou obsoleto para o interior (ainda gera sprites/atendente).
- Corredor do campus mais curto e estreito (64 px); sala de cadastro menor (192x256 px) com 2 mesas extras.
- Porteiro e balcão em L movidos para a esquerda, mais perto da entrada, com portão da cabine (2 grades) na abertura norte.
- Catracas centralizadas (espaçadas em 64 px), com grades alinhadas ao tile fechando a linha; a zona de chegada (`AccessGoal`) foi recalculada.

## Reconstrução visual: portaria interna e tapete vermelho
- Interior (`tools/build_interior_v2.py`): paredes no estilo da referência (contorno, faixa cáqui, linha interna), faces azulejadas com rodapé, detalhes de parede (ar-condicionado, interfone, extintor, mural, relógio), poças de luz e sombra ao pé das paredes; +3 NPCs no salão (`AlunoHall3..5`).
- Campus (`tools/build_campus_v2.py`): mapa contínuo 640x1280 unindo os anexos 2 e 3 — tapete de tijolinho 8x4, bordas táteis, canteiros com plantas/tocos/árvores, pátio de areia, postes, bancos, faixas de pedestre nos vãos, gramado, via com faixa amarela, prédio dos fundos da portaria com porta. Props viraram sprites com y-sort (`assets/props/campus/`) e colisão só na base. Chegada do interior: ao lado da porta (112,1156).
- Verificação: busca de caminho estática (interior com catracas fechadas/liberadas, campus). Não executado no Godot.

## Fidelidade às referências (`tools/build_portaria_v3.py`)
- As imagens de referência (entradadentro, tapetevermelho1, tapetevermelho2) passaram a ser a arte dos mapas, em resolução nativa (tile de 24 px, personagens 16x24). Interior 552x552; praça (tapete 1) e corredor (tapete 2) 648x1152 cada, ligados por transições.
- Interior: colisões derivadas da própria imagem (155 retângulos de 6 px), catracas no salão alto sob a entrada vermelha, grades fechando a linha, cabine do porteiro no balcão em L, sala de cadastro à direita com a mesa da atendente, entrada do campus no topo direito (tapete vermelho), saída para a rua em baixo à esquerda (destino inalterado).
- `registration_area.tscn` foi reescrita do zero (sem os nós antigos). `registration_room.tscn` não é mais instanciada.
- Backups da arte gerada anteriormente: `assets/maps/*_v2gen.png`.
- Verificação: busca de caminho estática (catracas fechadas/liberadas). Não executado no Godot; `tests/smoke_test.gd` ainda usa coordenadas antigas.
