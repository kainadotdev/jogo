#!/usr/bin/env python3
"""Gera scenes/levels/portaria_exterior.tscn: o exterior da portaria (assets/maps/portaria.png, 1504x320) com
colisões, o porteiro na calçada e a entrada pela esquerda ligada à área de cadastro. A arte vem de
tools/art/portaria_exterior.py. Coordenadas em pixels do mapa (origem no canto superior esquerdo)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_W, MAP_H = 1504, 320
SPAWN = (330, 150)
NPC_POS = (570, 150)           # calçada, ao lado da guarita, a caminho da entrada
ENTRY = (672, 110, 92, 26)     # zona de interação "Entrar", na calçada em frente à abertura ESQUERDA (cx, cy, w, h)
ENTRY_RETURN = (672, 116)      # onde o jogador reaparece ao voltar do saguão
AREA = "res://scenes/onboarding/registration_area.tscn"

# (nome, x, y, w, h) retângulos de colisão (canto sup. esq. + tamanho)
SOLIDS = [
    ("MuroEsquerdo", 0, -16, 608, 112),       # museu, grades, muros e guarita (até o bloco azul)
    ("BlocoAzulEsq", 608, -16, 18, 112),
    ("PortaEsq", 626, -16, 94, 112),          # abertura esquerda: só se entra interagindo ("Entrar")
    ("CatracaVisual", 720, -16, 96, 112),     # fundo do saguão visto da rua
    ("BaiaDireita", 816, -16, 160, 112),      # baia direita: só cenário
    ("BlocoAzulDir", 975, -16, 18, 112),
    ("MuroDireito", 992, -16, 512, 112),      # muro com a logo e a copa
    ("MeioFio", 0, 188, MAP_W, 140),          # a rua não é caminhável
    ("LimiteEsq", -16, 0, 16, 360),
    ("LimiteDir", MAP_W, 0, 16, 360),
    ("PlacaAzulEsq", 626, 112, 14, 33),
    ("PlacaAzulDir", 960, 112, 15, 33),
    ("ConeEsq", 591, 152, 7, 6),
    ("ConeDir", 1007, 152, 7, 6),
]


def build():
    shapes, nodes = {}, []

    def shp(w, h):
        shapes.setdefault((w, h), f"rs{len(shapes) + 1}")
        return shapes[(w, h)]

    nodes.append('[node name="Mapa" type="Sprite2D" parent="."]\nz_index = -10\ncentered = false\ntexture = ExtResource("tex")\n')
    nodes.append('[node name="Colisoes" type="StaticBody2D" parent="."]\ncollision_layer = 1\n')
    for n, x, y, w, h in SOLIDS:
        nodes.append(f'[node name="{n}" type="CollisionShape2D" parent="Colisoes"]\nposition = Vector2({x + w / 2}, {y + h / 2})\nshape = SubResource("{shp(w, h)}")\n')
    nodes.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
    nodes.append(f'[node name="Porteiro" type="Area2D" parent="Entities"]\nposition = Vector2({NPC_POS[0]}, {NPC_POS[1]})\nscript = ExtResource("npc")\ncharacter_id = "porteiro"\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/Porteiro"]\nposition = Vector2(0, -8)\nshape = SubResource("{shp(24, 28)}")\n')
    nodes.append(f'[node name="Porteiro_Corpo" type="StaticBody2D" parent="Entities/Porteiro"]\ncollision_layer = 1\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Entities/Porteiro/Porteiro_Corpo"]\nposition = Vector2(0, -3)\nshape = SubResource("{shp(10, 6)}")\n')
    cx, cy, w, h = ENTRY
    nodes.append(f'[node name="EntradaPortaria" type="Area2D" parent="."]\nposition = Vector2({cx}, {cy})\nscript = ExtResource("trans")\ndisplay_name = "Portaria"\ntarget_level = "{AREA}"\n')
    nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="EntradaPortaria"]\nshape = SubResource("{shp(w, h)}")\n')
    nodes.append(f'[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2({SPAWN[0]}, {SPAWN[1]})\n')

    head = f'[gd_scene load_steps={len(shapes) + 4} format=3]\n\n'
    head += '[ext_resource type="Script" path="res://scripts/world/level_base.gd" id="lvl"]\n'
    head += '[ext_resource type="Script" path="res://scripts/world/npc.gd" id="npc"]\n'
    head += '[ext_resource type="Script" path="res://scripts/world/area_entrance.gd" id="trans"]\n'
    head += '[ext_resource type="Texture2D" path="res://assets/maps/portaria.png" id="tex"]\n\n'
    for (w, h), sid in shapes.items():
        head += f'[sub_resource type="RectangleShape2D" id="{sid}"]\nsize = Vector2({w}, {h})\n\n'
    root = ('[node name="PortariaExterior" type="Node2D"]\nscript = ExtResource("lvl")\nlevel_id = "portaria_exterior"\n'
            f'use_camera_limits = true\ncamera_limits = Rect2i(0, 0, {MAP_W}, 360)\n')
    os.makedirs(os.path.join(ROOT, "scenes/levels"), exist_ok=True)
    with open(os.path.join(ROOT, "scenes/levels/portaria_exterior.tscn"), "w") as f:
        f.write(head + root + "\n" + "\n".join(nodes))
    print("exterior da portaria gerado")


if __name__ == "__main__":
    build()
