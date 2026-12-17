"""Spawn field loot in PIE and verify pickup, magnetic sweep, clearing and expiration."""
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
    def p(k):return get(player,k)
    def drops():return actors("FieldPickup")
    def cues():return actors("FieldCue")
    def nav(k):click("Lane"+str(k))
    def role(n):return [e for e in enemies() if get(e,"Tactic")==n]
    def hurt(e,n=50000.):stats.apply_damage(e,n,None,None,None)
    click("Choice3")
    click("Choice6")
    click("Voyage")
    nav(2)
    await wait(lambda:len(enemies())>0)
    assert role(1) and p("CombatReady")
    director.set_actor_tick_enabled(False)
    player.set_actor_tick_enabled(False)
    for e in enemies():e.set_actor_tick_enabled(False)
    director.call_method("HaltFire",())
    def throw(k,pt,amount=0):player.call_method("Scatter",(pt,k,amount))
    def here(k):throw(k,player.get_actor_location())
    def cargo():return [get(i,"Kind") for i in drops()]
    hurt(enemies()[1])
    assert sorted(cargo())==[0,4]
    await wait(lambda:p("Coins")==10)
    await wait(lambda:p("TurboLeft")>0)
    status["turbo"]=[p("TurboLeft"),p("Coins"),p("SupplyCount")]
    hurt(player,70.)
    assert p("Health")==65 and p("Shield")==0
    here(1)
    here(3)
    await wait(lambda:p("SupplyCount")==3)
    status["repair"]=[p("Health"),p("Shield")]
    assert p("Health")==90 and p("Shield")==20
    for i,k in enumerate([2,4,7,0,5]): throw(k,ue.Vector(270.,-380.+i*190.,0.),17 if k==0 else 0)
    here(5)
    await wait(lambda:not drops())
    status["sweep"]=[p(k) for k in ("Coins","SupplyCount","SurgeLeft","TurboLeft","EchoLeft","Sweeping")]
    assert status["sweep"]==[27,8,8,10,10,False],status
    for i in range(5):
        enemies()[0].call_method("FireHostileBolt",(ue.Vector(140.,0.,0.),ue.Vector(-1.,0.,0.)))
    assert len(actors("EnemyShot"))>=5
    here(6)
    await wait(lambda:p("SupplyCount")==9)
    assert not actors("EnemyShot")
    status["clear"]=True
    player.call_method("FireOnce",())
    assert any(get(s,"Damage")==90 for s in shots())
    player.call_method("TimeSupplies",(8.1,))
    assert p("SurgeLeft")==0 and 1.89<p("EchoLeft")<1.91
    player.call_method("TimeSupplies",(2.0,))
    assert p("TurboLeft")==0 and p("EchoLeft")==0
    status["expired"]=True
    player.call_method("FireOnce",())
    assert any(get(s,"Damage")==60 for s in shots())
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
