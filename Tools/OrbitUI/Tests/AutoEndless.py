"""Natural 3-sector and endless route. Only use player inputs and time dilation. Results vary with layout."""
import unreal as ue
level=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor=ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
assert not level.is_in_play_in_editor()
assert "-StarRingTestProfile" in ue.SystemLibrary.get_command_line(), "Use the dedicated test profile for this run."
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
    def get(o,f):return o.get_editor_property(f)
    def click(n):hud.call_method("ReceiveHitBoxClick",(n,))
    director=actors("WaveDirector")[0]
    status={}
    def p(k):return get(player,k)
    def nav(k):click("Lane"+str(k))
    before=p("AllKills")
    crowns=p("Foe10")
    click("Choice3")
    click("Choice6")
    click("Voyage")
    stats.set_global_time_dilation(world,5.)
    status["route"]=[]
    status["draft"]={}
    status["bossTimes"]={}
    previews=False
    snapshots=set()
    async def snapshot(which):
        if previews and which not in snapshots:
            snapshots.add(which)
            ue.SystemLibrary.execute_console_command(world,"Shot")
            await asyncio.sleep(.065)
    start=stats.get_real_time_seconds(world)
    while not p("RunFinished") and p("EndlessWave")<103 and stats.get_real_time_seconds(world)-start<275:
        if p("CombatReady") and p("EndlessWave") and p("EndlessWave")%10==0 and get(director,"BossHealth")>0:
            wave=p("EndlessWave")
            phase=get(director,"SovereignPhase")
            now=stats.get_time_seconds(world)
            data=status["bossTimes"].setdefault(wave,[now,0.,0.,0.,0.])
            elapsed=now-data[0]
            data[1]=round(elapsed,2)
            data[2]=max(data[2],round(p("Inset")))
            if phase>=2 and not data[phase+1]:
                data[phase+1]=round(elapsed,2)
                if previews:ue.SystemLibrary.execute_console_command(world,"Shot")
        if p("CombatReady") and p("EndlessWave") in (101,102):
            flag="Veteran" if p("EndlessWave")==101 else "IsBoss"
            if any(get(o,flag) for o in actors("EnemyAircraft")):
                now=stats.get_time_seconds(world)
                entry=status.setdefault(flag,[now,0.])
                entry[1]=round(now-entry[0],2)
                if entry[1]>.80:await snapshot(("challenge",p("EndlessWave")))
        if p("RewardPending"):
            r=p("RouteRow")
            if p("NavMenu")==1:
                k=2
                if r<6:
                    want=[[2,1,3],[1,2,3],[6,5,3],[3,4],[6,1,2]][r-1]
                    k=next(l for kind in want for l in [2,1,3] if abs(l-p("PrevLane"))<=1 and p("Path"+str(r)+str(l))==kind)
                nav(k)
                status["route"].append((p("Sector"),r,p("NodeType"),int(p("Health"))))
            elif p("NavMenu")==2:
                if p("Health")<100:nav(3)
                if p("Shield")<35:nav(4)
                nav(1)
                nav(2)
                nav(7)
            elif p("NavMenu")==3:nav(7)
            elif p("NavMenu")==4:
                nav(7)
            elif p("NavMenu")==6:
                wave=p("EndlessWave")
                cards=[p(k) for k in ("OfferA","OfferB","OfferC")]
                assert len(set(cards))==3 and p("RewardsLeft")==1
                assert any(card in (1,2,3,4,5,6,21,22) for card in cards)
                if wave%10==0:
                    status["draft"][wave]=[p("EndlessKills"),p("MainForm"),p("WingForm"),p("Nuclei"),p("Health")]
                if wave in (1,5,50,100,101,102):await snapshot(("card",wave))
                if wave==50:assert p("EndlessKills")>=800
                order=([18] if p("Health")<60 else [])+[20,26,6,22,12,13,14,15,16,7,8,9,10,11,5,4,3,21,2,1,17,18,19]
                picked=next(cards.index(card) for card in order if card in cards)
                click("Choice"+str(picked+1))
                assert p("EndlessWave")==wave+1 and p("Weapon")==3 and p("WingWeapon")==3
            elif p("NavMenu")==0:
                if p("ElementStage")==1:click("Rune3")
                elif p("ElementStage")==2:click("Rune1")
                elif p("ElementStage")==3:click("Balance")
                elif p("ElementStage")==0 and p("RewardsLeft")>0:
                    side="Main" if p("UpgradePage")==1 else "Wing"
                    idx=3 if p(side+"Count")<5 else 1
                    if p("UpgradePage")==3:idx=1 if p("MainEvolved") else 3
                    click("Choice"+str(idx))
        await asyncio.sleep(.035)
    status.update(endlessKills=p("EndlessKills"),level=p("Sector"),wave=p("EndlessWave"),rings=p("RingCount"),victory=p("EndlessWave")>=103,lost=p("RunFinished"),hp=p("Health"),shield=p("Shield"),killed=get(director,"Kills"),seconds=stats.get_time_seconds(world),main=p("MainCount"),wing=p("WingCount"),stones=len(actors("ElementStone")))
    if p("EndlessWave")>=103:
        click("Dock")
        await asyncio.sleep(.5)
        world=editor.get_game_world()
        player=stats.get_player_pawn(world,0)
        hud=stats.get_player_controller(world,0).get_hud()
        status["profile"]=[p(k) for k in ("FileStatus","Peak","Best9","BadgeCount","EnemyEntries","StoneEntries","CoreEntries","LastSeconds","LastDamageTotal","LastMainHit","LastWingHit","LastRuneHit","LastKills","AllKills")]
        if previews:
            click("Log5")
            await asyncio.sleep(.18)
            await snapshot("report")
        assert p("FileStatus")==1 and p("Peak")>=103 and p("Best9")>=103
        assert p("Foe10")==crowns+1 and "Veteran" in status and "IsBoss" in status
        assert p("VoyageMedal")==1 and p("LastKills")==status["killed"]
        assert p("AllKills")==before+p("LastKills") and p("LastSeconds")>0
        assert 0<=p("LastDamageTotal")-p("LastMainHit")-p("LastWingHit")-p("LastRuneHit")<=2
        assert not p("MainEvolved") and not p("Nuclei") and p("Coins")==0
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
