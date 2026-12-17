"""Verify each normal node, including starting a run with a wing-only enchant."""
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
    async def clear():
        for _ in range(150):
            if p("NavMenu")==0 and p("RewardPending"):return
            for enemy in enemies():hurt(enemy,1.e6)
            await asyncio.sleep(.015)
        raise AssertionError((status,p("NavMenu")))
    def offers():return [p(k) for k in ("OfferA","OfferB","OfferC")]
    for node in (2,1,3):
        if node!=2:
            click("Dock")
            await asyncio.sleep(.52)
            world=editor.get_game_world()
            player=stats.get_player_pawn(world,0)
            hud=stats.get_player_controller(world,0).get_hud()
            director=actors("WaveDirector")[0]
        click("Choice2")
        click("Choice6")
        click("Voyage")
        stats.set_global_time_dilation(world,5.)
        nav(1+[p("Path1"+str(i)) for i in (1,2,3)].index(node))
        await clear()
        status[node]=[p("UpgradePage"),offers()]
        assert p("UpgradePage")==node and p("RewardsLeft")==1
        assert offers()=={1:[1,2,3],2:[4,5,6],3:[19,24,23]}[node],status
        for action in ("Page1","Page2","Page3"):click(action)
        await key("Q")
        assert p("UpgradePage")==node
        await key("E")
        assert [p("UpgradePage"),offers()]==status[node]
        if previews:await shot()
        click("Choice"+str(node))
        await wait(lambda:p("ElementStage") in (1,2))
        assert (p("MainPower"),p("WingRate"))==(int(node==1),int(node==2))
        assert p("ElementStage")== (2 if node==2 else 1)
        assert p("RunePoints")== (3 if node==3 else 1)
        click("Rune3")
        if node!=3:
            click("Rune1" if node==2 else "Rune4")
            assert p("ElementStage")==3 and p("RunePoints")==1
            if previews and node==2:await shot()
        click("Balance")
        await wait(lambda:p("NavMenu")==1)
        assert p("Weapon")==2 and p("WingWeapon")==3
        if node==2:assert p("WingA")==1 and p("MainA")==0 and p("MainRune")==0
        if node==1:assert p("MainA")==1 and p("WingA")==0 and p("WingRune")==0
        status[node].append([p(k) for k in ("MainRune","WingRune","MainA","MainB","WingA","WingB")])
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
