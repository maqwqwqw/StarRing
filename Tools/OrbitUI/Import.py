"""Run inside UE Editor. Import authored cockpit plates and generate unlit sprite materials."""
from pathlib import Path
import unreal as ue

project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
source = project / "ArtSource" / "OrbitUI"
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
factory = ue.AssetToolsHelpers.get_asset_tools()
edit = ue.MaterialEditingLibrary
directory = "/Game/Art/OrbitUI"
artwork = "/Game/Art/Generated/StarRingV1"
core = ["PlayerFighter", "WingmanDrone", "EnemyInterceptor", "HeavyCruiser", "OrbitalBattlefield"]
specials = ["Bastion","Phantom","Comet","Rift","AscEscort","PilotDawn","PilotEclipse","Sovereign"]
scenes = ["OrbitalBattlefield","AsteroidBelt","CoreRift"]
fx = ["Drift", "Arc", "Ember", "Impact", "Ion", "Laser", "Pulse", "Rocket"]
assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()

def tex(kind):
    return assets.load_asset(f"{artwork if kind in core else directory}/T_{kind}")

def smooth_sprite(t):
    t.set_editor_property("power_of_two_mode",ue.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
    t.set_editor_property("lod_group",ue.TextureGroup.TEXTUREGROUP_WORLD)
    t.set_editor_property("filter",ue.TextureFilter.TF_TRILINEAR)
    t.set_editor_property("mip_gen_settings",ue.TextureMipGenSettings.TMGS_SHARPEN2)

def load_textures():
    changed=[]
    for png in sorted(source.glob("T_*.png")):
        path=directory+"/"+png.stem
        file=project/"Content/Art/OrbitUI"/(png.stem+".uasset")
        if file.exists() and file.stat().st_mtime > png.stat().st_mtime:
            continue
        task=ue.AssetImportTask()
        for key,value in dict(filename=png.as_posix(), destination_path=directory, automated=True,
                              replace_existing=True,replace_existing_settings=False,save=False).items():
            task.set_editor_property(key,value)
        factory.import_asset_tasks([task])
        t=assets.load_asset(path)
        assert isinstance(t, ue.Texture2D),path
        t.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_EDITOR_ICON)
        t.set_editor_property("lod_group",ue.TextureGroup.TEXTUREGROUP_UI)
        t.set_editor_property("mip_gen_settings",ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        if png.stem!="T_Drift":
            t.set_editor_property("address_x",ue.TextureAddress.TA_CLAMP)
            t.set_editor_property("address_y",ue.TextureAddress.TA_CLAMP)
        if png.stem in ("T_Devourer","T_VoidCore") or png.stem[2:] in specials:
            smooth_sprite(t)
        assert assets.save_loaded_asset(t,False)
        changed.append(png.stem)
    for name in core[:4]:
        t=tex(name)
        if t.get_editor_property("mip_gen_settings")!=ue.TextureMipGenSettings.TMGS_SHARPEN4:
            t.set_editor_property("mip_gen_settings",ue.TextureMipGenSettings.TMGS_SHARPEN4)
            t.set_editor_property("address_x",ue.TextureAddress.TA_CLAMP)
            t.set_editor_property("address_y",ue.TextureAddress.TA_CLAMP)
            assert assets.save_loaded_asset(t,False)
    return changed

def material(kind,gain=1.0,tint=None):
    path=directory+"/M_"+kind
    mat=assets.load_asset(path) if assets.does_asset_exist(path) else factory.create_asset(
        "M_"+kind,directory,ue.Material,ue.MaterialFactoryNew())
    edit.delete_all_material_expressions(mat)
    mode=ue.BlendMode.BLEND_OPAQUE if kind in scenes else (
        ue.BlendMode.BLEND_TRANSLUCENT if kind in core or kind in specials or kind.startswith("AscCore") or kind.startswith("Field") or kind in ("Devourer","VoidCore","Vanguard") or kind.startswith("Gem") else ue.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("blend_mode",mode)
    mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
    def node(cls,x,y,**props):
        expr=edit.create_material_expression(mat,getattr(ue,"MaterialExpression"+cls),x,y)
        for key,val in props.items():expr.set_editor_property(key,val)
        return expr
    def link(a,b,name,out=""):
        assert edit.connect_material_expressions(a,out,b,name),(kind,a,b,name)
    def math(op,a,b,x,y):
        n=node(op,x,y)
        link(a,n,"A")
        if isinstance(b,float):n.set_editor_property("const_b",b)
        else:link(b,n,"B")
        return n
    def output(expr,prop,pin=""):
        assert edit.connect_material_property(expr,pin,getattr(ue.MaterialProperty,"MP_"+prop))
    base=node("TextureSample",-1200,0,texture=tex({"VioletIon":"Ion","DronePulse":"Pulse","Vanguard":"EnemyInterceptor"}.get(kind,kind)))
    color=math("Multiply",base,float(gain),-950,0)
    if tint:
        color=math("Multiply",color,node("Constant3Vector",-950,-240,constant=ue.LinearColor(*tint,1.0)),-720,0)
    if kind in scenes:
        for i,(speed,scale,exposure) in enumerate([(-.017,1.0,.065),(-.057,1.46,.16)]):
            y=400*(i+1)
            pan=node("Panner",-1390,y,speed_y=speed)
            uv=node("TextureCoordinate",-1600,y,u_tiling=scale,v_tiling=scale)
            link(uv,pan,"Coordinate")
            stars=node("TextureSample",-1180,y,texture=tex("Drift"))
            link(pan,stars,"UVs")
            masked=node("Multiply",-905,y)
            link(stars,masked,"A","RGB")
            link(stars,masked,"B","A")
            scaled=math("Multiply",masked,exposure,-685,y)
            color=math("Add",color,scaled,-460+i*160,0)
    elif kind=="Phantom":
        fade=node("ScalarParameter",-960,420,parameter_name="CloakAlpha",default_value=1.0)
        alpha=node("Multiply",-640,350)
        link(base,alpha,"A","A");link(fade,alpha,"B")
        output(alpha,"OPACITY")
    elif kind in ("Impact","Ripple"):
        if kind=="Ripple":
            param=node("VectorParameter",-740,-250,parameter_name="RuneTint",default_value=ue.LinearColor(1,1,1,1))
            color=math("Multiply",color,param,-440,0)
        fade=node("ScalarParameter",-960,420,parameter_name="Fade",default_value=1.0)
        alpha=node("Multiply",-640,350)
        link(base,alpha,"A","A");link(fade,alpha,"B")
        output(alpha,"OPACITY")
    else:
        output(base,"OPACITY","A")
    if "Ion" in kind:
        time=node("Time",-1200,400)
        sine=node("Sine",-960,400,period=.19)
        link(time,sine,"")
        pulse=math("Add",math("Multiply",sine,.21,-680,390),1.0,-475,390)
        color=math("Multiply",color,pulse,-250,0)
    output(color,"EMISSIVE_COLOR")
    edit.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    return kind

def rune_materials():
    return [material("Gem"+str(k),1.12) for k in range(1,6)]+[material("Ripple",1.75)]

def voyage_materials():
    return [material("Devourer",1.03),material("VoidCore",1.09),material("Vanguard",1.2,(0.69,0.49,3.5)),
            material("AsteroidBelt",.74),material("CoreRift",.68)]

def field_materials():
    return [material("FieldDrop"+str(i),1.15) for i in range(8)] + [
        material("FieldCue0",1.4),material("FieldCue1",1.4)]

def ascension_materials():
    return [material("AscIon",1.08)]+[material("AscCore"+str(i),1.14) for i in range(1,6)]

def all_materials():
    return [material(name,g) for name,g in zip(core,[1.0,1.0,1.15,1.12,.74])] + [
        material("Ion",2.6),material("VioletIon",2.0,(2.1,.26,1.4)),material("Pulse",3.5),
        material("DronePulse",2.0,(3.7,.45,1.5)), material("Laser",2.3),material("Rocket",2.5),
        material("Impact",3.1),material("Ember",3.0),material("Arc",3.0)]+rune_materials()+voyage_materials()+field_materials()+ascension_materials()+[material(k,1.12) for k in specials]

{"textures":load_textures(),"materials":all_materials()}
