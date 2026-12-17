"""Run in PIE with primary 2 or 3 and stage 1 or 2. Force one rocket impact at a known position."""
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
    primary,stage,previews=3,2,False
    click("Choice"+str(primary))
    click("Choice5")
    click("Voyage")
    player.call_method("BeginEndless",())
    assert p("ArchiveSlot")=="StarRing_PilotQA"
    for card in [3]*5+[21]*stage:player.call_method("ApplyCard",(card,))
    assert p("MainCount")==5 and p("MainForm")==stage and p("Weapon")==primary
    await wait(lambda:p("EndlessWave")==1 and not p("RewardPending"))
    def main():return [s for s in shots() if not get(s,"IsWingShot") and get(s,"ShotType")==primary]
    await wait(lambda:len(main())>0)
    if primary==2:
        angles={round(s.get_actor_rotation().yaw) for s in main()}
        assert angles==({-12,0,12} if stage==2 else {0}),angles
        assert max(s.get_actor_scale3d().x for s in main())>7
        status["beam"]=list(angles)
        if previews:await shot(.45)
        await wait(lambda:p("CombatReady") and len(enemies())>0)
        await asyncio.sleep(.25)
        status["foes"]=len(enemies())
    else:
        assert len([s for s in main() if get(s,"SplitReady")])==int(stage==2)
        await wait(lambda:p("CombatReady") and len(enemies())>0)
        missiles=main()
        assert missiles
        focus=next(s for s in missiles if get(s,"SplitReady")) if stage==2 else missiles[0]
        pos=enemies()[0].get_actor_location()
        focus.set_actor_location(pos,False,True)
        def fragments():return [s for s in shots() if get(s,"ShotType")==4 and not get(s,"IsWingShot")]
        if stage==2:
            await wait(lambda:len(fragments())>0)
            assert all(not get(s,"SplitReady") for s in fragments())
            status["fragments"]=len(fragments())
        else:
            await asyncio.sleep(.055)
            assert not fragments()
        if previews:await shot(.01)
    status["mode"]=[primary,stage,p("Weapon"),p("WingWeapon")]
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
