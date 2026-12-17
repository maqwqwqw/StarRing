"""Drive enemy motion in PIE to check lock loss, evasion, portal volleys and warning cleanup."""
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
    click("Voyage")
    nav(2)
    await wait(lambda:len(enemies())==3)
    director.set_actor_tick_enabled(False)
    player.set_actor_tick_enabled(False)
    director.call_method("HaltFire",())
    for e in enemies():e.set_actor_tick_enabled(False)
    tank,shade,dart=enemies()
    assert get(tank,"Tactic")==1 and get(tank,"Health")>get(shade,"Health")
    shade.call_method("AssignRole",(2,))
    dart.call_method("AssignRole",(3,))
    tank.set_actor_location(ue.Vector(380.,-320.,0.),False,True)
    shade.set_actor_location(ue.Vector(220.,0.,0.),False,True)
    dart.set_actor_location(ue.Vector(340.,310.,0.),False,True)
    player.call_method("FireOnce",())
    m=shots()[0]
    m.set_actor_location(ue.Vector(100.,0.,0.),False,True)
    m.set_actor_tick_enabled(False)
    m.call_method("Guide",(m.get_actor_location(),))
    assert get(m,"TargetActor")==shade
    shade.call_method("MoveAndFire",(.71,))
    assert get(shade,"Cloaked")
    m.call_method("Guide",(m.get_actor_location(),))
    assert get(m,"TargetActor")!=shade
    status["cloak"]=True
    shade.call_method("MoveAndFire",(1.45,))
    assert not get(shade,"Cloaked")
    director.call_method("HaltFire",())
    dart.call_method("MoveAndFire",(.8,))
    assert get(dart,"PhaseStep")==1 and len(cues())==1
    saved=player.get_actor_location()
    player.set_actor_location(ue.Vector(saved.x,340.,0.),False,True)
    dart.call_method("MoveAndFire",(1.,))
    dart.call_method("ReceiveTick",(1.3,))
    assert p("Shield")==35
    await wait(lambda:not role(3))
    assert not cues() and p("MissedComets")==1 and p("Coins")==0,(len(cues()),p("MissedComets"),p("Coins"))
    status["dodged"]=True
    shade.call_method("AssignRole",(4,))
    shade.call_method("MoveAndFire",(1.15,))
    assert get(shade,"PhaseStep")==1 and len(cues())==1
    before=shade.get_actor_location()
    director.call_method("HaltFire",())
    shade.call_method("MoveAndFire",(1.,))
    after=shade.get_actor_location()
    status["warp"]=[before.y,after.y,len(actors("EnemyShot"))]
    assert not cues() and abs(before.y-after.y)>150 and len(actors("EnemyShot"))==5
    tank.call_method("AssignRole",(3,))
    tank.call_method("MoveAndFire",(1.,))
    assert len(cues())==1
    hurt(tank)
    assert not cues()
    status["intercepted"]=True
    director.call_method("HaltFire",())
    shade.call_method("AssignRole",(3,))
    shade.call_method("MoveAndFire",(1.,))
    assert len(cues())==1
    shade.call_method("MoveAndFire",(1.1,))
    shade.call_method("ReceiveTick",(1.3,))
    assert not cues() and p("Shield")==19 and p("Health")==100
    status["impact"]=35-p("Shield")
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
