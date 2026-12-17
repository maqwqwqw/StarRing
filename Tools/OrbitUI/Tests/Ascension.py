"""Apply a fixed card sequence in QA to isolate caps, orbital cores and resonance."""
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
    def p(k):return get(player,k)
    def drops():return actors("FieldPickup")
    def cues():return actors("FieldCue")
    def nav(k):click("Lane"+str(k))
    def role(n):return [e for e in enemies() if get(e,"Tactic")==n]
    def hurt(e,n=50000.):stats.apply_damage(e,n,None,None,None)
    click("Choice1")
    click("Choice4")
    click("Voyage")
    assert p("ArchiveSlot")=="StarRing_PilotQA"
    previews=False
    player.call_method("BeginEndless",())
    for card in [1]*7+[2]*11+[3]*5+[21]*3+[6]*5+[22]*3+list(range(7,17))+[17]:
        player.call_method("ApplyCard",(card,))
    assert p("MainPlus")==2 and p("MainHaste")==5 and p("MainForm")==2 and p("WingForm")==2
    assert p("OrbitCount")==5 and p("Nuclei")==5 and p("CorePower")==1 and p("RingMedal")==1
    assert len(actors("ElementStone"))==5 and all(get(x,"IsCore") for x in actors("ElementStone"))
    offsets=sorted(get(x,"PhaseOffset") for x in actors("ElementStone"))
    assert all(abs(v-i*1.256637)<.001 for i,v in enumerate(offsets))
    await wait(lambda:p("EndlessWave")==1 and not p("RewardPending"))
    assert len(actors("Wingman"))==2
    if previews:await shot(.41)
    await wait(lambda:p("RingCount")>0)
    assert len(actors("ElementPulse"))>=5
    assert all(get(o,"FormationStage")==2 for o in actors("Wingman"))
    player.call_method("FireOnce",())
    assert len({round(s.get_actor_rotation().yaw) for s in shots() if not get(s,"IsWingShot")})>=12
    if not previews:
        if enemies():
            lead=enemies()[0]
            def add_bolt(delta):
                before=set(actors("EnemyShot"))
                lead.call_method("FireHostileBolt",(player.get_actor_location()+delta,ue.Vector(-1.,0.,0.)))
                return next(b for b in actors("EnemyShot") if b not in before)
            close=add_bolt(ue.Vector(250.,0.,0.))
            far=add_bolt(ue.Vector(1100.,0.,0.))
            damage=get(lead,"DelayedDamage")
            player.call_method("Resonate",(0.1,))
            assert p("RingCount")==1 and close in actors("EnemyShot")
            player.call_method("Resonate",(7.,))
            assert close not in actors("EnemyShot") and far in actors("EnemyShot")
            assert get(lead,"DelayedDamage")>damage
            status["cleared_near_kept_far"]=True
    if previews:
        await shot(.035)
        await shot(.62)
    await asyncio.sleep(.35)
    status["result"]=[p("RingCount"),p("MainPlus"),p("MainHaste"),p("WingForm"),len(enemies()),p("Health"),p("Shield")]
    assert p("Shield")>0 and p("RingCount")>=1
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
