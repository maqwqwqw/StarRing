"""Start with capped main stats in QA and verify spent points and exact card effects."""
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
    click("Choice5")
    click("Voyage")
    stats.set_global_time_dilation(world,5.)
    def deal():return [p(k) for k in ("OfferA","OfferB","OfferC")]
    async def clear():
        for _ in range(150):
            if p("RewardPending") and p("NavMenu") in (0,6):return
            for e in enemies():hurt(e,1.e6)
            await asyncio.sleep(.015)
        raise AssertionError(status)
    for v in (1,2,3):
        for _ in range(5):player.call_method("ApplyCard",(v,))
    nav([p(k) for k in ("Path11","Path12","Path13")].index(1)+1)
    await clear()
    assert deal()==[1,27,28],deal()
    for i in (2,3):
        click("Choice"+str(i))
        await asyncio.sleep(.08)
        assert p("RewardsLeft")==1 and p("RewardChoice")==0 and p("ElementStage")==0
    if previews:await shot()
    click("Choice1")
    await wait(lambda:p("ElementStage")==1)
    assert p("MainPlus")==1 and p("WingPlus")==0
    click("Rune3")
    click("Balance")
    await wait(lambda:p("NavMenu")==1)
    nav(2)
    await clear()
    click("Choice1")
    await wait(lambda:p("ElementStage")>0)
    if p("ElementStage")==2:click("Rune1")
    click("Balance")
    await wait(lambda:p("NavMenu")==1)
    nav([p(k) for k in ("Path31","Path32","Path33")].index(3)+1)
    await clear()
    click("Choice3")
    await wait(lambda:p("ElementStage")>0)
    if p("ElementStage")==2:click("Rune1")
    click("Balance")
    await wait(lambda:p("NavMenu")==1)
    lane=next(i for i in (2,1,3) if abs(p("PrevLane")-i)<=1 and p("Path4"+str(i))==4)
    nav(lane)
    await clear()
    assert p("RewardsLeft")==2 and deal()==[1,27,28]
    if previews:await shot()
    click("Choice1")
    await wait(lambda:p("RewardsLeft")==1)
    assert deal()==[4,5,6],deal()
    if previews:await shot()
    click("Choice2")
    await wait(lambda:p("ElementStage")==3)
    assert p("WingRate")==1
    click("Balance")
    await wait(lambda:p("NavMenu")==1)
    player.call_method("BeginEndless",())
    ma=p("MainA")+p("MainB")
    wa=p("WingA")+p("WingB")
    player.call_method("ApplyCard",(26,))
    assert p("WingA")+p("WingB")==wa+2 and p("MainA")+p("MainB")==ma
    player.call_method("ApplyCard",(20,))
    assert p("MainA")+p("MainB")==ma+2 and p("WingA")+p("WingB")==wa+2
    status["branchTotals"]=[ma+2,wa+2]
    for w in range(1,16):
        await clear()
        cards=deal()
        assert len(set(cards))==3 and not set(cards).intersection({3,23,24,25,27,28}),cards
        assert any(k in (1,2,3,4,5,6,21,22) for k in cards)
        if 2 in cards and previews and "overclock" not in status:
            await shot()
            status["overclock"]=w
        index=next(i for k in (2,5,4,1,21,6,22) if k in cards for i in [cards.index(k)])
        card=cards[index]
        stat={1:"MainPlus",2:"MainHaste",3:"MainCount",4:"WingPower" if p("WingPower")<5 else "WingPlus",5:"WingRate" if p("WingRate")<5 else "WingHaste",6:"WingCount",21:"MainForm",22:"WingForm"}[card]
        prev=p(stat)
        click("Choice"+str(index+1))
        assert p(stat)==prev+1 and p("EndlessWave")==w+1,(stat,prev,w,status)
        status[stat]=p(stat)
    assert (p("Weapon"),p("WingWeapon"))==(1,2)
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
