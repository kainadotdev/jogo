extends SceneTree
## Gera assets/tilesets/campus.tres a partir de campus.png + campus_tiles.json.
## Uso: godot --headless --path . --script res://tools/build_tileset.gd [-- athletics]


const SETS := {
    "campus": ["res://assets/tilesets/campus_tiles.json", "res://assets/tilesets/campus.png", "res://assets/tilesets/campus.tres"],
    "athletics": ["res://assets/athletics/athletics_tiles.json", "res://assets/athletics/athletics.png", "res://assets/athletics/athletics.tres"],
}


func _init() -> void:
    var args := OS.get_cmdline_user_args()
    var set_name: String = args[0] if args.size() > 0 else "campus"
    var paths: Array = SETS[set_name]
    var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(paths[0]))
    var names: Array = info["names"]
    var solid: Array = info["solid"]
    var cols: int = int(info["columns"])
    var ts := TileSet.new()
    ts.tile_size = Vector2i(16, 16)
    ts.add_physics_layer()
    ts.set_physics_layer_collision_layer(0, 1)  # camada 1 = "mundo"
    ts.set_physics_layer_collision_mask(0, 0)
    ts.add_custom_data_layer()
    ts.set_custom_data_layer_name(0, "name")
    ts.set_custom_data_layer_type(0, TYPE_STRING)
    var src := TileSetAtlasSource.new()
    src.texture = load(paths[1])
    src.texture_region_size = Vector2i(16, 16)
    ts.add_source(src, 0)  # precisa estar no TileSet antes de configurar os dados dos tiles
    for i in names.size():
        var coords := Vector2i(i % cols, i / cols)
        src.create_tile(coords)
        var td: TileData = src.get_tile_data(coords, 0)
        td.set_custom_data("name", names[i])
        if names[i] in solid:
            td.add_collision_polygon(0)
            td.set_collision_polygon_points(0, 0, PackedVector2Array([Vector2(-8, -8), Vector2(8, -8), Vector2(8, 8), Vector2(-8, 8)]))
    var err := ResourceSaver.save(ts, paths[2])
    print("tileset salvo: ", err == OK, " tiles=", names.size(), " solidos=", solid.size())
    quit(0 if err == OK else 1)
