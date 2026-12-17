"""PIE upgrade path, coin limits, two evolutions, stone pulses and run reset. Set pair to exercise other elements."""
"""Live PIE integration test. Damage injection only shortens waves. Screenshots use 9:16."""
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
async def shot(wait=.22):
    await asyncio.sleep(wait)
    ue.SystemLibrary.execute_console_command(world,"Shot")
    await asyncio.sleep(.12)
try:
    pc=ue.GameplayStatics.get_player_controller(world,0)
    hud=pc.get_hud()
    stats=ue.GameplayStatics
    def actors(bp):
        return list(stats.get_all_actors_of_class(world,ue.load_class(None,"/Game/Blueprints/BP_"+bp+".BP_"+bp+"_C")))
    def shots():return actors("PlayerShot")
    def enemies():return actors("EnemyAircraft")
    def get(o,f):return o.get_editor_property(f)
    def click(n):hud.call_method("ReceiveHitBoxClick",(n,))
    director=actors("WaveDirector")[0]
    status={}
    async def wait(check):
        for _ in range(150):
            if check(): return
            await asyncio.sleep(.025)
        raise AssertionError((get(director,"WaveNumber"),status))
    async def finish_wave(n):
        await wait(lambda:get(director,"WaveNumber")==n)
        for e in enemies():
            stats.apply_damage(e,get(e,"Health")+1.,None,None,None)
        await wait(lambda:get(player,"RewardPending") if n<6 else get(player,"RunFinished"))
        assert not shots() and not actors("EnemyShot")
        assert all(not get(w,"FireEnabled") for w in actors("Wingman"))
        assert get(director,"Kills")==[3,7,12,16,21,24][n-1]
    pair=(2,5)
    await key("Three")
    await key("Six")
    await key("Enter")
    stats.set_global_time_dilation(world,2.6)
    for n in range(1,6):
        await finish_wave(n)
        click("Page3")
        click("Choice3")
        await wait(lambda:get(player,"ElementStage")>0)
        if n<3:
            assert get(player,"ElementStage")==n
            click("Rune"+str(pair[n-1]))
        assert get(player,"ElementStage")==3
        assert get(player,"RunePoints")==4
        money=get(player,"Coins")
        if n==1:
            click("Rune5")
            assert get(player,"Coins")==30 and get(player,"RunePoints")==4
            click("Rune3")
            assert get(player,"RunePoints")==4
        if n in (2,3,4):
            click("Rune5")
            assert get(player,"RunePoints")==5 and get(player,"Coins")==money-50
        if n==3:
            click("Rune1")
            assert get(player,"RunePoints")==5
            click("Rune2")
            assert get(player,"MainEvolved") and get(player,"RunePoints")==4
        if n==5:
            click("Rune5")
            assert get(player,"Coins")==money
            stats.set_global_time_dilation(world,1.0)
        await key("Enter")
        await wait(lambda:not get(player,"RewardPending"))
        assert len(actors("ElementStone"))==((1 if n>=3 else 0)+(1 if n>=5 else 0))
        if n==5:
            assert all(get(player,k)==5 for k in ("MainA","MainB","WingA","WingB"))
            await shot(.32)
    await wait(lambda:get(director,"WaveNumber")==6)
    await wait(lambda:all(get(s,"PulseCount")>=1 for s in actors("ElementStone")))
    status["pulses"]=[(get(s,"Kind"),get(s,"PulseCount")) for s in actors("ElementStone")]
    assert sorted([v[0] for v in status["pulses"]])==sorted(pair)
    await shot(.15)
    await shot(1.02)
    await finish_wave(6)
    status["won"]=get(director,"LevelClear")
    assert status["won"]
    click("Dock")
    await asyncio.sleep(.35)
    world=editor.get_game_world()
    fresh=stats.get_player_pawn(world,0)
    assert not actors("ElementStone")
    assert all(get(fresh,k)==0 for k in ("MainRune","WingRune","Coins","RunePoints","ElementStage"))
    status["reset"]=True
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
