"""Editor rebake utility; runtime uses BP_RoofWetness and requires no Python.

UE Python console: import roof_wetness; roof_wetness.rebuild()
Optional: rebuild(resolution=2048, coverage_cm=10000, capture_height_cm=6000)
Or edit RoofWetness_Capture transform/OrthoWidth and RT_RoofDepth size first.
Add RainOccluder to an actor/component to include custom awnings; RainIgnore excludes it.
"""
import json, shutil, subprocess, time, traceback
from pathlib import Path
import unreal

FOLDER='/Game/Weather/RoofWetness'
_job=None
_handle=None

def _asset(name):
    obj=unreal.load_asset(FOLDER+'/'+name)
    if not obj:raise RuntimeError('Missing roof asset: '+name)
    return obj

def rebuild(resolution=None, coverage_cm=None, capture_height_cm=None, python_executable=None):
    """Capture actual roof geometry and rebuild distance/core/height data asynchronously."""
    global _job,_handle
    if _job:raise RuntimeError('Roof wetness rebuild already running')
    project=Path(unreal.Paths.project_dir()).resolve()
    root=project/'Saved'/'RoofWetness'/'Rebuild';root.mkdir(parents=True,exist_ok=True)
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    capture=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='RoofWetness_Capture')
    c=capture.get_component_by_class(unreal.SceneCaptureComponent2D)
    rt=_asset('RT_RoofDepth')
    n=int(resolution or rt.get_editor_property('size_x'))
    if n not in [512,1024,2048,4096]:raise ValueError('Resolution must be 512, 1024, 2048 or 4096')
    width=float(coverage_cm or c.get_editor_property('ortho_width'))
    if width<=0:raise ValueError('Coverage must be positive centimetres')
    config_path=project/'Tools/RoofWetness/config.json'
    config=json.loads(config_path.read_text()) if config_path.exists() else {}
    python=python_executable or config.get('python_executable') or shutil.which('python')
    if not python:raise RuntimeError('Install external Python and Tools/RoofWetness/requirements.txt, or supply python_executable')
    location=capture.get_actor_location()
    if capture_height_cm is not None:location.z=float(capture_height_cm)
    capture.set_actor_location(location,False,False)
    capture.set_actor_rotation(unreal.Rotator(pitch=-90,yaw=0,roll=0),False)
    rt.set_editor_property('size_x',n);rt.set_editor_property('size_y',n)
    c.set_editor_property('ortho_width',width)
    c.set_editor_property('auto_calculate_ortho_planes',False);c.set_editor_property('update_ortho_planes',False)
    c.set_editor_property('capture_every_frame',False);c.set_editor_property('capture_on_movement',False)
    c.set_editor_property('projection_type',unreal.CameraProjectionMode.ORTHOGRAPHIC)
    c.set_editor_property('capture_source',unreal.SceneCaptureSource.SCS_SCENE_DEPTH)
    c.set_editor_property('primitive_render_mode',unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    c.set_editor_property('texture_target',rt);c.clear_show_only_components()
    selected=[]
    for actor in actors.get_all_level_actors():
        atags={str(t) for t in actor.tags}
        if 'RainIgnore' in atags:continue
        for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
            tags=atags|{str(t) for t in comp.component_tags}
            if 'RainIgnore' in tags or not comp.static_mesh:continue
            if 'RainOccluder' in tags or 'roof' in comp.static_mesh.get_name().lower():
                c.show_only_component(comp);selected.append(comp.get_path_name())
    if not selected:raise RuntimeError('No roof components found')
    cfg={'center':[location.x,location.y],'width':width,'height':location.z,'resolution':n,'components':selected,'actor':capture.get_path_name()}
    (root/'capture.json').write_text(json.dumps(cfg,indent=2))
    c.capture_scene()
    _job={'stage':'capture','ticks':0,'root':root,'project':project,'python':python,'cfg':cfg,'capture':capture,'start':time.monotonic()}
    _handle=unreal.register_slate_post_tick_callback(_tick)
    unreal.log('Roof wetness: capture started; see Saved/RoofWetness/Rebuild/status.json')

def _finish(error=None):
    global _job,_handle
    status={'success':not bool(error),'error':error,'elapsed_seconds':time.monotonic()-_job['start'],'capture':_job['cfg']}
    (_job['root']/'status.json').write_text(json.dumps(status,indent=2))
    if _job.get('log'):_job['log'].close()
    if _handle:unreal.unregister_slate_post_tick_callback(_handle)
    _job=None;_handle=None
    if error:unreal.log_error('Roof wetness rebuild failed: '+error)
    else:unreal.log('Roof wetness rebuild complete. Capture, baked field, RT and world mapping saved.')

def _tick(dt):
    try:
        # Asset imports pump Slate messages. Never reenter a pending import/save.
        if not _job or _job['stage']=='applying':return
        if time.monotonic()-_job['start']>180:
            if _job.get('process'):_job['process'].kill()
            raise TimeoutError('Rebuild exceeded 180 seconds')
        if _job['stage']=='capture':
            _job['ticks']+=1
            if _job['ticks']<3:return
            task=unreal.AssetExportTask();task.object=_asset('RT_RoofDepth');task.filename=str(_job['root']/'RoofDepth.exr');task.automated=True;task.prompt=False;task.replace_identical=True;task.exporter=unreal.RenderTargetExporterEXR()
            if not unreal.Exporter.run_asset_export_task(task):raise RuntimeError('Depth EXR export failed')
            _job['log']=open(_job['root']/'bake.log','w',encoding='utf-8')
            _job['process']=subprocess.Popen([_job['python'],str(_job['project']/'Tools/RoofWetness/bake_distance.py'),str(_job['root'])],stdout=_job['log'],stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            _job['stage']='bake';return
        code=_job['process'].poll()
        if code is None:return
        if code:raise RuntimeError('Distance bake exited '+str(code)+'; see bake.log')
        _job['stage']='applying'
        _apply(_job['root'],_job['cfg'])
        _finish()
    except Exception:_finish(traceback.format_exc())

def _apply(root,cfg):
    task=unreal.AssetImportTask();task.filename=str(root/'RoofDistance.exr');task.destination_path=FOLDER;task.destination_name='T_RoofDistance_Baked';task.automated=True;task.replace_existing=True;task.replace_existing_settings=False;task.save=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not task.imported_object_paths:raise RuntimeError('Baked EXR import returned no asset')
    tex=_asset('T_RoofDistance_Baked')
    tex.set_editor_property('srgb',False);tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_HDR_F32)
    tex.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS);tex.set_editor_property('never_stream',True)
    mpc=_asset('MPC_RoofCapture')
    ss=list(mpc.get_editor_property('scalar_parameters'))
    for s in ss:s.set_editor_property('default_value',cfg['width'] if str(s.get_editor_property('parameter_name'))=='CaptureWidth' else cfg['resolution'])
    mpc.set_editor_property('scalar_parameters',ss)
    vs=list(mpc.get_editor_property('vector_parameters'));center=unreal.LinearColor(r=cfg['center'][0],g=cfg['center'][1],b=cfg['height'],a=0)
    vs[0].set_editor_property('default_value',center);mpc.set_editor_property('vector_parameters',vs)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.MaterialLibrary.set_scalar_parameter_value(world,mpc,'CaptureWidth',cfg['width'])
    unreal.MaterialLibrary.set_scalar_parameter_value(world,mpc,'RTResolution',cfg['resolution'])
    unreal.MaterialLibrary.set_vector_parameter_value(world,mpc,'CaptureCenter',center)
    rt=_asset('RT_RoofDistance');rt.set_editor_property('size_x',cfg['resolution']);rt.set_editor_property('size_y',cfg['resolution'])
    errors=unreal.MaterialEditingLibrary.recompile_material(_asset('M_RestoreRoofDistance'))
    if errors:raise RuntimeError(str(errors))
    unreal.RenderingLibrary.draw_material_to_render_target(world,rt,_asset('M_RestoreRoofDistance'))
    for asset in [tex,mpc,rt,_asset('RT_RoofDepth')]:unreal.EditorAssetLibrary.save_loaded_asset(asset)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

if __name__=='__main__':rebuild()
