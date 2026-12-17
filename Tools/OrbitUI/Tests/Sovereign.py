"""PIE milestone checks. Skip to boss waves in a QA slot and use synthetic damage to isolate phase transitions."""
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
    assert p("ArchiveSlot")=="StarRing_PilotQA",p("ArchiveSlot")
    previews=False
    startCount=p("Foe10")
    click("Choice1")
    click("Choice4")
    click("Voyage")
    player.call_method("BeginEndless",())
    async def reach_flagship():
        for _ in range(100):
            if any(get(e,"IsBoss") for e in enemies()):return
            for e in enemies():hurt(e,1.e6)
            await asyncio.sleep(.015)
        raise AssertionError(("No flagship",p("EndlessWave")))
    async def settle():
        await wait(lambda:p("RewardPending"))
        assert p("NavMenu")==6 and p("Inset")==0,(p("NavMenu"),p("Inset"))
        click("Choice1")
    for goal,expected in ((60,10),(70,11),(80,12),(90,13),(100,14),(110,0),(150,9),(200,14)):
        stats.set_global_time_dilation(world,3.0)
        assert p("EndlessWave")<=goal
        for _ in range(goal-p("EndlessWave")):player.call_method("NextSurvival",())
        await wait(lambda:p("CombatReady") and p("EndlessWave")==goal and bool(enemies()))
        await reach_flagship()
        rule=get(director,"BossRule")
        bosses=[e for e in enemies() if get(e,"IsBoss")]
        status[goal]=[rule,len(bosses),len(enemies())]
        assert rule==expected if expected else 15<=rule<=18,status
        assert len(bosses)==(2 if goal==150 else 1),status
        lead=bosses[0]
        if goal==60:
            await wait(lambda:p("Inset")>164)
            player.set_actor_location(ue.Vector(-540.,370.,0.),False,True)
            await asyncio.sleep(.06)
            status["limit"]=player.get_actor_location().y
            assert abs(status["limit"]-225.)<.1,status
            if previews:await shot(.04)
            player.set_actor_location(ue.Vector(-540.,0.,0.),False,True)
        if goal==70:
            seeds=[e for e in enemies() if get(e,"SplitSeed")]
            assert len(seeds)==2,status
            for e in seeds:hurt(e,1.e6)
            assert len(enemies())==5 and not any(get(e,"SplitSeed") for e in enemies()),status
            assert sum(e.get_actor_scale3d().x<.8 for e in enemies())==4
            if previews:await shot(.34)
        if goal in (80,90):
            assert get(lead,"FastCycle")
            if goal==90:
                assert get(lead,"Ward")>0
                await wait(lambda:p("Inset")>164)
                if previews:await shot(.02)
        if goal==100:
            stats.set_global_time_dilation(world,1.25)
            first=get(lead,"Attune")
            hp=get(lead,"BossMaxHealth")
            status["sprite"]=get(lead,"Hull").get_material(0).get_name()
            assert get(lead,"CrownPhase")==1 and status["sprite"]=="M_Sovereign"
            def check_salvo(count):
                prev=len(actors("EnemyShot"))
                lead.call_method("CrownFire",(lead.get_actor_location(),ue.Vector(-1.,0.,0.)))
                new=len(actors("EnemyShot"))-prev
                assert new==count,(count,new)
            if previews:await shot(1.28)
            else:check_salvo(12)
            await wait(lambda:get(lead,"Attune")!=first)
            assert p("Inset")==55
            status["tune"]=[first,get(lead,"Attune")]
            for phase,portion in ((2,.35),(3,.33)):
                hurt(lead,hp*portion)
                await wait(lambda:get(lead,"CrownPhase")==phase)
                assert p("Inset")<(133 if phase==2 else 197),p("Inset")
                assert len(role(1))==phase-1 and len(role(4))==phase-1,(phase,status)
                await wait(lambda:p("Inset")>=(133 if phase==2 else 197))
                status["phase"+str(phase)]=[len(enemies()),p("Inset"),get(lead,"Attune")]
                if previews:await shot(.76)
                else:check_salvo(17 if phase==2 else 21)
            assert get(lead,"FastCycle")
        if goal==110:
            assert get(lead,"HasRepair")== (rule in (16,18))
            assert get(lead,"FastCycle")== (rule==17)
            assert (get(lead,"Ward")>0)==(rule==15)
        stats.set_global_time_dilation(world,4.)
        for _ in range(2):
            for e in enemies():hurt(e,1.e6)
        await settle()
    assert p("RewardsLeft")==0 and p("FlightBosses")==9 and p("Foe10")==startCount+2,status
    status["foes"]=p("Foe10")
    muted=p("Muted")
    await key("M")
    await wait(lambda:muted!=p("Muted"))
    click("Dock")
    await asyncio.sleep(.6)
    world=editor.get_game_world()
    player=stats.get_player_pawn(world,0)
    hud=stats.get_player_controller(world,0).get_hud()
    assert p("FileStatus")==1 and p("Foe10")==startCount+2
    assert p("Muted")!=muted
    click("Audio")
    assert p("Muted")==muted
    if previews:
        click("Log3")
        await shot()
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
