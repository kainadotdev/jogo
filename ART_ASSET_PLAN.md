# ART_ASSET_PLAN — DVD: Diretoria vs Diretoria

Plano de produção artística, auditoria de placeholders e estado atual. Atualizado ao final da etapa de arte.
Legenda de status: **OK** = criado e integrado · **Reservado** = criado, ainda sem conteúdo no jogo que o use · **Pendente** = não existe.
Prioridade: **P0** bloqueia jogar · **P1** necessário para a primeira fase completa · **P2** importante · **P3** desejável.

## 1. Direção de arte (aplicada a tudo)
- **Pixel art top-down 3/4**, tile base 16×16, viewport 640×360 (escala inteira 2× / 3×), filtro *nearest*, sem anti-aliasing.
- **Paleta mestra** (`tools/art/common.py`, ~40 cores): verdes institucionais (IFRN) como cor de marca, tons quentes de Natal/RN
  (terracota, areia, sol), azul-marinho para UI, tinta quase-preta `#1b1b26` como contorno único de personagens/objetos.
- **Personagens**: 16×24 px, origem nos pés, contorno ink, cabeça grande/legível; cada calouro com silhueta e paleta próprias seguindo a ficha.
- **Objetos**: silhueta reconhecível, luz vinda de cima-esquerda, sombra suave embutida, origem na base (y-sort).
- **UI**: peças 9-slice (painel azul-marinho com cantos chanfrados e filete verde, botões com 4 estados, foco amarelo), fonte bitmap própria.
- **Identidade**: arte 100% original desenhada por código (reprodutível via `tools/generate_assets.py`); nenhum asset de terceiros e nenhum logotipo oficial do IFRN foi reproduzido (a placa usa apenas texto "IFRN CAMPUS").
- **Técnica**: pixel art procedural (Pillow) → PNG; tileset e tema montados por scripts Godot (`tools/build_tileset.gd`, `tools/build_theme.gd`).
  Geração por IA de imagem **não** foi usada (não há ferramenta de geração de imagem neste ambiente); ver pendências.

## 2. Auditoria: o que era placeholder (e o que aconteceu)
| Onde (código/cena) | Placeholder encontrado | Resolução |
|---|---|---|
| `Interactable._draw` + `debug_visual` | retângulo colorido + nome em texto em todo NPC/objeto/portão | NPC com sprite; objetos com sprite de prop; portão animado; debug só aparece se faltar arte. Contorno branco de foco mantido (GDD 16.4) |
| `sandbox_mecanicas.tscn` | `Polygon2D` cinza como chão, `Polygon2D` marrom como caixote | TileMapLayer com tileset do campus; caixote é sprite com colisão |
| `PlayerController._draw` (versão antiga) | retângulo azul + círculo | sprite animado (andar 4 dir., respiração), sombra, poeira |
| `UIKit` / HUD / menus | `StyleBoxFlat` liso como visual de todos os painéis e botões | tema 9-slice `dvd_theme.tres` aplicado ao projeto inteiro |
| Fonte | fonte padrão vetorial da engine, sem acentos pixelados | fonte bitmap `dvd_pixel` (122 glifos, acentos PT-BR) |
| `main_menu.gd` | `ColorRect` chapado + texto "DVD" | ilustração 640×360 + logo |
| `dialogue_box.gd` | `ColorRect` com letra inicial como "faceset"; afinidade como texto "♥ 12" | faceset 48×48 com 4 emoções; 5 corações + coração flutuante |
| HUD | texto "Tampinhas:", "Suspeita:", "[E]" | ícones (tampinha, relógio/sol/lua, olho, missão) e keycaps |
| Texto fazendo papel de ícone | `★ █ ░ ▶ ⇄ ♥ 🔒 [x] ·` (a fonte nem desenha vários) | estrela, corações, setas, checkboxes, cadeado e ícones de pista como imagens |
| Avisos (toasts) | só texto colorido | ícone por tipo (11) |
| Quadro de pistas | lista com prefixo "[Obj]" | ícone por tipo de pista, quadradinho de cor por conexão |
| Dia/noite | inexistente | `CanvasModulate` por período (manhã/tarde/noite) |
| Efeitos | inexistentes | balões de interação, brilho de pista, poeira, explosão de coleta |

## 3. Inventário completo de artes

### 3.1 Personagens e NPCs
| Nome | Categoria | Onde é usado | Dimensões | Estilo | Status | Prio |
|---|---|---|---|---|---|---|
| player (sheet) | sprite | jogador | 64×96 (4 col × 4 lin, frame 16×24) | pixel, contorno ink | **OK** (arte base; jogador não tem ficha) | P1 |
| kn, maria, sofia (sheets) | sprite | NPCs calouros | 64×96 | segue fichas DIACIN/DIACON/DIAREN | **OK** | P0 |
| porteiro, cantina (sheets) | sprite | NPCs provisórios | 64×96 | pixel | **OK** (provisórios) | P0 |
| shadow | sprite | sombra sob personagens | 16×6 | alfa suave | **OK** | P2 |
| faces ×6 × 4 emoções (neutro, feliz, bravo, surpreso) | faceset | caixa de diálogo, perfil | 48×48 | busto, contorno ink | **OK** (24 arquivos) | P0 |
| Frames de andar dos NPCs | animação | NPCs passeando/rotinas | frame 16×24 | — | **Pendente** (NPCs só respiram parados; sheet já suporta) | P2 |
| Expressões extras (triste, envergonhado/"sonolento" do KN, sorriso torto da Maria) | faceset | diálogos | 48×48 | — | **Pendente** | P3 |
| Vilão corrupto, aliados, seguranças, professores, funcionários genéricos | sprite+faceset | GDD 6.3/11.1 | 64×96 / 48×48 | — | **Pendente** — não há ficha; não inventei identidade | P1 |
| Variações do jogador (escolha de personagem, foto 3×4 do perfil) | sprite+faceset | GDD 15.2 | — | — | **Pendente** | P2 |
| Animações de ação (examinar, correr, surpresa, sentar/dormir do KN) | animação | cutscenes/eventos | frame 16×24 | — | **Pendente** | P3 |

### 3.2 Cenários e tilesets
| Nome | Categoria | Onde | Dimensões | Estilo | Status | Prio |
|---|---|---|---|---|---|---|
| campus.png / campus.tres (32 tiles: grama ×3, terra, calçada ×2, intertravado, asfalto ×2, faixa, meio-fio ×2, pisos interno ×3, piso tátil, fachada, janela, telhado, parede escura, grade, sebe, canteiro, escada, sombra, faixa de pedestre, borda grama/calçada, vazio, parede interna ×2, carpete, pilar) | tileset | qualquer mapa externo/simples | 128×64 (16×16) | top-down 3/4 | **OK** (com colisão em 11 tiles) | P1 |
| Transições automáticas (autotile/terreno: grama↔calçada, calçada↔asfalto em cantos) | tileset | mapas | 16×16 | — | **Pendente** | P1 |
| Cantos e variações de fachada/parede (externos e internos), portas em tile | tileset | prédios | 16×16 | — | **Pendente** | P1 |
| Tileset de interiores (corredores, salas, biblioteca, auditório, diretoria, laboratórios, banheiros) | tileset | GDD 1.4 | — | — | **Pendente** | P1 |
| Mapa final da portaria do CNAT (ilustração do local real) | mapa | primeira fase | a definir | — | **Pendente** — o mapa de treino será feito pela equipe; o tileset serve de base. Não foi gerado por IA | P0 |
| Bancada de testes (piso + objetos) | cena | testar mecânicas | 640×368 | usa tileset/props reais | **OK** (`docs/sandbox_preview.png`) | P2 |

### 3.3 Objetos do ambiente (props, origem = base)
| Nome | Onde | Dimensões | Status | Prio |
|---|---|---|---|---|
| guarita | portaria | 40×50 | **OK** (placa "GUARITA") | P0 |
| portao (4 frames: fechado, abrindo×2, aberto) | Gate animado | 256×36 (64×36) | **OK** | P0 |
| mural (quadro de avisos) | examinável | 28×38 | **OK** | P0 |
| lixeira_azul, lixeira_cinza | examináveis | 14×22 | **OK** | P0 |
| banco | examinável (botton) | 36×22 | **OK** | P1 |
| pedra_estranha, terra_vermelha (decalque) | pistas | 24×18 / 30×16 | **OK** | P0 |
| caixote | colisão de teste | 26×28 | **OK** | P2 |
| arvore, palmeira, arbusto | vegetação | 44×64, 52×80, 24×18 | **OK** | P1 |
| poste, bicicletario, cone | rua | 14×52, 40×22, 12×16 | **OK** | P2 |
| balcao_cantina, mesa_cantina | cantina | 64×48, 44×30 | **OK** | P1 |
| placa_ifrn | portaria (texto "IFRN CAMPUS") | 56×34 | **OK** | P1 |
| catraca, cancela | portaria | 26×26, 52×26 | **OK** | P1 |
| carteira, quadro_branco, armario, bebedouro, extintor, vaso_planta | salas/corredores | vários | **OK** | P2 |
| fita_zebrada (tileável) | RestrictedZone | 32×8 | **OK** | P1 |
| porta_sala, relogio | interiores | 28×46, 16×16 | **Reservado** (aguardam mapas internos) | P2 |
| Poltronas/palco do auditório, estantes da biblioteca, mesas de reunião, computadores/laboratório, carros, bandeiras, ponto de ônibus | cenários do GDD | — | **Pendente** | P1–P3 |

### 3.4 Itens e investigação
| Nome | Onde | Dim. | Status | Prio |
|---|---|---|---|---|
| rosquinha, caderno_de_anotacoes, botton_verde, cracha_temporario, papel_rasgado, amostra_pedra | inventário, loja, inspeção | 16×16 | **OK** | P0 |
| tampinha | HUD, loja, avisos | 16×16 | **OK** | P0 |
| lanterna, celular_camera, chave_de_sala, ferramenta_manutencao | power-ups do GDD 9.2 | 16×16 | **Reservado** (sem item no `items.json` ainda) | P2 |
| clue_objeto/pessoa/local/acontecimento/anotacao | quadro de pistas | 16×16 | **OK** | P0 |
| clue_deducao | quadro de pistas | 16×16 | **Reservado** | P3 |
| Ícones de presentes e itens futuros | inventário | 16×16 | **Pendente** (depende de conteúdo) | P2 |
| Ilustração ampliada de item para inspeção (frente/verso, zoom) | tela de inspeção | ~64×64 | **Pendente** | P2 |
| Quadro de cortiça com pinos e fios coloridos (arte do quadro livre) | quadro de pistas | ~320×200 | **Pendente** (hoje é lista) | P1 |
| Fotos/documentos/câmeras de segurança dos minigames | minigames | — | **Pendente** | P2 |

### 3.5 Interface e menus
| Nome | Onde | Dim. | Status | Prio |
|---|---|---|---|---|
| panel_dark, panel_dialog, panel_inset, inset_focus | painéis, diálogo, listas, campos | 24² / 32² / 16² (9-slice) | **OK** | P0 |
| button ×5 (normal, hover, pressed, disabled, foco) | todos os botões | 16² (9-slice) | **OK** | P0 |
| tab ×3, slot ×3, list_selected, scroll ×3 | abas, inventário, listas, rolagem | vários | **OK** | P0 |
| dvd_theme.tres | tema global do projeto | — | **OK** | P0 |
| dvd_pixel.fnt/png (fonte, 122 glifos) | todo o texto | 256×128 atlas | **OK** | P0 |
| heart ×4 (cheio, meio, vazio, partido) | afinidade (diálogo, perfil) | 9×8 | **OK** | P0 |
| ícones HUD: relógio, sol, pôr do sol, lua, olho, missão, estrela, mochila | HUD, listas, abas | 12×12 | **OK** | P0 |
| check_on/off, arrow | missões, botão continuar | 8×8 | **OK** | P1 |
| keycaps E, ESC, I, J, C, P, X, WASD | prompts e atalhos | 15×15 (ESC/WASD largos) | **OK** | P1 |
| toast ×11 (clue, item, coin, quest, warn, affinity, deduction, event, hint, rep, info) | avisos | 10×10 | **OK** | P1 |
| logo_dvd | menu principal | 116×78 | **OK** | P0 |
| menu_bg (campus ao entardecer, auditório com brilho verde) | menu principal | 640×360 | **OK** | P0 |
| icon.png (ícone do app), cursor.png | janela / mouse | 64² / 16² | **OK** | P2 |
| Mapa/minimapa (moldura, marcadores, ícones de andar, jogador) | HUD/tela de mapa | — | **Pendente** (depende do mapa) | P1 |
| Telas de Configurações e Extras, calendário, tela de perfil com foto 3×4, conquistas | menus do GDD 15 | — | **Pendente** (telas ainda não existem) | P2 |
| Tela de título secundária (carregando, créditos, game over/fim de capítulo) | fluxo | 640×360 | **Pendente** | P3 |

### 3.6 Efeitos visuais e animações
| Nome | Onde | Dim. | Status | Prio |
|---|---|---|---|---|
| ind_talk, ind_look, ind_alert, ind_lock (4 frames) | sinais do GDD 7.1 sobre NPC/objeto/portão | 64×16 | **OK** (`ind_alert` ainda sem uso: aguardará missões ativas em NPC — **Reservado** no código) | P0 |
| fx_sparkle (4 frames) | brilho em objeto investigável | 64×16 | **OK** | P1 |
| fx_dust (3 frames) | passos | 24×8 | **OK** | P2 |
| fx_burst (4 frames) | coleta de item/pista/tampinhas | 96×24 | **OK** | P2 |
| Tint dia/noite (`CanvasModulate`) | mundo | código | **OK** | P1 |
| Coração flutuante (afinidade ±) | diálogo | código + hearts | **OK** | P2 |
| Animação do portão | Gate | 4 frames | **OK** | P1 |
| Chuva, neblina, máscara de luz de lanterna, sombras dinâmicas | clima/exploração | — | **Pendente** | P3 |
| Transições de tela (fade, iris) | cenas | — | **Pendente** | P3 |

## 4. Estado final e honestidade
**Concluído:** todo o necessário para jogar a bancada de mecânicas com visual consistente — personagens, facesets, tileset, props, itens, UI completa, fonte, efeitos, menu ilustrado. Integrado e verificado: 100 % das imagens são carregadas pelo jogo, exceto as marcadas **Reservado** (`python3 tools/audit_assets.py`); o teste `tests/smoke_test.tscn` confere existência de sprites/faces/props/fx e cobertura de caracteres da fonte; telas conferidas com render real (`docs/screens/`).

**A parte artística NÃO está completa.** Principais pendências com impacto real:
1. **Mapa/ilustração final da portaria do CNAT** e tilesets de **interiores** (auditório, biblioteca, diretoria, laboratórios) — P0/P1.
2. **Elenco restante** (vilão, seguranças, professores, funcionários) — depende de fichas que ainda não existem.
3. **Quadro de pistas visual** (cortiça, pinos, fios) e **mapa/minimapa** — hoje funcionais, mas em formato de lista/inexistentes.
4. **Animações**: NPCs andando, ações do jogador, expressões extras.
5. **Arte dos demais minigames** (documentos rasgados, senha, fios...), telas de Configurações/Extras/calendário/conquistas. (O minigame de atletismo já tem arte própria, veja a seção 6.)
6. A arte atual é de qualidade "base de produção" gerada por código: boa para o jogo funcionar e para guiar um artista, que pode substituir os PNG mantendo nome e tamanho.

## 5. Como regenerar / integrar
`GODOT=/caminho/godot sh tools/build_all.sh` (gera PNGs → importa → monta tileset e tema → recria a bancada → audita → roda os testes).
Prévias: `docs/assets_preview.png` (todos os assets), `docs/sandbox_preview.png` (bancada montada), `docs/screens/*.png` (telas reais do jogo).

## 6. Minigame de atletismo (concluído nesta etapa)
Todos gerados por `tools/art/athletics.py` e usados no jogo (auditoria: 0 órfãos).

| Arte | Categoria | Onde é usada | Dimensões | Status | Prioridade |
|---|---|---|---|---|---|
| Tileset da pista (`assets/athletics/athletics.png`, 18 tiles) | Tileset | `track_floor.gd` / cena do minigame | 16x16 | OK | Alta |
| Arquibancada com torcida | Objeto | Cena do minigame | 116x60 | OK | Média |
| Placar "ATLETISMO", blocos de largada, barreira, colchão de salto, caixa de areia | Objetos | Cena do minigame | variadas | OK | Média |
| Portal "ATLETISMO" (`assets/props/portal_atletismo.png`) | Objeto + entrada | Mapa principal (`MinigameEntrance`) | 72x72 | OK | Alta |
| Corredor (agachado + 4 frames de corrida) | Sprite | `race_controller.gd` | 5 x 16x24 | OK (só o jogador) | Alta |
| Contagem 3-2-1-VAI e banner CHEGADA! | UI | `race_ui.gd` | grandes | OK | Alta |
| Barras de progresso e velocidade, marcador, cronômetro | UI | `race_ui.gd` | 164x12 / 104x12 / 12x12 | OK | Alta |
| Medalhas ouro/prata/bronze | Ícones | Resultado | 16x16 | OK | Média |
| Tecla ESPAÇO | UI | Dica de toque | 34x15 | OK | Média |

Pendente do minigame: corredores adversários (NPCs), animação de largada elaborada, plateia animada, pódio.
Prévia: `docs/athletics_preview.png` (pista inteira). Telas reais: `docs/screens/a*.png`.

## 7. Introdução / personagem modular (concluído nesta etapa)
Gerados por `tools/art/parts.py` e `tools/art/onboarding.py`; todos usados (auditoria: 0 órfãos).

| Arte | Onde é usada | Status |
|---|---|---|
| Camadas do personagem: 3 corpos, 7 cabelos, 5 roupas (x2 formas) em 3 moldes (andar, corrida, rosto) | `CharacterComposer` → jogador, minigame, diálogos, perfil | OK |
| Catraca com 4 estados (espera, erro A/B, liberado) | `Turnstile` | OK |
| Balcão da portaria, terminal de cadastro, placas, tapetes, porta de vidro | Área de cadastro | OK |
| Sons: acesso negado/liberado, alerta, cadastro ok, clique | Catraca / sequência | OK (procedurais) |
| Interior: reaproveita tiles de piso/parede e props existentes | Área de cadastro | OK |

Pendente: acessórios (óculos, bonés...), mais cabelos/roupas, olhos/expressões do jogador por gênero, sons em formato final.
