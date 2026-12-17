"""Install the flight sprites, visual trails, and the two-layer star field into existing blueprints."""
from pathlib import Path
import unreal as ue

assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
editor=ue.BlueprintEditorLibrary
sub=ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
info=ue.SubobjectDataBlueprintFunctionLibrary
compiler=ue.get_default_object(ue.load_class(None,"/Script/BlueprintToolsets.BlueprintToolset"))
dsl=ue.get_default_object(ue.load_class(None,"/Script/BlueprintToolsets.BlueprintDslToolset"))
plane=ue.load_asset("/Engine/BasicShapes/Plane.Plane")
assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()

def blueprint(name):
    path="/Game/Blueprints/BP_"+name
    if name in ("ImpactBurst","ElementStone","ElementPulse","FieldPickup","FieldCue") and not assets.does_asset_exist(path):
        f=ue.BlueprintFactory()
        f.set_editor_property("parent_class",ue.Actor)
        return ue.AssetToolsHelpers.get_asset_tools().create_asset("BP_"+name,"/Game/Blueprints",ue.Blueprint,f)
    return assets.load_asset(path)

def compile_and_save(bp):
    messages=list(compiler.call_method("CompileBlueprint",(bp,False)))
    assert not messages,(bp.get_name(),messages)
    assert assets.save_loaded_asset(bp,False)

def configure(name,pieces):
    bp=blueprint(name)
    bp.modify()
    handles=sub.k2_gather_subobject_data_for_blueprint(bp)
    components={str(info.get_variable_name(info.get_data(h))):info.get_object(info.get_data(h)) for h in handles}
    root=next(h for h in handles if info.is_root_component(info.get_data(h)))
    for key,mesh in components.items():
        if isinstance(mesh,ue.StaticMeshComponent) and key not in pieces:
            mesh.modify()
            mesh.set_visibility(False)
            mesh.set_hidden_in_game(True)
            mesh.set_cast_shadow(False)
    for key,(kind,x,y,z,w,h,priority) in pieces.items():
        obj=components.get(key)
        if obj is None:
            handle,error=sub.add_new_subobject(ue.AddNewSubobjectParams(parent_handle=root,
                new_class=ue.StaticMeshComponent,blueprint_context=bp))
            assert not str(error),str(error)
            sub.rename_subobject(handle,ue.Text(key))
            obj=info.get_object(info.get_data(handle))
        obj.modify()
        obj.set_static_mesh(plane)
        mat=assets.load_asset("/Game/Art/OrbitUI/M_"+kind)
        assert mat,(name,key,kind)
        obj.set_material(0,mat)
        obj.set_collision_profile_name("NoCollision")
        obj.set_cast_shadow(False)
        obj.set_visibility(True)
        obj.set_hidden_in_game(False)
        obj.set_translucent_sort_priority(priority)
        obj.set_relative_location(ue.Vector(x,y,z),False,True)
        obj.set_relative_rotation(ue.Rotator(0,0,90),False,True)
        obj.set_relative_scale3d(ue.Vector(w*.01,h*.01,1))
    compile_and_save(bp)
    return name

# Sizes in Unreal units. The camera shows 1120 units across. Negative X is aft.
bodies={
"WaveDirector":{"OrbitSky":("OrbitalBattlefield",0,0,-34,1122,1995,0)},
"PlayerAircraft":{"Hull":("PlayerFighter",0,0,6,146,146,5),
                  "Thruster":("Ion",-84,-15.65,1,48,115,4),
                  "StarboardIon":("Ion",-84,15.65,1,48,115,4)},
"Wingman":{"Hull":("WingmanDrone",0,0,5,65,65,5),
           "Core":("VioletIon",-32,19.5,2,23,55,4),
           "PortIon":("VioletIon",-32,-19.5,2,23,55,4)},
"EnemyAircraft":{"Hull":("EnemyInterceptor",0,0,2,125,117,3)},
"EnemyShot":{"Bolt":("Ember",0,0,16,62,62,9)},
"PlayerShot":{"Bolt":("Pulse",0,0,7,37,79,2)},
"ArcFlash":{"Arc":("Arc",0,0,0,380,100,8)},
"FieldPickup":{"Token":("FieldDrop0",0,0,8,119,119,6)},
"FieldCue":{"Reticle":("FieldCue0",0,0,1,302,302,2)},
"ElementStone":{"Jewel":("Gem1",0,0,10,76,76,7)},
"ElementPulse":{"Halo":("Ripple",0,0,13,100,100,6)},
"ImpactBurst":{"Burst":("Impact",0,0,12,204,204,10)}}
[configure(name,pieces) for name,pieces in bodies.items()]
