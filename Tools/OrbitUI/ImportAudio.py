"""Import generated WAVs as native SoundWave assets in the UE editor."""
from pathlib import Path
import unreal as ue
source=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))/"ArtSource"/"Audio"
factory=ue.AssetToolsHelpers.get_asset_tools()
assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
clips={}
for wav in source.glob("S_*.wav"):
    target="/Game/Audio/"+wav.stem
    if not assets.does_asset_exist(target) or (source.parents[1]/"Content"/"Audio"/(wav.stem+".uasset")).stat().st_mtime < wav.stat().st_mtime:
        task=ue.AssetImportTask()
        for prop,val in dict(automated=True,save=True,replace_existing=True,filename=wav.as_posix(),destination_path="/Game/Audio").items():
            task.set_editor_property(prop,val)
        factory.import_asset_tasks([task])
    sound=assets.load_asset(target)
    assert isinstance(sound,ue.SoundWave),target
    sound.set_editor_property("looping",False)
    assert assets.save_loaded_asset(sound,False)
    clips[wav.stem]=sound.get_editor_property("duration")
clips
