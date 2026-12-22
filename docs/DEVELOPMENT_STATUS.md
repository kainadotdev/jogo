# Estado do desenvolvimento

Validado no **Godot 4.4.1**: importação, `tests/smoke_test.tscn` (headless, todos passam) e capturas de tela reais via `tests/screenshots.tscn` (Xvfb + OpenGL).
**Não testado**: jogar manualmente com teclado/mouse no editor (feeling do movimento), build exportada para Windows, gamepad.

## Implementado e funcionando (sem mapa)
Menu principal (Novo/Continuar/Sair) · jogador 8 direções + câmera (limites opcionais) · colisões · interação com foco (contorno branco) ·
NPCs · diálogos com escolhas condicionais, ramificação, pular e afinidade · presentear e suborno · inventário (categorias, busca, usar, inspecionar, excluir) ·
tampinhas e loja · pistas, anotações, conexões, deduções · missões principal/secundária com checklist, rastreio, recompensas e dicas (caderno) ·
afinidade, reputação por grupo, suspeita (+decaimento diário, zona restrita) · ciclo manhã/tarde/noite com dias · eventos por condição ·
portões com requisito · pausa · salvar/carregar · HUD · perfil/registro de personagens.

## Arte (ver `ART_ASSET_PLAN.md`)
Pipeline reprodutível: `GODOT=/caminho/godot sh tools/build_all.sh` (PNGs → import → tileset e tema → bancada → auditoria → testes).
- **Integrado e verificado com render real** (`docs/screens/`, `docs/ui_screens.png`): sprites animados (andar 4 direções, respiração, sombra, poeira), 6 personagens + facesets com 4 emoções,
  tileset do campus (32 tiles, colisão), 28 props + portão animado, 11 ícones de item/tampinha, ícones de pista, UI 9-slice completa com fonte bitmap própria,
  corações de afinidade, HUD com ícones e teclas, avisos com ícone, balões de interação/brilho de pista/cadeado, efeitos de coleta, luz de manhã/tarde/noite, menu ilustrado.
- **Bancada de testes** (`scenes/levels/sandbox_mecanicas.tscn`): agora usa tileset e props reais com y-sort; continua sendo uma bancada, não o mapa do jogo.
- **Pendências de arte importantes**: mapa final da portaria e tilesets de interiores, elenco restante (vilão, seguranças, professores), quadro de pistas visual (cortiça/fios), mapa/minimapa, NPCs andando, minigames, telas de Configurações/Extras.
- Limitações: arte gerada por código (qualidade de base de produção, substituível por artista mantendo nome/tamanho); sem IA de imagem; sem logotipo oficial do IFRN.

## Pendente em relação ao GDD
Mapa/minimapa (aguarda mapa de treino) · quadro de pistas livre com pinos arrastáveis ·
inspeção com rotação/zoom · minigames · Configurações e Extras no menu · calendário visual · áudio · conquistas · NPCs com rotina (a base existe: `available_periods`) ·
conteúdo narrativo completo (arcos/capítulos — GDD 13 está vazio).

## Decisões provisórias
- Jogador = DIATINF (inferido do título e da pulseira da Sofia); sem nome (usa "Calouro").
- Nomes KN/Maria/Sofia são provisórios nas fichas. Curso da Maria não consta na ficha.
- Porteiro, Tia da Cantina, relação de cada calouro com o mistério, gostos de presentes e valores de afinidade são **inventados** e marcados `provisional`/PROVISÓRIO.
- Viewport 640×360; fonte de UI 12 px (ajustar em `UIKit.FONT_SIZE`).
- Godot 4.4.1 usado na validação; o README antigo citava 4.7.2 — o projeto não usa recursos exclusivos de 4.5+.
