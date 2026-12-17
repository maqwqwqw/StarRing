"""Install the flight, loadout and upgrade Blueprint events inside the StarRing editor."""
from pathlib import Path
import unreal as ue

assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
compiler=ue.get_default_object(ue.load_class(None,"/Script/BlueprintToolsets.BlueprintToolset"))
dsl=ue.get_default_object(ue.load_class(None,"/Script/BlueprintToolsets.BlueprintDslToolset"))
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))/"Tools"/"OrbitUI"/"Graphs"
lib=ue.BlueprintEditorLibrary

def declare(name, fields):
    bp=assets.load_asset("/Game/Blueprints/BP_"+name)
    known=set(str(x) for x in lib.list_member_variable_names(bp,False))
    for field,(kind,default) in fields.items():
        if field in known:
            continue
        pin=lib.get_object_reference_type(ue.Actor) if kind=="actor" else lib.get_basic_type_by_name(kind)
        assert lib.add_member_variable(bp,field,pin),field
    lib.compile_blueprint(bp)
    defaults=ue.get_default_object(lib.generated_class(bp))
    for field,(_,value) in fields.items():
        if value is not None:
            defaults.set_editor_property(field,value)
    assert assets.save_loaded_asset(bp,False)

# Only historical values are serialized. The active build and wallet belong to one run.
PROFILE_FIELDS="Livery DrillMedal VoyageMedal RingMedal AllKills AllBosses Peak TopMain TopWing Book1 Book2 Book3 Book4 Book5 Foe1 Foe2 Foe3 Foe4 Foe5 Foe6 Foe7 Foe8 Foe9 Foe10 Muted Best1 Best2 Best3 Best4 Best5 Best6 Best7 Best8 Best9 LastKind LastKills LastBosses LastWave LastSeconds LastMain LastWing LastMainRune LastWingRune LastMainForm LastWingForm LastMainPower LastWingPower LastMainRate LastWingRate LastMainCount LastWingCount LastStones LastCores LastDamageTotal LastAmplify LastMainHit LastWingHit LastRuneHit"

def prepare_profile():
    if not assets.does_asset_exist("/Game/Blueprints/BP_PilotSave"):
        factory=ue.BlueprintFactory()
        factory.set_editor_property("parent_class",ue.SaveGame)
        bp=ue.AssetToolsHelpers.get_asset_tools().create_asset("BP_PilotSave","/Game/Blueprints",ue.Blueprint,factory)
        assert bp and assets.save_loaded_asset(bp,False)
    history={k:("int",0) for k in PROFILE_FIELDS.split()}
    declare("PilotSave",dict(history,ArchiveVersion=("int",0)))
    declare("EnemyAircraft",{"DirectSource":("int",0)})
    local={k:("int",0) for k in "ProfilePanel FileStatus FlightKills FlightWaves FlightBosses StoneEntries CoreEntries EnemyEntries BadgeCount SkinHint".split()}
    declare("PlayerAircraft",dict(history,**local,ArchiveSlot=("string","StarRing_Pilot"),FlightTime=("real",0.0),FlightDamage=("real",0.0),MainHit=("real",0.0),WingHit=("real",0.0),FilePending=("bool",False)))

def prepare_guardians():
    declare("PlayerAircraft",{"Inset":("real",0.0),"SoundGate":("real",0.0)})
    declare("EnemyAircraft",{"SplitSeed":("bool",False),"CrownPhase":("int",0),"Attune":("int",0),"RetuneAt":("real",0.0),
        "FastCycle":("bool",False),"HasRepair":("bool",False),"VolleyBoost":("bool",False),"FragHealth":("real",0.0)})
    declare("WaveDirector",{"SovereignPhase":("int",0),"SovereignRune":("int",0),"LockClock":("real",0.0)})
    declare("EnemyAircraft",{"Doctrine":("int",0),"Ward":("real",0.0),"RegainAt":("real",0.0),"TwinRage":("bool",False)})
    declare("WaveDirector",{"BossRule":("int",0),"BossWard":("real",0.0),"BossRage":("bool",False)})

def prepare_draft():
    declare("PlayerAircraft",{k:("int",0) for k in "EndlessKills WaveStartKills WaveQuota OfferA OfferB OfferC PoolSize RollSlot".split()})
    declare("WaveDirector",{k:("int",0) for k in "Reserve WingSize".split()})

def prepare():
    prepare_draft()
    prepare_profile()
    prepare_guardians()
    levels={side+attribute:("int",0) for side in ("Main","Wing") for attribute in ("Power","Rate","Count")}
    declare("PlayerAircraft",dict(levels,WingWeapon=("int",1),UpgradePage=("int",1),BurstUntil=("real",0.0)))
    declare("PlayerShot",{"TargetActor":("actor",None),"IsWingShot":("bool",False),
                          "BeamOffset":("real",0.0),"BeamPeriod":("real",0.16666667)})

    def fields(ints="",reals="",flags=""):
        return {k:(kind,default) for keys,kind,default in ((ints,"int",0),(reals,"real",0.0),(flags,"bool",False)) for k in keys.split()}
    declare("PlayerAircraft",fields("ElementStage RunePoints Coins MainRune WingRune MainA MainB WingA WingB ChainSerial EvolveKind",
        "NextHeal EvolveUntil","MainEvolved WingEvolved"))
    declare("EnemyAircraft",fields("ChainMark BurnLevel StoneStacks ExecuteRank BountyLevel",
        "BurnUntil BurnTick BurnPower SlowUntil FrozenUntil MotionClock LinkX LinkY DelayedDamage NextMainProc NextWingProc",
        "Defeated"))
    declare("EnemyAircraft",{"BossMaxHealth":("real",1250.0)})
    declare("WaveDirector",{"BossMaxHealth":("real",1.0)})
    declare("ElementStone",fields("Kind PulseCount","PhaseOffset NextPulse"))
    declare("ElementPulse",fields("Kind","Reach"))
    route_rows=" ".join("Path"+str(r)+str(k) for r in range(1,6) for k in range(1,4))
    trail=" ".join("Trail"+str(i) for i in range(1,6))
    declare("PlayerAircraft",fields("Sector RouteRow NavMenu NodeType PrevLane RouteRoll Prize OfferMain OfferWing ShopNotice RewardsLeft EndlessWave "+route_rows+" "+trail,
        "","MainSold WingSold ReturnShop"))
    declare("WaveDirector",fields("PacksLeft PackIndex"))
    declare("EnemyAircraft",fields("FleetTier","", "Veteran"))

    declare("FieldPickup",fields("Kind Value","","Taken"))
    declare("PlayerAircraft",fields("SupplyIndex SupplyKind SupplyCount SupplyRoll MissedComets",
        "SurgeLeft TurboLeft EchoLeft SupplyNotice","Sweeping CombatReady"))
    declare("EnemyAircraft",fields("Tactic PhaseStep","ActionAt DestX DestY","Cloaked Crashed"))
    declare("EnemyAircraft",{"WarningRing":("actor",None)})
    declare("PlayerShot",fields("","LockDistance"))
    declare("WaveDirector",fields("SpecialKind"))
    declare("PlayerAircraft",fields("MainPlus MainHaste MainForm WingPlus WingHaste WingForm Mods Dust Crystal ForgeNotice Orbit1 Orbit2 Orbit3 Orbit4 Orbit5 Nuclei CorePower RingCount OrbitCount","RingWait"))
    declare("ElementStone",fields("","NextAura","WingStone IsCore"))
    declare("PlayerShot",fields("Form","","SplitReady"))
    declare("Wingman",fields("FormationStage"))

def install(name):
    # Only update events present in the DSL. Unrelated events stay in the original Blueprint.
    path=f"/Game/Blueprints/BP_{name}.BP_{name}"
    asset=assets.load_asset(path)
    src=(root/(name+".dsl")).read_text(encoding="utf-8")
    extras={"PlayerAircraft":"Voyage","WaveDirector":"Expedition"}
    modules={"PlayerAircraft":"Supplies","EnemyAircraft":"Specialists"}
    if name=="PlayerAircraft":
        src+="\n"+(root/"Ascension.dsl").read_text(encoding="utf8")
        profile=(root/"Profile.dsl").read_text(encoding="utf8")
        for key in PROFILE_FIELDS.split():
            slot=f"`/Game/Blueprints/BP_PilotSave.{key}` data"
            assert f"(set `self.{key}` ({slot}))" in profile and f"(set {slot} (`self.{key}`))" in profile,key
        src+="\n"+profile
    if name=="EnemyAircraft":
        src+="\n"+(root/"Sovereign.dsl").read_text(encoding="utf8")
    if name in modules:
        src+="\n"+(root/(modules[name]+".dsl")).read_text(encoding="utf8")
    if name in extras:
        src+="\n"+(root/(extras[name]+".dsl")).read_text(encoding="utf8")
    dsl.call_method("Write",(path,src,"EventGraph"))
    messages=list(compiler.call_method("CompileBlueprint",(asset,False)))
    assert not messages,(name,messages)
    assert assets.save_loaded_asset(asset,False),name
    return name

prepare()
[install(name) for name in ("ImpactBurst","ElementPulse","EnemyAircraft","ElementStone","PlayerShot","Wingman","PlayerAircraft","FieldPickup","WaveDirector")]
