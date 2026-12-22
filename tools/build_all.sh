#!/bin/sh
# Pipeline completo de arte. Uso: GODOT=/caminho/godot sh tools/build_all.sh
set -e
GODOT=${GODOT:-godot}
python3 tools/generate_assets.py
$GODOT --headless --path . --import
$GODOT --headless --path . --script res://tools/build_tileset.gd
$GODOT --headless --path . --script res://tools/build_theme.gd
$GODOT --headless --path . --script res://tools/build_tileset.gd -- athletics
python3 tools/build_athletics.py
python3 tools/build_onboarding.py
python3 tools/art/portaria_exterior.py
python3 tools/build_portaria.py
python3 tools/build_sandbox.py
$GODOT --headless --path . --import
python3 tools/audit_assets.py || true
$GODOT --headless --path . res://tests/smoke_test.tscn
