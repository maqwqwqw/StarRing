"""PIE checks for the five endless guardian encounters. Isolate healing and enchant cooldowns from other actors."""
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
    click("Choice1")
    click("Choice4")
    click("Voyage")
    stats.set_global_time_dilation(world,5.)
    for step in (1,2):
        row=[p("Path"+str(step)+str(i)) for i in (1,2,3)]
        if step==1:lane=2
        else:lane=row.index(3)+1
        nav(lane)
        for _ in range(150):
            if p("NavMenu")==0 and p("RewardPending"):break
            for e in enemies():hurt(e)
            await asyncio.sleep(.018)
        click("Choice3")
        await wait(lambda:p("ElementStage") in (1,2))
        click("Rune1" if p("ElementStage")==1 else "Rune5")
        click("Balance")
        await wait(lambda:p("NavMenu")==1)
    assert p("MainRune")==1 and p("WingRune")==5
    player.call_method("BeginEndless",())
    async def reach_flagship():
        for _ in range(100):
            if any(get(e,"IsBoss") for e in enemies()):return
            for e in enemies():hurt(e,1.e6)
            await asyncio.sleep(.015)
        raise AssertionError(("No flagship",p("EndlessWave")))
    async def clear_wave(w):
        await wait(lambda:p("EndlessWave")==w and p("CombatReady") and len(enemies())>0)
        if w%10==0:
            await reach_flagship()
            bosses=[e for e in enemies() if get(e,"IsBoss")]
            rule=get(director,"BossRule")
            status[w]=[rule,len(bosses),get(director,"BossMaxHealth")]
            assert len(bosses)==(2 if w==50 else 1),status
            lead=bosses[0]
            if w==10:
                assert rule==1
                shots0=len(actors("EnemyShot"))
                lead.call_method("Storm",(lead.get_actor_location(),ue.Vector(-1.,0.,0.),False))
                assert len(actors("EnemyShot"))-shots0==8
            if w==20:
                assert rule==2 and get(lead,"Ward")>100
                hp=get(lead,"Health")
                ward=get(lead,"Ward")
                hurt(lead,80.)
                assert get(lead,"Health")==hp and abs(ward-get(lead,"Ward")-80.)<.1
                hurt(lead,ward-30.)
                assert get(lead,"Ward")==0 and abs(get(lead,"Health")-hp+50.)<.1
            if w==30:
                assert rule==3 and get(lead,"RegainAt")>stats.get_time_seconds(world)
                hurt(lead,1100.)
            if w==40:assert rule in (4,8)
            if w in (30,40):
                stopped=[player]+actors("ElementStone")
                for item in stopped:item.set_actor_tick_enabled(False)
                director.call_method("HaltFire",())
                if w==30:
                    # Let projectiles already queued for the damage tick and any burning expire.
                    expiry=get(lead,"RegainAt")
                    await wait(lambda:get(lead,"RegainAt")>expiry)
                    at=get(lead,"RegainAt")
                    initial=get(lead,"Health")
                    await wait(lambda:get(lead,"RegainAt")>at)
                    status["recovered"]=get(lead,"Health")-initial
                    assert abs(status["recovered"]-.03*get(lead,"BossMaxHealth"))<.5,status
                if w==40:
                    wing=rule==8
                    k="NextWingProc" if wing else "NextMainProc"
                    await wait(lambda:stats.get_time_seconds(world)>=get(lead,k))
                    lead.call_method("OnStrike",(wing,20.))
                    status["resist"]=get(lead,k)-stats.get_time_seconds(world)
                    assert abs(status["resist"]-(.24 if p("EchoLeft")>0 else .39))<.01,status
                for item in stopped:item.set_actor_tick_enabled(True)
            if w==50:
                assert rule==9 and sorted(get(e,"FleetTier") for e in bosses)==[2,3]
                assert abs(get(director,"BossMaxHealth")-sum(get(e,"BossMaxHealth") for e in bosses))<.1
            if previews:
                stats.set_global_time_dilation(world,1.)
                await shot(.63)
            if w==50:
                hurt(lead)
                assert get(bosses[1],"TwinRage")
                if previews:await shot(.24)
            stats.set_global_time_dilation(world,5.)
        for _ in range(100):
            if p("RewardPending"):break
            for e in enemies():hurt(e)
            await asyncio.sleep(.015)
        assert p("NavMenu")==6 and not shots() and not actors("EnemyShot")
        trio=[p(k) for k in ("OfferA","OfferB","OfferC")]
        click("Choice"+str(next((i+1 for i,n in enumerate(trio) if n<7 or n>=17),1)))
    for w in range(1,51):
        await clear_wave(w)
    await wait(lambda:p("EndlessWave")==51)
    assert p("FlightBosses")==6 and p("EndlessKills")==1476
    status["victories"]=[p("FlightBosses"),p("EndlessKills")]
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
