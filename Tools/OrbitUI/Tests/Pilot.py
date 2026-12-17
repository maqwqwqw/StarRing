"""Pilot archive integration in a dedicated test slot."""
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
    before=p("AllKills")
    bosses=p("AllBosses")
    start_livery=p("Livery")
    click("Log4")
    if p("VoyageMedal")==0:
        click("Paint3")
        assert p("Livery")==start_livery and p("SkinHint")==3
    click("Log0")
    click("Choice3")
    click("Choice6")
    click("Deploy")
    stats.set_global_time_dilation(world,4.)
    for n in range(1,7):
        await wait(lambda:get(director,"WaveNumber")==n and bool(enemies()))
        for e in enemies():hurt(e)
        if n==6:break
        await wait(lambda:p("RewardPending"))
        click("Page1")
        click("Choice3")
        await wait(lambda:p("ElementStage")>0)
        if n==1:click("Rune2")
        if n==2:click("Rune3")
        click("Balance")
        await wait(lambda:not p("RewardPending"))
    await wait(lambda:p("RunFinished"))
    stats.set_global_time_dilation(world,1.)
    assert p("DrillMedal")==1 and p("LastKills")==24 and p("LastWave")==6
    assert p("AllKills")==before+24 and p("AllBosses")==bosses+1
    assert p("Book2")>=1 and p("MainEvolved") and p("FileStatus")==1
    if previews:await shot()
    click("Dock")
    await asyncio.sleep(.58)
    world=editor.get_game_world()
    player=stats.get_player_pawn(world,0)
    hud=stats.get_player_controller(world,0).get_hud()
    assert not p("InBattle") and not p("MainEvolved") and not p("MainCount") and not p("Coins")
    assert p("Book2")>=1 and p("DrillMedal")==1 and p("AllKills")==before+24
    click("Log4")
    await key("Two")
    assert p("Livery")==1 and p("FileStatus")==1 and p("Weapon")==1
    if previews:await shot()
    await key("I")
    assert p("ProfilePanel")==0
    if previews:await shot()
    click("Deploy")
    await wait(lambda:len(actors("Wingman"))==2)
    assert p("Weapon")==p("WingWeapon")==1 and p("Health")==100.
    assert "M_PilotDawn" in player.get_editor_property("Hull").get_material(0).get_name()
    if previews:await shot()
    click("Dock")
    await asyncio.sleep(.5)
    world=editor.get_game_world()
    player=stats.get_player_pawn(world,0)
    assert p("Livery")==1 and p("FileStatus")==1 and p("LastWave")==6
    assert p("AllKills")==before+24
    status["saved"]=[p(k) for k in ("Book2","AllKills","DrillMedal","Foe7","Livery","FileStatus","LastWave")]
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
