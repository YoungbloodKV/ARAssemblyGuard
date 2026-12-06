"""Focused AR revision: independent physical/virtual geometry, bounded proof set."""
import copy,math,random
import complexity_registry as prior
from stage7_factory import digest
REVISION='Complexity_Revision_04';ROOT=prior.ROOT
OUT=ROOT/'Saved/ARAssemblyGuard/Stage7'/REVISION
DATA=ROOT/'Dataset/ComplexityExtension'/REVISION
ASSETS='/Game/ARAssemblyGuard/Stage7/'+REVISION
RENDER_LIMIT=48
def configure_paths():
    prior.REVISION=REVISION;prior.OUT=OUT;prior.DATA=DATA;prior.ASSETS=ASSETS;prior.RENDER_LIMIT=RENDER_LIMIT
def sample(kind,seed=84001,*,virtual=None,view='front',camera=None,optics='normal',equipment=None,physical=None,
           cover='none',foreground=False,dof=None,background=True,seed_variation=False):
    c=prior.sample(kind,seed,view=view,camera_override=camera,optics=optics,equipment=equipment,physical=physical,
                   cover=cover,foreground=False,ar=[],layers={'background':False,'ar':False})
    c['revision']=REVISION;c['environment_background']=background;c['environment_foreground']=foreground
    c['virtual']=copy.deepcopy(virtual or []);c['dof']=copy.deepcopy(dof or {})
    c['base']['foreground_cable_count']=0;c['base']['layers']['3']=False
    c['layers']['foreground']=cover!='none';c['base']['layers']['4']=False
    c['control_policy']='Primary connection cables retained; all decorative crossing cables and repeated AUX racks hidden. New environment-specific geometry is independently controlled.'
    if seed_variation:
        rng=random.Random(seed)
        c['seeded_layout']={'offset_cm':[rng.uniform(-45,45),rng.uniform(-25,25),0],
          'surface':rng.choice(['MachineBlue','MachineTan','Panel']),'secondary_present':rng.random()>.35}
        for v in c['virtual']:
            v['translation_cm']=[rng.choice([-1,1])*rng.uniform(30,65),-5,rng.uniform(-12,12)]
            v['rotation']=[rng.choice([0,90,180]),0,0];v['scale']=[rng.choice([.8,1.,1.3])]*3
    return c
def ghost(target='A07',**kw):
    return {'source':target,'translation_cm':[0,-5,0],'rotation':[0,0,0],'scale':[1,1,1],
            'tracking':'physical_anchor','depth_test':True,'exploded':False,'color':'cyan','material_profile':'clear_ghost_v2',**kw}
CAMERA_SEQUENCES={'left_centre_right':['left','front','right'],'bottom_middle_top':['bottom_up','front','elevated_side']}
def registry():
    return {'revision':REVISION,'render_ceiling':RENDER_LIMIT,'camera_presets':prior.VIEWS,'camera_sequences':CAMERA_SEQUENCES,
      'ar_types':['multi_mesh_component_ghost','multi_component_ghost_assembly','exploded_virtual_component','competing_virtual_components'],
      'virtual_controls':['presence','source_geometry','translation','rotation','scale','world_stale_tracking','camera_dependent_drift','depth_test','explosion_distance'],
      'layers':['physical','environment_background','environment_foreground','optical','virtual_geometry','camera'],
      'classification_policy':'AR-specific requires actual independently controlled virtual geometry. Non-AR visual tasks remain baseline controls.',
      'dimensions':prior.DIMENSIONS,'difficulty_policy':'Intended reasoning requirements, not empirically measured model difficulty.'}
