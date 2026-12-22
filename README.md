# DVD — Diretoria vs Diretoria

RPG investigativo 2D top-down (Godot 4.x, GDScript) ambientado no IFRN Campus Natal Central.
Esta branch (`dev-reinicio`) contém **apenas as mecânicas**: não há mapa. O mapa de treino será
feito pela equipe e plugado em `LevelBase` (veja `docs/ARCHITECTURE.md`).

## Abrir
1. Godot 4.x Stable (validado com 4.4.1) → Importar `project.godot` → F5.
2. Na tela inicial: *Novo jogo*. A fase carregada é a **bancada de testes** `scenes/levels/sandbox_mecanicas.tscn`
   (tileset e props reais; serve só para exercitar as mecânicas, não é o mapa do jogo).

## Controles
| Tecla | Ação |
|---|---|
| WASD / setas | mover (8 direções) |
| E | interagir / avançar diálogo |
| X | pular diálogo (mantém efeitos; para nas escolhas) |
| 1–9 | escolher opção de diálogo |
| Esc | pausa |
| ESPAÇO / E | (no atletismo) aperte repetidamente para correr |
| I / J / C / P | inventário / missões / quadro de pistas / perfil |

## Arte
Tudo em `assets/` é pixel art original gerada por código (`tools/generate_assets.py`). Pipeline completo: `GODOT=/caminho/godot sh tools/build_all.sh`.
Plano, auditoria e pendências: `ART_ASSET_PLAN.md`. Prévias: `docs/assets_preview.png`, `docs/sandbox_preview.png`, `docs/ui_screens.png`.
Auditar assets sem uso: `python3 tools/audit_assets.py`.

## Minigame de atletismo
No extremo direito do mapa há o portal **ATLETISMO**: interaja, confirme e corra os 100 m apertando ESPAÇO
repetidamente. O tempo define as tampinhas (2 / 6 / 10). Detalhes em `docs/ATHLETICS_MINIGAME.md`.

## Introdução (cadastro e criação do personagem)
No menu: **"Testar: introdução (cadastro)"**. Tente passar na catraca, converse com o porteiro, cadastre-se na sala à direita e volte à catraca.
Detalhes em `docs/ONBOARDING.md`.

## Testes automáticos
```
godot --headless --path . res://tests/smoke_test.tscn
```
Valida o conteúdo em JSON (referências cruzadas), a existência de toda a arte, a cobertura de caracteres da fonte e ~80 comportamentos (sistemas, diálogos, save/load,
cena de jogo, colisão, interação, portão, loja). Retorna código 0 se tudo passou.

## Documentação
- `docs/ARCHITECTURE.md` — arquitetura e como plugar seu mapa
- `docs/CONTENT_GUIDE.md` — como criar diálogos, itens, pistas, missões
- `docs/DEVELOPMENT_STATUS.md` — o que existe, o que falta (mapeado ao GDD)
- `docs/ROADMAP.md`, `CHANGELOG.md`

Observação de exportação: inclua `*.json` em "Resources > Filters to export non-resource files" no preset de exportação.
