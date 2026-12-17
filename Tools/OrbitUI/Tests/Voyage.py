"""PIE integration check. Use damage to fast-forward encounter waves."""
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
    previews=False
    def p(k):return get(player,k)
    def path(n):return [p("Path"+str(n)+str(k)) for k in (1,2,3)]
    def nav(k):click("Lane"+str(k))
    async def fight(boss=False):
        await wait(lambda:not p("RewardPending"))
        viewed=False
        for _ in range(140):
            if p("RewardPending"):return
            if p("RunFinished"): raise AssertionError(("defeat",status))
            if boss and enemies() and not viewed:
                ship=next(e for e in enemies() if get(e,"IsBoss"))
                status["boss"].append([get(ship,"FleetTier"),get(ship,"BossMaxHealth")])
                if previews:
                    stats.set_global_time_dilation(world,1.)
                    await shot(.94)
                    if get(ship,"Health")>get(ship,"BossMaxHealth")*.49:
                        stats.apply_damage(ship,get(ship,"Health")-get(ship,"BossMaxHealth")*.49,None,None,None)
                    await shot(1.04)
                    stats.set_global_time_dilation(world,5.)
                viewed=True
            for e in enemies():stats.apply_damage(e,get(e,"Health")+1.,None,None,None)
            await asyncio.sleep(.024)
        raise AssertionError((status,p("NavMenu"),p("RouteRow")))
    async def reward():
        while p("NavMenu")==0 and p("ElementStage")==0 and p("RewardsLeft")>0:
            rem=p("RewardsLeft")
            if p("Sector")<4:
                node=p("NodeType")
                expected=node if node<=3 else (1 if rem==2 else 2)
                for page in (2,3,1):
                    click("Page"+str(page))
                    assert p("UpgradePage")==expected and p("Weapon")==3 and p("WingWeapon")==3
                if expected<3:assert p("OfferA")==3*expected-2
            click("Choice3" if p("OfferC")!=28 else "Choice1")
            await wait(lambda:p("RewardsLeft")!=rem)
        if p("ElementStage")==1:click("Rune1")
        if p("ElementStage")==2:click("Rune5")
        if p("ElementStage")==3:click("Balance")
        await wait(lambda:p("NavMenu")!=0 or not p("RewardPending"))
    click("Choice3")
    click("Choice6")
    click("Voyage")
    stats.set_global_time_dilation(world,5.)
    status["boss"]=[]
    status["events"]=[]
    for tier in (1,2,3):
        assert p("Sector")==tier and p("RouteRow")==1
        assert 6 in path(3) and 5 in path(3) and 4 in path(4) and 3 in path(1)
        if previews and tier>1:await shot(.12)
        for n in range(1,7):
            assert p("NavMenu")==1 and p("RouteRow")==n, (tier,n,status)
            assert not shots() and not actors("EnemyShot")
            lane=2
            if n==5:lane=next(k for k in [2,1,3] if abs(k-p("PrevLane"))<=1 and path(5)[k-1]!=6)
            if n==3:lane=path(3).index(6 if tier==1 else 5)+1
            if n==4:
                if p("PrevLane")!=2:
                    nav(4-p("PrevLane"))
                    assert p("NavMenu")==1
                lane=next(k for k in [2,1,3] if abs(k-p("PrevLane"))<=1 and path(4)[k-1]==4)
            if previews and n in (4,6):await shot(.1)
            nav(lane)
            status["events"].append([tier,n,p("NodeType")])
            if p("NavMenu")==2:
                if previews:await shot(.1)
                money=p("Coins")
                nav(3)
                assert p("Coins")==money
                nav(1)
                nav(1)
                assert p("MainSold") and p("Coins")==money-50
                if previews:await shot(.1)
                nav(5)
                if p("ElementStage") in (1,2):click("Rune3")
                assert p("ReturnShop") and p("ElementStage")==3
                click("Balance")
                await wait(lambda:p("NavMenu")==2)
                assert p("Coins")==money-150
                nav(6)
                assert p("ShopNotice")==2 and p("Coins")==money-150
                nav(7)
            elif p("NavMenu")==3:
                if previews:await shot(.11)
                nav(7)
                if p("ElementStage") in (1,2):click("Rune3")
                if p("ElementStage")==3:
                    click("Balance")
                    await wait(lambda:p("NavMenu")==1)
            else:
                await fight(n==6)
                if p("NavMenu")==4:break
                if n in (4,6):assert p("RewardsLeft")==2
                if n==4 and previews and tier==1:await shot(.12)
                await reward()
    assert p("NavMenu")==4 and p("Sector")==3
    status["kills"]=get(director,"Kills")
    status["stones"]=len(actors("ElementStone"))
    if previews:await shot(.17)
    preserve=[p(k) for k in ("Weapon","WingWeapon","Coins","MainRune","WingRune","Health","Shield","MainCount","WingCount")]
    nav(7)
    await wait(lambda:p("EndlessWave")==1 and len(enemies())>0)
    assert preserve==[p(k) for k in ("Weapon","WingWeapon","Coins","MainRune","WingRune","Health","Shield","MainCount","WingCount")]
    status["endless"]=True
    if previews:await shot(.16)
    else:
        for wave in range(1,11):
            await wait(lambda:p("EndlessWave")==wave and not p("RewardPending"))
            await wait(lambda:len(enemies())>0)
            await fight(False)
            assert p("NavMenu")==6 and p("RewardsLeft")==1
            assert not shots() and not actors("EnemyShot")
            assert p("EndlessKills")==sum(i+4 for i in range(1,wave+1))
            nav(7)
            assert p("NavMenu")==6
            click("Choice2")
            await wait(lambda:p("EndlessWave")==wave+1)
        status["advanced"]=p("EndlessWave")
        click("Dock")
        await asyncio.sleep(.42)
        world=editor.get_game_world()
        fresh=stats.get_player_pawn(world,0)
        assert not get(fresh,"InBattle") and get(fresh,"Sector")==0 and get(fresh,"Coins")==0
        assert all(get(fresh,n)==0 for n in ("Mods","Dust","Crystal","CorePower","Nuclei","MainForm","WingForm"))
        status["reset"]=True
finally:
    if level.is_in_play_in_editor():
        await call_tool("EditorToolset.EditorAppToolset.StopPIE")
    settings.set_editor_property("new_window_width",orig[0])
    settings.set_editor_property("new_window_height",orig[1])
status
