"""PIE keyboard checks for node-locked upgrade categories and the locked endless draft."""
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
    click("Choice5")
    click("Voyage")
    stats.set_global_time_dilation(world,6.)
    nav(2)
    async def clear():
        for _ in range(120):
            if p("RewardPending") and p("NavMenu")!=5:return
            for ship in enemies():hurt(ship,1.e6)
            await asyncio.sleep(.02)
        raise AssertionError((status,p("NavMenu")))
    await clear()
    node=p("NodeType")
    for page in (1,2,3):
        click("Page"+str(page))
        assert p("UpgradePage")==node
    await key("E")
    assert p("UpgradePage")==node
    click("Choice2")
    await wait(lambda:p("ElementStage") in (1,2))
    click("Rune4")
    click("Balance")
    await wait(lambda:p("NavMenu")==1)
    player.call_method("BeginEndless",())
    await clear()
    def state():return [p(k) for k in ("Weapon","WingWeapon","NavMenu","OfferA","OfferB","OfferC","UpgradePage","RewardsLeft","EndlessWave")]
    status["before"]=state()
    for name in ("Q","E","Enter","Four","Five","Six"):
        await key(name)
        assert state()==status["before"],(name,state(),status)
    await key("Three")
    await wait(lambda:p("EndlessWave")==2)
    assert p("Weapon")==3 and p("WingWeapon")==2 and not p("RewardsLeft")
    status["after"]=state()
    status["realInputs"]=True
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
