#!/usr/bin/env python3
"""Auditoria: lista assets PNG que não são referenciados por nenhum script/cena/dado/tema.
Referência = o nome base do arquivo aparece em .gd/.tscn/.tres/.json/project.godot (ou é montado por
convenção: emoções de faceset). Saída: usados / não usados."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESERVED = {"lanterna", "celular_camera", "chave_de_sala", "ferramenta_manutencao", "clue_deducao", "porta_sala",  # itens do GDD 9.2 sem conteúdo ainda
            "porta_sala", "relogio"}  # props de interiores (aguardam mapas internos)
corpus = ""
for base, _, files in os.walk(ROOT):
    if any(x in base for x in (".git", ".godot", "/tools/art")):
        continue
    for f in files:
        if f.endswith((".gd", ".tscn", ".tres", ".json", ".godot")) and not f.endswith("campus_tiles.json"):
            corpus += open(os.path.join(base, f), encoding="utf-8", errors="ignore").read() + "\n"
used, unused, reserved = [], [], []
EMOS = ("feliz", "bravo", "surpreso")
for base, _, files in os.walk(os.path.join(ROOT, "assets")):
    for f in sorted(files):
        if not f.endswith(".png"):
            continue
        name = f[:-4]
        rel = os.path.relpath(os.path.join(base, f), ROOT)
        stem = name
        for e in EMOS:
            if name.endswith("_" + e):
                stem = name[: -len(e) - 1]
        if "/characters/parts/" in rel:   # camadas do personagem: usadas via data/character_parts.json (CharacterComposer)
            used.append(rel)
        elif name in RESERVED:
            reserved.append(rel)
        elif any(name.startswith(p) and re.search(r'"' + re.escape(name[len(p):]) + r'"', corpus) for p in ("key_", "heart_", "clue_", "medal_")):
            used.append(rel)  # montado dinamicamente (Assets.key_icon("e"), Assets.heart("full")...)
        elif re.search(r"(?<![A-Za-z0-9_])" + re.escape(stem) + r"(?![A-Za-z0-9])", corpus) or "campus" == stem:
            used.append(rel)
        else:
            unused.append(rel)
print(f"usados: {len(used)}  reservados (sem conteúdo ainda): {len(reserved)}  NÃO usados: {len(unused)}")
for r in reserved: print("  reservado:", r)
for r in unused: print("  NAO USADO:", r)
sys.exit(1 if unused else 0)
