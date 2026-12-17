"""PIE checks for elemental effects on three targets with two other enemies out of range."""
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
    await key("Enter")
    for wave,rune,branch in ((1,2,1),(2,5,3)):
        await wait(lambda:get(director,"WaveNumber")==wave)
        for target in enemies():
            stats.apply_damage(target,get(target,"Health")+1.,None,None,None)
        await wait(lambda:get(player,"RewardPending"))
        click("Page1")
        click("Choice1")
        await wait(lambda:get(player,"ElementStage")==wave)
        click("Rune"+str(rune))
        for _ in range(3):click("Rune"+str(branch))
        await wait(lambda:not get(player,"RewardPending"))
    # Stop firing during the intermission. Otherwise an in-flight round can
    # ignite a target before the isolated spread test begins.
    player.set_actor_tick_enabled(False)
    director.call_method("HaltFire",())
    await wait(lambda:get(director,"WaveNumber")==3)
    targets=enemies()[:3]
    for e in enemies()[3:]:
        e.set_actor_tick_enabled(False)
        e.set_actor_location(ue.Vector(-450,400,0),False,True)
    for i,e in enumerate(targets):
        e.set_actor_tick_enabled(False)
        e.set_actor_location(ue.Vector(250,-180+i*180,0),False,True)
    director.set_actor_tick_enabled(False)
    def values(key):return [get(e,key) for e in targets]
    def proc(kind,a,b,power=20.):
        targets[0].call_method("Imprint",(kind,a,b,power))
    assert values("BurnPower")==[0,0,0]
    proc(1,5,5)
    status["chain"]=values("DelayedDamage")
    status["mark"]=values("ChainMark")
    status["arcs"]=len(actors("ArcFlash"))
    proc(2,3,2)
    status["burn"]=values("BurnPower")
    stats.apply_damage(player,39.,None,None,None)
    targets[0].call_method("Restore",(12.,.5,0.))
    status["heal"]=[get(player,"Health"),get(player,"Shield")]
    for _ in range(3): proc(4,3,2)
    status["earth"]=[values("ExecuteRank"),values("BountyLevel")]
    before=values("LaneY")
    targets[0].call_method("Vortex",(True,5,5,20.,False))
    status["wind"]=[values("LaneY"),values("DelayedDamage")]
    status["spread"]=values("BurnPower")
    stats.apply_damage(targets[0],900.,None,None,None)
    status["coins"]=get(player,"Coins")
    status["explosion"]=get(targets[1],"DelayedDamage")
    assert [round(n,4) for n in status["chain"]]==[0,14,14] and status["arcs"]==2
    assert status["burn"]==[9,0,0] and status["spread"]==[9,9,9]
    assert status["heal"]==[100,4] and status["earth"]==[[3,0,0],[2,0,0]]
    assert status["wind"][0][1]!=before[1] and status["wind"][1][1]>14
    assert status["coins"]==84 and abs(status["explosion"]-status["wind"][1][1]-14)<.0001
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
