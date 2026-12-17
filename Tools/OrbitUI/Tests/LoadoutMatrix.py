"""PIE smoke test. Run through UE's PythonScriptingTools.execute_python, with the project map open."""
import unreal as ue

level=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor=ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
stats=ue.GameplayStatics
def live(bp):
    return list(stats.get_all_actors_of_class(world,ue.load_class(None,f"/Game/Blueprints/BP_{bp}.BP_{bp}_C")))
def get(a,k):
    return a.get_editor_property(k)
async def key(k):
    await call_tool("InputToolset.InputToolset.ApplyInput",
                    request={"entries":[{"key":{"keyName":k},"value":{"x":1,"y":0,"z":0}}]})
async def ready(check):
    for _ in range(70):
        if check():
            return
        await asyncio.sleep(.02)
    raise AssertionError((primary,wing,"timed out",results))
assert not level.is_in_play_in_editor()
await call_tool("EditorToolset.EditorAppToolset.StartPIE",
                options={"playMode":"PlayMode_InEditorFloating","warmupSeconds":.35})
results=[]
try:
    for primary in (1,2,3):
        for wing in (1,2,3):
            world=editor.get_game_world()
            p=stats.get_player_pawn(world,0)
            hud=stats.get_player_controller(world,0).get_hud()
            assert not get(p,"InBattle") and not live("Wingman")
            assert (get(p,"Weapon"),get(p,"WingWeapon"))==(1,1)
            for idx in (primary,wing+3):
                hud.call_method("ReceiveHitBoxClick",("Choice"+str(idx),))
            assert (get(p,"Weapon"),get(p,"WingWeapon"))==(primary,wing)
            hud.call_method("ReceiveHitBoxClick",("Deploy",))
            await ready(lambda:len(live("PlayerShot"))>=3)
            all_shots=live("PlayerShot")
            mains=[s for s in all_shots if not get(s,"IsWingShot")]
            wings=[s for s in all_shots if get(s,"IsWingShot")]
            assert len(live("Wingman"))==2 and mains and wings
            assert len(set(s.get_owner().get_name() for s in wings))==2
            for s in mains:
                assert get(s,"ShotType")==primary and get(s,"Damage")==[15,10,60][primary-1]
            for s in wings:
                assert get(s,"ShotType")==[1,2,4][wing-1]
                assert abs(get(s,"Damage")-[5/3,5,20][wing-1])<.0001
            if wing==1:
                assert set(round(s.get_actor_rotation().yaw) for s in wings)=={-7,0,7}
            await key("One" if primary!=1 else "Two")
            await key("Six" if wing!=3 else "Five")
            assert (get(p,"Weapon"),get(p,"WingWeapon"))==(primary,wing)
            results.append((primary,wing))
            if len(results)!=9:
                try:
                    await key("R")
                except Exception as exc:
                    if "world was destroyed" not in str(exc):
                        raise
                await ready(lambda:editor.get_game_world() and stats.get_player_pawn(editor.get_game_world(),0)
                            and not get(stats.get_player_pawn(editor.get_game_world(),0),"InBattle"))
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
{"locked_and_firing":results}
