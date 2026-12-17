"""Play the full sector with real auto-fire. First five waves at 2x speed, final encounter at 1x."""
import unreal as ue
level=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor=ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
assert not level.is_in_play_in_editor()
settings=ue.get_default_object(ue.LevelEditorPlaySettings)
orig=[settings.get_editor_property("new_window_"+z) for z in ["width","height"]]
settings.set_editor_property("new_window_width",414)
settings.set_editor_property("new_window_height",734)
await call_tool("EditorToolset.EditorAppToolset.StartPIE",options={"playMode":"PlayMode_InEditorFloating","warmupSeconds":0.45})
world=editor.get_game_world()
player=ue.GameplayStatics.get_player_pawn(world,0)
async def key(name):
    await call_tool("InputToolset.InputToolset.ApplyInput",request={"entries":[{"key":{"keyName":name},"value":{"x":1,"y":0,"z":0}}]})
try:
    pc=ue.GameplayStatics.get_player_controller(world,0)
    hud=pc.get_hud()
    stats=ue.GameplayStatics
    def actors(bp):
        return list(stats.get_all_actors_of_class(world,ue.load_class(None,"/Game/Blueprints/BP_"+bp+".BP_"+bp+"_C")))
    def get(o,f):return o.get_editor_property(f)
    def click(n):hud.call_method("ReceiveHitBoxClick",(n,))
    director=actors("WaveDirector")[0]
    status={}
    async def wait(check):
        for _ in range(150):
            if check(): return
            await asyncio.sleep(.025)
        raise AssertionError((get(director,"WaveNumber"),status))
    await key("Three")
    await key("Six")
    await key("Enter")
    stats.set_global_time_dilation(world,2.0)
    start=stats.get_real_time_seconds(world)
    status["awards"]=[]
    while not get(player,"RunFinished") and stats.get_real_time_seconds(world)-start<27:
        if get(player,"RewardPending") and get(player,"ElementStage")==0:
            n=get(director,"WaveNumber")
            click("Page3" if n==3 else ("Page2" if n in (2,5) else "Page1"))
            click("Choice3")
            await wait(lambda:get(player,"ElementStage")>0)
            if n==1:
                await key("One")
            if n==2: await key("Five")
            if n in (2,3,4,5) and get(player,"Coins")>=50:click("Rune5")
            click("Balance")
            await wait(lambda:not get(player,"RewardPending"))
            status["awards"].append(n)
            if n==5:
                stats.set_global_time_dilation(world,1.)
                await wait(lambda:get(director,"WaveNumber")==6)
                status["boss_start"]=stats.get_time_seconds(world)
                status["boss_hp"]=get(director,"BossMaxHealth")
        if 0<get(director,"BossHealth")<=get(director,"BossMaxHealth")*.5 and "phase2" not in status:
            status["phase2"]=stats.get_time_seconds(world)
        await asyncio.sleep(.035)
    status.update(clear=get(director,"LevelClear"),kills=get(director,"Kills"),stones=[(get(s,"Kind"),get(s,"PulseCount")) for s in actors("ElementStone")],hp=get(player,"Health"),elapsed=stats.get_time_seconds(world))
    assert status["clear"] and status["kills"]==24, status
    assert status["awards"]==[1,2,3,4,5] and status["boss_start"]<status["phase2"]<status["elapsed"],status
    assert sorted(k for k,n in status["stones"] if n>0)==[1,5],status
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
