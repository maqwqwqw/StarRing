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
    async def upgrade(n,page,index):
        click("Page"+str(page))
        assert get(player,"UpgradePage")==page
        click("Choice"+str(index))
        await wait(lambda:get(player,"ElementStage")>0)
        if n==1: click("Rune3")
        if n==2: click("Rune4")
        assert get(player,"ElementStage")==3
        click("Balance")
        await wait(lambda:not get(player,"RewardPending"))
        await wait(lambda:get(director,"WaveNumber")==n+1)
    def has(aux,damage):
        return any(get(s,"IsWingShot")==aux and abs(get(s,"Damage")-damage)<.001 for s in shots())
    await key("Two")
    await key("Six")
    await shot()
    await key("Enter")
    await wait(lambda:any(get(s,"IsWingShot") and get(s,"TargetActor") for s in shots()))
    status["guided"]=True
    await shot(.1)
    await finish_wave(1)
    await upgrade(1,1,1)
    await wait(lambda:has(False,11))
    assert get(player,"WingPower")==0
    await finish_wave(2)
    await upgrade(2,2,1)
    await wait(lambda:has(True,22))
    assert get(player,"MainPower")==1
    status["power"]=[get(player,"MainPower"),get(player,"WingPower")]
    await finish_wave(3)
    await upgrade(3,1,2)
    await wait(lambda:any(not get(s,"IsWingShot") and abs(get(s,"BeamPeriod")-1/6/1.08)<.001 for s in shots()))
    await finish_wave(4)
    click("Page1")
    await shot(.39)
    await upgrade(4,1,3)
    await wait(lambda:len(set(get(s,"BeamOffset") for s in shots() if not get(s,"IsWingShot")))==2)
    await shot(.43)
    await finish_wave(5)
    await upgrade(5,3,1)
    assert 7.7<get(player,"BurstUntil")-stats.get_time_seconds(world)<=8.01
    await wait(lambda:has(False,16.5))
    await wait(lambda:has(True,33))
    status["burst"]=[16.5,33]
    boss=next(e for e in enemies() if get(e,"IsBoss"))
    assert get(boss,"Health")>0
    half=get(director,"BossMaxHealth")*.5
    assert half==get(boss,"BossMaxHealth")*.5 and half>0
    if get(boss,"Health")>half-5:stats.apply_damage(boss,get(boss,"Health")-half+5,None,None,None)
    await wait(lambda:0<get(director,"BossHealth")<=half)
    await shot(.76)
    await finish_wave(6)
    await shot(.47)
    status["complete"]=get(director,"LevelClear")
    status["kills"]=get(director,"Kills")
    assert status["complete"]
    click("Dock")
    await asyncio.sleep(.42)
    world=editor.get_game_world()
    new=stats.get_player_pawn(world,0)
    assert not get(new,"InBattle")
    assert all(get(new,k)==0 for k in ("MainPower","MainRate","MainCount","WingPower","WingRate","WingCount","BurstUntil"))
    status["fresh"]=True
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
