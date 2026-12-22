#!/usr/bin/env python3
"""Gera scenes/levels/portaria_exterior.tscn a partir de tools/art/portaria_exterior_layout.json
(escrito por tools/art/portaria_exterior_L.py) e ajusta o destino de volta em registration_area.tscn.
Mantém o uid da cena e das texturas; idempotente. Rode depois do gerador de arte e de um import do Godot."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(ROOT, "tools/art/portaria_exterior_layout.json")))
W, H = L["size"]


def fmt(v):
    return ("%g" % v)


shape_ids = {}
sub = []


def shape(w, h):
    k = (w, h)
    if k not in shape_ids:
        shape_ids[k] = "rs%d" % len(shape_ids)
        sub.append('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%s, %s)\n' % (shape_ids[k], fmt(w), fmt(h)))
    return shape_ids[k]


tex_files = sorted({v[0] for v in L["sprites"].values()})
tex_id = {f: "pe_%d" % i for i, f in enumerate(tex_files)}

out = ['[gd_scene format=3 uid="uid://8bdp14l4ahnv"]\n',
       '[ext_resource type="Texture2D" uid="uid://dft7ly7huy0dv" path="res://assets/maps/portaria_exterior.png" id="7_6c1cs"]',
       '[ext_resource type="Texture2D" uid="uid://dn0d50v8pwhxo" path="res://assets/maps/ceu.png" id="ceu_tex"]',
       '[ext_resource type="Script" uid="uid://co82gtstr2w8b" path="res://scripts/world/cloud_drift.gd" id="cloud_sc"]',
       '[ext_resource type="Script" uid="uid://b2tisgytrixa1" path="res://scripts/world/level_base.gd" id="lvl"]',
       '[ext_resource type="Texture2D" uid="uid://et6hnfg6uls6" path="res://assets/maps/nuvens.png" id="nuvens_tex"]',
       '[ext_resource type="Script" uid="uid://cxcepd8ek4nj7" path="res://scripts/world/area_transition.gd" id="trans"]']
for f in tex_files:
    out.append('[ext_resource type="Texture2D" path="res://assets/props/%s" id="%s"]' % (f, tex_id[f]))
out.append("")

nodes = ['[node name="PortariaExterior" type="Node2D"]\nscript = ExtResource("lvl")\nlevel_id = "portaria_exterior"\n'
         'use_camera_limits = true\ncamera_limits = Rect2i(0, 0, %d, %d)\n' % (W, H),
         '[node name="Mapa" type="Sprite2D" parent="."]\nz_index = -10\ntexture = ExtResource("7_6c1cs")\ncentered = false\n',
         '[node name="Colisoes" type="StaticBody2D" parent="."]\n']
for name, (cx, cy, w, h) in L["colisoes"].items():
    nodes.append('[node name="%s" type="CollisionShape2D" parent="Colisoes"]\nposition = Vector2(%s, %s)\nshape = SubResource("%s")\n'
                 % (name, fmt(cx), fmt(cy), shape(w, h)))
ex, ey = L["entrada"]
esw, esh = L["entrada_size"]
nodes.append('[node name="EntradaPortaria" type="Area2D" parent="."]\nposition = Vector2(%s, %s)\nscript = ExtResource("trans")\n'
             'target_level = "res://scenes/onboarding/registration_area.tscn"\n' % (fmt(ex), fmt(ey)))
nodes.append('[node name="CollisionShape2D" type="CollisionShape2D" parent="EntradaPortaria"]\nshape = SubResource("%s")\n' % shape(esw, esh))
sx, sy = L["spawn"]
nodes.append('[node name="PlayerSpawn" type="Marker2D" parent="."]\nposition = Vector2(%s, %s)\n' % (fmt(sx), fmt(sy)))
nodes.append('[node name="Ceu" type="Sprite2D" parent="."]\nz_index = -20\ntexture = ExtResource("ceu_tex")\ncentered = false\n')
nodes.append('[node name="Nuvens" type="Node2D" parent="."]\nz_index = -15\nscript = ExtResource("cloud_sc")\ncloud_texture = ExtResource("nuvens_tex")\n')
nodes.append('[node name="Entities" type="Node2D" parent="."]\ny_sort_enabled = true\n')
for name, (f, bx, by, ox, oy, z) in L["sprites"].items():
    t = '[node name="%s" type="Sprite2D" parent="Entities"]\n' % name
    if z:
        t += "z_index = %d\n" % z
    t += 'position = Vector2(%s, %s)\ntexture = ExtResource("%s")\ncentered = false\noffset = Vector2(%s, %s)\n' % (fmt(bx), fmt(by), tex_id[f], fmt(ox), fmt(oy))
    nodes.append(t)

open(os.path.join(ROOT, "scenes/levels/portaria_exterior.tscn"), "w").write("\n".join(out) + "\n".join(sub) + "\n" + "\n".join(nodes))

p = os.path.join(ROOT, "scenes/onboarding/registration_area.tscn")
s = open(p).read()
tx, ty = L["saida_alvo"]
s2 = re.sub(r"(\[node name=\"SaidaPortaria\".*?target_position = )Vector2\([^)]*\)", lambda m: m.group(1) + "Vector2(%s, %s)" % (fmt(tx), fmt(ty)), s, count=1, flags=re.S)
assert s2 != s or ("Vector2(%s, %s)" % (fmt(tx), fmt(ty))) in s
open(p, "w").write(s2)
print("cena ok: %d colisões, %d sprites; saída da portaria interior -> (%s, %s)" % (len(L["colisoes"]), len(L["sprites"]), fmt(tx), fmt(ty)))
