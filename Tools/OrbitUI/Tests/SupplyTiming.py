"""Verify both beams, ground items and combat timers across menus and the shop."""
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
    click("Choice2")
    click("Choice5")
    click("Voyage")
    status["paused"]=[]
    for n in (1,2):
        nav(2)
        await wait(lambda:p("CombatReady"))
        player.call_method("GrantSupply",(4,0))
        player.call_method("GrantSupply",(7,0))
        player.call_method("GrantSupply",(2,0))
        if n==1:
            await wait(lambda:any(get(s,"IsWingShot") and abs(get(s,"Damage")-7.5)<.01 for s in shots()))
            await wait(lambda:any(not get(s,"IsWingShot") and abs(get(s,"Damage")-15.)<.01 for s in shots()))
            status["beam"]=[(get(s,"IsWingShot"),round(get(s,"BeamPeriod"),4)) for s in shots()]
            assert any(not wing and abs(interval-1/6/1.35)<.001 for wing,interval in status["beam"])
            assert any(wing and abs(interval-1/4/1.35)<.001 for wing,interval in status["beam"])
        inserted=False
        while not p("RewardPending"):
            if get(director,"PackIndex")==2 and enemies() and not inserted:
                player.call_method("Scatter",(ue.Vector(640.,-372.,0.),2,0))
                inserted=True
            for e in enemies():hurt(e)
            await asyncio.sleep(.025)
        assert inserted and drops() and all(get(it,"Kind")!=0 for it in drops()) and not p("CombatReady")
        pos=drops()[0].get_actor_location()
        click("Choice1")
        await wait(lambda:p("ElementStage")==n)
        click("Rune3" if n==1 else "Rune2")
        click("Balance")
        await wait(lambda:p("NavMenu")==1)
        last=p("EchoLeft")
        await asyncio.sleep(.33)
        assert last==p("EchoLeft") and last>0
        assert drops()[0].get_actor_location()==pos
        status["paused"].append(round(last,2))
    nav([p("Path3"+str(i)) for i in (1,2,3)].index(6)+1)
    assert p("NavMenu")==2
    pause=[p(k) for k in ("TurboLeft","SurgeLeft","EchoLeft")]
    await asyncio.sleep(.65)
    assert pause==[p(k) for k in ("TurboLeft","SurgeLeft","EchoLeft")]
    status["shop"]=True
    nav(7)
    nav(2)
    await wait(lambda:p("CombatReady"))
    await wait(lambda:p("EchoLeft")<pause[2]-.3)
    status["resumed"]=True
    e=enemies()[0]
    e.call_method("OnStrike",(False,20.))
    status["echo_cd"]=round(get(e,"NextMainProc")-stats.get_time_seconds(world),3)
    assert 0<status["echo_cd"]<=.08,status
    player.call_method("TimeSupplies",(11.,))
    e.call_method("OnStrike",(True,20.))
    status["normal_cd"]=round(get(e,"NextWingProc")-stats.get_time_seconds(world),3)
    assert .08<status["normal_cd"]<=.13,status
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
