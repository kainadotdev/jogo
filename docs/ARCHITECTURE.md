# Arquitetura

## Princípios
- **Orientado a dados**: conteúdo em `data/*.json`; código só define o vocabulário (condições/efeitos).
- **Sistemas desacoplados** via autoloads + `EventBus` (sinais). UI só escuta e chama os sistemas.
- **Sem arte obrigatória**: visuais são placeholders desenhados por código.

## Autoloads (`scripts/autoload`)
| Nome | Responsabilidade |
|---|---|
| EventBus | sinais globais (toast, tampinhas, pistas, missões...) |
| Data | carrega JSON e `validate()` referências cruzadas |
| GameState | modo (MENU/EXPLORING/DIALOGUE/PAUSED/INSPECT/SHOP), flags, novo jogo |
| Rules | `check(condição)` e `apply(efeito)` — vocabulário único do conteúdo |
| Inventory | itens, categorias, busca, usar/descartar, tampinhas |
| Relations | afinidade por NPC, reputação por grupo, suspeita, presentes e suborno |
| Clues | pistas, anotações, conexões, deduções |
| Quests | missões, objetivos, recompensas, dicas |
| Clock | dia/hora/período (só corre em EXPLORING) |
| StoryEvents | eventos por condição (`data/events.json`) |
| SaveSystem | JSON em `user://savegame.json`, escrita atômica |
| Dialogue | executa diálogos JSON (sem UI) |
| AthleticsManager | minigame de atletismo: entrada, recompensa única, retorno ao mapa (`scripts/systems/`) |

## Mundo (`scripts/world`, `scripts/player`)
`Interactable` (Area2D, contorno branco em foco) → `NPC`, `Examinable`, `Gate`. `RestrictedZone` sobe a suspeita.
Camadas físicas: 1 mundo, 2 jogador, 4 interagíveis.

## Plugar o seu mapa de treino
1. Cena nova com raiz `Node2D` + script `scripts/world/level_base.gd`.
2. Filho `Marker2D` chamado `PlayerSpawn`.
3. Imagem/tiles + `StaticBody2D` (layer 1) para colisões.
4. Instancie NPC/Examinable/Gate (Area2D com o script + `CollisionShape2D`) e preencha `character_id` / `interaction_id`.
5. Em `scenes/game.tscn`, nó `Game`, aponte `level_path` para sua cena. Para limitar a câmera: `use_camera_limits` + `camera_limits`.
Pixel art: viewport 640×360 com stretch `viewport`; filtro nearest já configurado.
