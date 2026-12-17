"""Live balance probe. Player damage, enemy fire, drops and node choices all use the game rules. Results vary with the route."""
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
    click("Choice3")
    click("Choice6")
    click("Voyage")
    stats.set_global_time_dilation(world,3.6)
    status["route"]=[]
    start=stats.get_real_time_seconds(world)
    while not p("RunFinished") and p("NavMenu")!=4 and stats.get_real_time_seconds(world)-start<26:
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
    status.update(level=p("Sector"),victory=p("NavMenu")==4,lost=p("RunFinished"),hp=p("Health"),shield=p("Shield"),killed=get(director,"Kills"),seconds=stats.get_time_seconds(world),main=p("MainCount"),wing=p("WingCount"),stones=len(actors("ElementStone")))
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
