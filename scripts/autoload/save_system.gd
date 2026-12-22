extends Node
## Salvamento e carregamento em JSON (user://savegame.json). Escrita atômica via arquivo temporário.

const SAVE_PATH := "user://savegame.json"
const TMP_PATH := "user://savegame.tmp"
const VERSION := 1


func has_save() -> bool:
    return FileAccess.file_exists(SAVE_PATH)


func save_game() -> bool:
    var data := {
        "version": VERSION,
        "game": GameState.serialize(),
        "inventory": Inventory.serialize(),
        "relations": Relations.serialize(),
        "clues": Clues.serialize(),
        "quests": Quests.serialize(),
        "clock": Clock.serialize(),
        "profile": PlayerProfile.serialize(),
    }
    var f := FileAccess.open(TMP_PATH, FileAccess.WRITE)
    if f == null:
        push_error("Falha ao abrir arquivo de save: %d" % FileAccess.get_open_error())
        return false
    f.store_string(JSON.stringify(data, "  "))
    f.close()
    var dir := DirAccess.open("user://")
    if dir.file_exists("savegame.json"):
        dir.remove("savegame.json")
    if dir.rename("savegame.tmp", "savegame.json") != OK:
        push_error("Falha ao finalizar o save")
        return false
    EventBus.game_saved.emit()
    return true


func load_game() -> bool:
    if not has_save():
        return false
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
    if not (parsed is Dictionary) or int(parsed.get("version", -1)) != VERSION:
        push_error("Save inválido ou de versão incompatível")
        return false
    GameState.deserialize(parsed["game"])
    Inventory.deserialize(parsed["inventory"])
    Relations.deserialize(parsed["relations"])
    Clues.deserialize(parsed["clues"])
    Quests.deserialize(parsed["quests"])
    Clock.deserialize(parsed["clock"])
    if parsed.has("profile"):
        PlayerProfile.deserialize(parsed["profile"])
    else:
        PlayerProfile.reset()
    Dialogue.reset()
    return true


func delete_save() -> void:
    if has_save():
        DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))
