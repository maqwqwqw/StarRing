"""Check the endless draft and enemy schedule in the dedicated QA slot."""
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
    click("Choice3")
    click("Choice6")
    click("Voyage")
    player.call_method("BeginEndless",())
    stats.set_global_time_dilation(world,8.)
    def cards():return [p(k) for k in ("OfferA","OfferB","OfferC")]
    player.set_actor_tick_enabled(False)
    startKills=p("FlightKills")
    elites=[]
    bosses=[]
    offers=set()
    previous=0
    for wave in range(1,105):
        expected=(7 if wave%2==0 else 4) if wave>100 else (7 if wave%10==0 else 4 if wave%5==0 else 3)
        assert p("NodeType")==expected and p("EndlessWave")==wave,(wave,p("NodeType"))
        for obj in actors("ElementStone")+actors("Wingman"):obj.set_actor_tick_enabled(False)
        await wait(lambda:p("CombatReady") and bool(enemies()))
        before=p("EndlessKills")
        assert get(director,"Reserve")+len(enemies())==max(wave+4,previous+1),(wave,len(enemies()),get(director,"Reserve"))
        eliteCount=0
        bossCount=0
        for step in range(120):
            if not p("CombatReady"):break
            for fighter in enemies():
                if get(fighter,"Veteran"):eliteCount+=1
                if get(fighter,"IsBoss"):bossCount+=1
                hurt(fighter,1000000.)
            await asyncio.sleep(.012)
        assert p("NavMenu")==6 and p("RewardPending") and p("RewardsLeft")==1 and not p("CombatReady"),(wave,p("NavMenu"))
        count=p("EndlessKills")-before
        assert count>=wave+4 and p("FlightKills")==startKills+p("EndlessKills"),(wave,count)
        assert count>previous,(wave,previous,count)
        previous=count
        if eliteCount:elites.append(wave)
        if bossCount:bosses.append(wave)
        assert eliteCount==int(expected==4) and bossCount==(2 if wave==50 else int(expected==7)),(wave,bossCount,eliteCount)
        if wave in (5,10,50,100,101,102,103,104):status[wave]=[count,p("EndlessKills"),p("NodeType")]
        if wave==50:assert p("EndlessKills")>=800
        trio=cards()
        assert len(set(trio))==3 and all(1<=k<=22 or k==26 for k in trio),trio
        assert any(k in (1,2,3,4,5,6,21,22) for k in trio),trio
        offers.update(trio)
        if wave%10==1:
            for action in ("Page2","Lane7","Choice4","Choice5","Choice6","Balance","Rune4"):click(action)
            assert p("NavMenu")==6 and p("EndlessWave")==wave and cards()==trio
        idx=next(trio.index(k) for k in (12,13,14,15,16,7,8,9,10,11,3,6,21,22,2,5,1,4,17,18,19,20,26) if k in trio)
        click("Choice"+str(idx+1))
        click("Choice1")
        assert p("Weapon")==3 and p("WingWeapon")==3 and p("EndlessWave")==wave+1 and p("NavMenu")==5
    status.update(elites=elites,bosses=bosses,cards=sorted(offers),cores=p("Nuclei"),forms=[p("MainForm"),p("WingForm")])
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
