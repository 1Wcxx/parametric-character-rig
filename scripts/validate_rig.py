"""Headless validation: blender -b parametric_character_rig.blend --python scripts/validate_rig.py"""
import bpy, json, math, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arm=bpy.data.objects['Character_Rig']; mesh=bpy.data.objects['Character_Mesh']; params=bpy.data.objects['Rig_Parameters']
res={'blender_version': bpy.app.version_string, 'checks': {}}
def check(name, ok, detail=''):
    res['checks'][name]={'pass': bool(ok), 'detail': str(detail)}
    print(('PASS' if ok else 'FAIL'), name, detail)
bones=[b.name for b in arm.data.bones]
check('bone_count>=70', len(bones)>=70, len(bones))
for n in ['root','hips','spine','chest','neck','head','jaw','brow.L','eyelid.R','cheek.L',
          'ik_hand.L','pole_elbow.R','ik_foot.L','pole_knee.R']:
    check(f'bone:{n}', n in bones)
fingers=[b for b in bones if b.startswith('finger_')]
check('finger_bones_30', len(fingers)==30, len(fingers))
check('mesh_verts>5000', len(mesh.data.vertices)>5000, len(mesh.data.vertices))
check('vertex_groups>=40', len(mesh.vertex_groups)>=40, len(mesh.vertex_groups))
mods=[(m.name,m.type) for m in mesh.modifiers]
check('armature_modifier_unapplied', any(t=='ARMATURE' for _,t in mods), mods)
sk=[k.name for k in mesh.data.shape_keys.key_blocks]
check('shape_keys', 'Muscle_Girth' in sk and 'Slim' in sk, sk)
acts=[a.name for a in bpy.data.actions]
check('pose_actions>=6', len([a for a in acts if a.startswith('POSE_')])>=6, acts)
check('walk_animation', 'ANIM_Walk_Cycle' in acts)
ik_cons=[]
for pb in arm.pose.bones:
    for c in pb.constraints:
        if c.type=='IK': ik_cons.append((pb.name,c.name,c.chain_count,bool(c.pole_target),c.use_stretch))
check('ik_constraints_4_pole_stretch', len(ik_cons)==4 and all(x[3] and x[4] for x in ik_cons), ik_cons)
props=[k for k in params.keys() if k not in ('_RNA_UI',)]
check('custom_props>=13', len(props)>=13, props)
# driver presence
def driver_count(idb):
    ad=idb.animation_data
    return len(ad.drivers) if ad else 0
total_drivers=driver_count(arm)+driver_count(arm.data)+driver_count(mesh.data.shape_keys)
for pb in arm.pose.bones: total_drivers+=0  # pose bone drivers live on armature object
check('drivers_on_armature>=40', driver_count(arm)>=40, driver_count(arm))
def eval_arm():
    arm.update_tag(); mesh.update_tag(); params.update_tag()
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    return arm.evaluated_get(dg)
def eval_mesh():
    arm.update_tag(); mesh.update_tag(); params.update_tag()
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    return mesh.evaluated_get(dg)
# functional: FK->IK blend moves hand
def hand_pos():
    arm.update_tag(); params.update_tag(); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    return arm.evaluated_get(dg).pose.bones['hand.L'].head.copy()
arm.animation_data.action=None; params.animation_data.action=None
for pb in arm.pose.bones: pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
params['IK_FK_Arm_L']=0.0; p0=hand_pos()
_pb=arm.pose.bones['ik_hand.L']; _pb.location=_pb.bone.matrix_local.to_3x3().inverted() @ Vector((0.05,-0.30,0.40))
params['IK_FK_Arm_L']=1.0; p1=hand_pos()
check('ik_blend_moves_hand', (p1-p0).length>0.15, f'{tuple(round(x,3) for x in p0)} -> {tuple(round(x,3) for x in p1)}')
# functional: height + head + muscle drivers
params['IK_FK_Arm_L']=0.0; arm.pose.bones['ik_hand.L'].location=(0,0,0)
params['Height_Scale']=1.2; bpy.context.view_layer.update()
check('height_driver', abs(eval_arm().scale.z-1.2)<0.01, tuple(eval_arm().scale))
params['Height_Scale']=1.0; params['Head_Ratio']=1.4; bpy.context.view_layer.update()
check('head_ratio_driver', abs(eval_arm().pose.bones['head'].scale.x-1.4)<0.01, tuple(eval_arm().pose.bones['head'].scale))
params['Head_Ratio']=1.0; params['Muscle_Girth']=1.0; bpy.context.view_layer.update()
check('muscle_shapekey_driver', abs(eval_mesh().data.shape_keys.key_blocks['Muscle_Girth'].value-1.0)<0.01,
      eval_mesh().data.shape_keys.key_blocks['Muscle_Girth'].value)
params['Muscle_Girth']=-1.0; bpy.context.view_layer.update()
check('slim_shapekey_driver', abs(eval_mesh().data.shape_keys.key_blocks['Slim'].value-1.0)<0.01,
      eval_mesh().data.shape_keys.key_blocks['Slim'].value)
params['Muscle_Girth']=0.0; params['Finger_Curl_L']=1.0; bpy.context.view_layer.update()
check('finger_curl_driver', eval_arm().pose.bones['finger_index.L.1'].rotation_euler.x>0.5,
      eval_arm().pose.bones['finger_index.L.1'].rotation_euler.x)
params['Finger_Curl_L']=0.0; params['Jaw_Open']=1.0; bpy.context.view_layer.update()
check('jaw_driver', eval_arm().pose.bones['jaw'].rotation_euler.x>0.3, eval_arm().pose.bones['jaw'].rotation_euler.x)
params['Jaw_Open']=0.0
# walk frames differ
arm.animation_data.action=bpy.data.actions['ANIM_Walk_Cycle']; params.animation_data.action=bpy.data.actions['ANIM_Walk_Cycle_Params']
bpy.context.scene.frame_set(1); a=eval_arm().pose.bones['thigh.L'].rotation_euler.x
bpy.context.scene.frame_set(9); b=eval_arm().pose.bones['thigh.L'].rotation_euler.x
check('walk_keyframes_move', abs(a-b)>0.5, f'{a:.3f} vs {b:.3f}')
res['bone_count']=len(bones); res['actions']=acts; res['ik_constraints']=ik_cons
res['all_pass']=all(v['pass'] for v in res['checks'].values())
with open(os.path.join(ROOT,'validation.json'),'w') as f: json.dump(res,f,indent=2,ensure_ascii=False)
print('ALL_PASS', res['all_pass'], 'checks', len(res['checks']))
if not res['all_pass']: raise SystemExit(1)
