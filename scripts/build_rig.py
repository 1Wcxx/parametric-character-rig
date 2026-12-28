"""Parametric reusable character Rig - original build script.
Run: blender -b --factory-startup -noaudio --python scripts/build_rig.py
Blender 4.0.2. All geometry/code original, no external assets.
"""
import bpy, math, os
from mathutils import Vector, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium Contrast'

# ---------- materials ----------
def mat(name, color, rough=0.55):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    return m
MATS = {
 'skin': mat('MAT_Skin', (0.85,0.55,0.38), .6),
 'shirt': mat('MAT_Shirt_Teal', (0.0,0.32,0.42), .7),
 'pants': mat('MAT_Pants_Navy', (0.03,0.05,0.22), .75),
 'shoes': mat('MAT_Shoes_Orange', (0.85,0.25,0.02), .5),
 'hair': mat('MAT_Hair_Dark', (0.08,0.05,0.04), .65),
 'eyes': mat('MAT_Eyes', (0.02,0.02,0.03), .25),
 'accent': mat('MAT_Accent_Yellow', (1.0,0.75,0.1), .5),
}

parts = []
def finish(obj, material, group):
    obj.data.materials.append(MATS[material])
    vg = obj.vertex_groups.new(name=group)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    parts.append(obj); return obj

def sphere(name, loc, scale, material, group, seg=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, material, group)

def box(name, loc, scale, material, group, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.dimensions = (scale[0]*2, scale[1]*2, scale[2]*2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = o.modifiers.new('SoftEdges','BEVEL'); mod.width = bevel; mod.segments = 2
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return finish(o, material, group)

def limb(name, a, b, radius, material, group, taper=0.85):
    a, b = Vector(a), Vector(b); d = b-a; length = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=radius, radius2=radius*taper,
        depth=length, location=(a+b)/2)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    finish(o, material, group)
    sphere(name+'_jointA', a, (radius,)*3, material, group, 20, 12)
    sphere(name+'_jointB', b, (radius*taper,)*3, material, group, 20, 12)
    return o

# ---------- body mesh (segmented, vertex-grouped) ----------
# Front of character faces -Y.
sphere('Pelvis', (0,0,0.98), (0.19,0.13,0.15), 'pants', 'hips')
sphere('TorsoLower', (0,0,1.14), (0.185,0.125,0.16), 'shirt', 'spine')
sphere('Chest', (0,0,1.34), (0.225,0.14,0.19), 'shirt', 'chest')
box('Belt', (0,0,1.055), (0.19,0.135,0.035), 'accent', 'hips')
limb('Neck', (0,0,1.46), (0,0,1.58), 0.055, 'skin', 'neck')

# Head with facial vertex groups
head = sphere('Head', (0,0,1.70), (0.135,0.125,0.165), 'skin', 'head', 32, 24)
for gname in ('jaw','brow.L','brow.R','eyelid.L','eyelid.R','cheek.L','cheek.R'):
    head.vertex_groups.new(name=gname)
hg = {g.name:g for g in head.vertex_groups}
for v in head.data.vertices:
    x,y,z = v.co
    extra = None
    if z < 1.625 and y < -0.02: extra = 'jaw'
    elif z > 1.745 and y < -0.075: extra = 'brow.L' if x>0 else 'brow.R'
    elif 1.695 < z < 1.745 and y < -0.09 and abs(x) > 0.025:
        extra = 'eyelid.L' if x>0 else 'eyelid.R'
    elif 1.64 < z < 1.70 and y < -0.085 and abs(x) > 0.06:
        extra = 'cheek.L' if x>0 else 'cheek.R'
    if extra:
        hg['head'].add([v.index], 0.35, 'REPLACE')
        hg[extra].add([v.index], 0.65, 'REPLACE')
sphere('Hair', (0,0.028,1.775), (0.142,0.13,0.125), 'hair', 'head', 28, 18)
sphere('Nose', (0,-0.128,1.695), (0.022,0.025,0.03), 'skin', 'head')
for s, sx in (('L',1),('R',-1)):
    sphere(f'Eye.{s}', (sx*0.052,-0.112,1.72), (0.018,0.012,0.022), 'eyes', 'head')
    sphere(f'Eyelid.{s}', (sx*0.052,-0.116,1.738), (0.026,0.01,0.012), 'skin', f'eyelid.{s}')
    sphere(f'Brow.{s}', (sx*0.055,-0.118,1.762), (0.034,0.01,0.01), 'hair', f'brow.{s}')
    sphere(f'Cheek.{s}', (sx*0.078,-0.088,1.665), (0.028,0.018,0.024), 'skin', f'cheek.{s}')
sphere('JawChin', (0,-0.075,1.585), (0.07,0.06,0.05), 'skin', 'jaw')
box('Mouth', (0,-0.115,1.638), (0.028,0.006,0.005), 'eyes', 'jaw', 0.003)

JOINTS = {}
for s, sx in (('L',1),('R',-1)):
    shoulder=(sx*0.235,0,1.45); elbow=(sx*0.475,0.01,1.19); wrist=(sx*0.655,-0.01,0.96)
    JOINTS[s]=(shoulder,elbow,wrist)
    limb(f'Clavicle.{s}', (sx*0.05,0,1.46), shoulder, 0.055, 'shirt', f'clavicle.{s}')
    limb(f'UpperArm.{s}', shoulder, elbow, 0.068, 'shirt', f'upper_arm.{s}')
    limb(f'Forearm.{s}', elbow, wrist, 0.052, 'skin', f'forearm.{s}')
    hand_end=(sx*0.735,-0.015,0.875)
    limb(f'Hand.{s}', wrist, hand_end, 0.045, 'skin', f'hand.{s}', 0.8)
    # 5 fingers x 3 segments
    finger_names=['thumb','index','middle','ring','pinky']
    for fi, fname in enumerate(finger_names):
        if fname=='thumb':
            base=Vector((sx*0.70,-0.045,0.91)); direction=Vector((sx*0.35,-0.55,-0.75)).normalized()
            seg_len=0.032
        else:
            spread=(fi-2)*0.021
            base=Vector(hand_end)+Vector((sx*0.01,spread,0.005))
            direction=Vector((sx*0.55,spread*2.2,-0.83)).normalized()
            seg_len=0.034-(0.004 if fname in ('index','pinky') else 0)
        p=base.copy()
        for si in range(1,4):
            q=p+direction*seg_len*(1-0.12*(si-1))
            limb(f'Finger_{fname}.{s}.{si}', p, q, 0.0115-0.0015*si, 'skin',
                 f'finger_{fname}.{s}.{si}', 0.85)
            p=q
            direction=(direction+Vector((0,0,-0.06))).normalized()
    hip=(sx*0.11,0,0.96); knee=(sx*0.135,-0.01,0.53); ankle=(sx*0.145,0,0.12)
    JOINTS[s+'leg']=(hip,knee,ankle)
    limb(f'Thigh.{s}', hip, knee, 0.088, 'pants', f'thigh.{s}', 0.78)
    limb(f'Shin.{s}', knee, ankle, 0.062, 'pants', f'shin.{s}', 0.72)
    box(f'Foot.{s}', (sx*0.145,-0.055,0.055), (0.055,0.115,0.045), 'shoes', f'foot.{s}', 0.025)
    box(f'Toe.{s}', (sx*0.145,-0.165,0.04), (0.052,0.045,0.032), 'shoes', f'toe.{s}', 0.02)

# Join into one editable character mesh
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
mesh = bpy.context.object; mesh.name = 'Character_Mesh'
# smooth shading
for p in mesh.data.polygons: p.use_smooth = True

# Muscle shape key: expand limb/torso verts away from body axis
basis = mesh.shape_key_add(name='Basis')
muscle = mesh.shape_key_add(name='Muscle_Girth')
limb_groups = {g.index for g in mesh.vertex_groups
               if any(k in g.name for k in ('upper_arm','forearm','thigh','shin','chest'))}
for i, v in enumerate(mesh.data.vertices):
    w = max([g.weight for g in v.groups if g.group in limb_groups], default=0)
    if w > 0:
        co = v.co.copy()
        # expand horizontally from central axis, keep height
        muscle.data[i].co = Vector((co.x*(1+0.28*w), co.y*(1+0.35*w), co.z))
slim = mesh.shape_key_add(name='Slim')
for i, v in enumerate(mesh.data.vertices):
    w = max([g.weight for g in v.groups if g.group in limb_groups], default=0)
    if w > 0:
        co = v.co.copy()
        slim.data[i].co = Vector((co.x*(1-0.18*w), co.y*(1-0.22*w), co.z))

# ---------- armature ----------
arm_data = bpy.data.armatures.new('Character_Rig_Data')
arm = bpy.data.objects.new('Character_Rig', arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')

def bone(name, head, tail, parent=None, deform=True, connect=False):
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = Vector(head), Vector(tail)
    if parent: b.parent = arm_data.edit_bones[parent]
    b.use_connect = connect; b.use_deform = deform
    return b

bone('root', (0,0,0), (0,0,0.18), None, False)
bone('hips', (0,0,0.92), (0,0,1.08), 'root')
bone('spine', (0,0,1.08), (0,0,1.24), 'hips', True, True)
bone('chest', (0,0,1.24), (0,0,1.46), 'spine', True, True)
bone('neck', (0,0,1.46), (0,0,1.58), 'chest', True, True)
bone('head', (0,0,1.58), (0,0,1.86), 'neck', True, True)
bone('jaw', (0,0.01,1.62), (0,-0.11,1.58), 'head')
for s,sx in (('L',1),('R',-1)):
    bone(f'brow.{s}', (sx*0.055,-0.10,1.76), (sx*0.055,-0.14,1.77), 'head')
    bone(f'eyelid.{s}', (sx*0.052,-0.10,1.735), (sx*0.052,-0.14,1.73), 'head')
    bone(f'cheek.{s}', (sx*0.08,-0.08,1.665), (sx*0.08,-0.13,1.67), 'head')
    sh, el, wr = JOINTS[s]
    bone(f'clavicle.{s}', (sx*0.05,0,1.46), sh, 'chest')
    bone(f'upper_arm.{s}', sh, el, f'clavicle.{s}', True, True)
    bone(f'forearm.{s}', el, wr, f'upper_arm.{s}', True, True)
    bone(f'hand.{s}', wr, (sx*0.735,-0.015,0.875), f'forearm.{s}', True, True)
    for fi, fname in enumerate(['thumb','index','middle','ring','pinky']):
        if fname=='thumb':
            p=Vector((sx*0.70,-0.045,0.91)); direction=Vector((sx*0.35,-0.55,-0.75)).normalized(); seg=0.032
        else:
            spread=(fi-2)*0.021; p=Vector((sx*0.745,-0.015+spread,0.88))
            direction=Vector((sx*0.55,spread*2.2,-0.83)).normalized(); seg=0.034-(0.004 if fname in ('index','pinky') else 0)
        parent=f'hand.{s}'
        for si in range(1,4):
            q=p+direction*seg*(1-0.12*(si-1))
            bone(f'finger_{fname}.{s}.{si}', p, q, parent, True, si>1)
            parent=f'finger_{fname}.{s}.{si}'; p=q
            direction=(direction+Vector((0,0,-0.06))).normalized()
    hip,knee,ankle = JOINTS[s+'leg']
    bone(f'thigh.{s}', hip, knee, 'hips')
    bone(f'shin.{s}', knee, ankle, f'thigh.{s}', True, True)
    bone(f'foot.{s}', ankle, (sx*0.145,-0.13,0.045), f'shin.{s}', True, True)
    bone(f'toe.{s}', (sx*0.145,-0.13,0.045), (sx*0.145,-0.20,0.035), f'foot.{s}', True, True)
    # controls
    bone(f'ik_hand.{s}', wr, (wr[0],wr[1],wr[2]+0.14), 'root', False)
    bone(f'pole_elbow.{s}', (sx*0.48,0.45,1.19), (sx*0.48,0.59,1.19), 'root', False)
    bone(f'ik_foot.{s}', (sx*0.145,0,0.06), (sx*0.145,0,0.20), 'root', False)
    bone(f'pole_knee.{s}', (sx*0.14,-0.5,0.53), (sx*0.14,-0.36,0.53), 'root', False)
bone('ctrl_hips', (0,0,0.92), (0,0,1.10), 'root', False)
bone('ctrl_head', (0,0,1.86), (0,0,2.0), 'root', False)
bone('ctrl_chest', (0,0,1.34), (0,0,1.50), 'root', False)
bone('gaze_target', (0,-0.6,1.72), (0,-0.6,1.86), 'root', False)
bpy.ops.object.mode_set(mode='POSE')

# bone collections
for cname, pred in [('DEF_Body', lambda n: not n.startswith(('ik_','pole_','ctrl_','root'))),
                    ('CTRL_IK', lambda n: n.startswith(('ik_','pole_'))),
                    ('CTRL_Body', lambda n: n.startswith(('ctrl_','root'))),
                    ('DEF_Face', lambda n: n.split('.')[0] in ('jaw','brow','eyelid','cheek')),
                    ('DEF_Fingers', lambda n: n.startswith('finger_'))]:
    col = arm_data.collections.new(cname)
    for b in arm_data.bones:
        if pred(b.name): col.assign(b)

# custom properties (parametric controls) on armature object
PROPS = {
 'Height_Scale': (1.0, 0.75, 1.3, 'Overall character height'),
 'Head_Ratio': (1.0, 0.7, 1.6, 'Head size / head-body ratio'),
 'Muscle_Girth': (0.0, -1.0, 1.0, 'Muscle girth (-1 slim .. 1 muscular)'),
 'Arm_Length': (1.0, 0.7, 1.4, 'Arm segment length'),
 'Leg_Length': (1.0, 0.7, 1.4, 'Leg segment length'),
 'Shoulder_Width': (1.0, 0.7, 1.4, 'Shoulder width'),
 'IK_FK_Arm_L': (0.0, 0.0, 1.0, 'Left arm 0=FK 1=IK'),
 'IK_FK_Arm_R': (0.0, 0.0, 1.0, 'Right arm 0=FK 1=IK'),
 'IK_FK_Leg_L': (0.0, 0.0, 1.0, 'Left leg 0=FK 1=IK'),
 'IK_FK_Leg_R': (0.0, 0.0, 1.0, 'Right leg 0=FK 1=IK'),
 'IK_Stretch': (0.05, 0.0, 0.5, 'IK bone stretch amount'),
 'Finger_Curl_L': (0.0, 0.0, 1.0, 'Left fingers curl'),
 'Finger_Curl_R': (0.0, 0.0, 1.0, 'Right fingers curl'),
 'Jaw_Open': (0.0, 0.0, 1.0, 'Jaw open'),
 'Blink': (0.0, 0.0, 1.0, 'Blink both eyelids'),
}
params = bpy.data.objects.new('Rig_Parameters', None)
params.empty_display_type = 'PLAIN_AXES'; params.empty_display_size = 0.25
params.location = (0.85, 0, 0.15)
scene.collection.objects.link(params)
for k,(v,lo,hi,desc) in PROPS.items():
    params[k] = v
    ui = params.id_properties_ui(k); ui.update(min=lo, max=hi, description=desc, subtype='FACTOR')

# ---------- constraints: FK/IK blend, pole, stretch ----------
def add_driver(idb, path, index, expr, var_name='v', prop=None):
    fc = idb.driver_add(path, index) if index is not None else idb.driver_add(path)
    drv = fc.driver; drv.type = 'SCRIPTED'; drv.expression = expr
    var = drv.variables.new(); var.name = var_name; var.type = 'SINGLE_PROP'
    var.targets[0].id = params; var.targets[0].data_path = f'["{prop}"]'
    return fc

for s in ('L','R'):
    ua = arm.pose.bones[f'forearm.{s}']  # IK on end bone, chain=2 covers upper+fore
    ik = ua.constraints.new('IK'); ik.name = f'IK_Arm_{s}'
    ik.target = arm; ik.subtarget = f'ik_hand.{s}'
    ik.pole_target = arm; ik.pole_subtarget = f'pole_elbow.{s}'
    ik.chain_count = 2; ik.use_stretch = True; ik.influence = 0.0
    add_driver(ik, 'influence', None, 'v', prop=f'IK_FK_Arm_{s}')
    th = arm.pose.bones[f'shin.{s}']  # IK on end bone, chain=2 covers thigh+shin
    ikl = th.constraints.new('IK'); ikl.name = f'IK_Leg_{s}'
    ikl.target = arm; ikl.subtarget = f'ik_foot.{s}'
    ikl.pole_target = arm; ikl.pole_subtarget = f'pole_knee.{s}'
    ikl.chain_count = 2; ikl.use_stretch = True; ikl.influence = 0.0
    add_driver(ikl, 'influence', None, 'v', prop=f'IK_FK_Leg_{s}')
    # copy rotation foot from IK control when IK on (foot roll helper)
    ft = arm.pose.bones[f'foot.{s}']
    cr = ft.constraints.new('COPY_ROTATION'); cr.name = f'Foot_IK_Rot_{s}'
    cr.target = arm; cr.subtarget = f'ik_foot.{s}'; cr.influence = 0.0
    add_driver(cr, 'influence', None, 'v', prop=f'IK_FK_Leg_{s}')
    # stretch drivers
    for bn in (f'upper_arm.{s}', f'forearm.{s}', f'thigh.{s}', f'shin.{s}'):
        arm.pose.bones[bn].ik_stretch = 0.05
        add_driver(arm.pose.bones[bn], 'ik_stretch', None, 'v', prop='IK_Stretch')
    # finger curl drivers (rotation x local)
    for fname in ('thumb','index','middle','ring','pinky'):
        for si in range(1,4):
            pb = arm.pose.bones[f'finger_{fname}.{s}.{si}']
            pb.rotation_mode = 'XYZ'
            add_driver(pb, 'rotation_euler', 0, 'v*0.9', prop=f'Finger_Curl_{s}')
    # shoulder width: clavicle scale y (length axis)
    add_driver(arm.pose.bones[f'clavicle.{s}'], 'scale', 1, 'v', prop='Shoulder_Width')
    for bn in (f'upper_arm.{s}', f'forearm.{s}'):
        add_driver(arm.pose.bones[bn], 'scale', 1, 'v', prop='Arm_Length')
    for bn in (f'thigh.{s}', f'shin.{s}'):
        add_driver(arm.pose.bones[bn], 'scale', 1, 'v', prop='Leg_Length')
    # muscle bone girth
    for bn in (f'upper_arm.{s}', f'thigh.{s}'):
        for idx in (0,2):
            add_driver(arm.pose.bones[bn], 'scale', idx, '1+v*0.25', prop='Muscle_Girth')

# proportion drivers
for idx in range(3):
    add_driver(arm, 'scale', idx, 'v', prop='Height_Scale')
    add_driver(arm.pose.bones['head'], 'scale', idx, 'v', prop='Head_Ratio')
# shape key drivers
sk = mesh.data.shape_keys
add_driver(sk.key_blocks['Muscle_Girth'], 'value', None, 'max(v,0)', prop='Muscle_Girth')
add_driver(sk.key_blocks['Slim'], 'value', None, 'max(-v,0)', prop='Muscle_Girth')
# face drivers
arm.pose.bones['jaw'].rotation_mode = 'XYZ'
add_driver(arm.pose.bones['jaw'], 'rotation_euler', 0, 'v*0.38', prop='Jaw_Open')
for s in ('L','R'):
    pb = arm.pose.bones[f'eyelid.{s}']; pb.rotation_mode='XYZ'
    add_driver(pb, 'rotation_euler', 0, 'v*0.7', prop='Blink')

# armature modifier (NOT applied)
mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
mesh.parent = arm

# ---------- control widgets ----------
wgt_col = bpy.data.collections.new('WGT_Controls'); scene.collection.children.link(wgt_col)
def widget(name, kind, size):
    if kind=='sphere': bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8)
    elif kind=='cube': bpy.ops.mesh.primitive_cube_add()
    else: bpy.ops.mesh.primitive_torus_add(major_segments=24, minor_segments=6, major_radius=1, minor_radius=0.04)
    o=bpy.context.object; o.name=name; o.scale=(size,)*3
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(o.users_collection): c.objects.unlink(o)
    wgt_col.objects.link(o); o.hide_render=True; o.hide_viewport=True
    return o
w_sphere=widget('WGT_Sphere','sphere',0.07); w_cube=widget('WGT_Cube','cube',0.06)
w_ring=widget('WGT_Ring','torus',0.16)
for pb in arm.pose.bones:
    if pb.name.startswith('ik_'): pb.custom_shape=w_cube; pb.use_custom_shape_bone_size=False
    elif pb.name.startswith('pole_'): pb.custom_shape=w_sphere; pb.use_custom_shape_bone_size=False
    elif pb.name in ('ctrl_hips','root'): pb.custom_shape=w_ring; pb.use_custom_shape_bone_size=False

# ---------- stage ----------
bpy.ops.mesh.primitive_plane_add(size=8, location=(0,0,0))
ground=bpy.context.object; ground.name='Ground'
ground.data.materials.append(mat('MAT_Ground',(0.16,0.17,0.20),0.9))
bpy.ops.mesh.primitive_plane_add(size=8, location=(0,1.6,2.0), rotation=(math.radians(90),0,0))
back=bpy.context.object; back.name='Backdrop'
back.data.materials.append(mat('MAT_Backdrop',(0.10,0.13,0.22),0.95))
def light(name, typ, loc, energy, color=(1,1,1)):
    ld=bpy.data.lights.new(name,typ); ld.energy=energy; ld.color=color
    o=bpy.data.objects.new(name,ld); o.location=loc; scene.collection.objects.link(o); return o
key=light('KeyLight','AREA',(2.5,-3,3.5),550); key.data.size=2.5
key.rotation_euler=(math.radians(55),0,math.radians(35))
fill=light('FillLight','AREA',(-3,-2,2),200,(0.8,0.9,1)); fill.data.size=2
fill.rotation_euler=(math.radians(65),0,math.radians(-50))
rim=light('RimLight','POINT',(0,2.2,2.6),150,(0.6,0.8,1))
cam_data=bpy.data.cameras.new('Camera'); cam=bpy.data.objects.new('Camera',cam_data)
scene.collection.objects.link(cam); scene.camera=cam
cam.location=(1.7,-4.3,1.5); cam.rotation_euler=(Vector((0,0,1.0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam_data.lens=42
world=bpy.data.worlds.new('World'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.05,0.07,0.12,1)
world.node_tree.nodes['Background'].inputs[1].default_value=0.35

# ---------- poses & animation (action library) ----------
for pb in arm.pose.bones: pb.rotation_mode='XYZ'
# re-add rotation drivers lost? rotation_mode change keeps drivers on euler path. Finger/jaw/blink already XYZ.

def reset_pose():
    for pb in arm.pose.bones:
        pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
    for k in PROPS: params[k]=PROPS[k][0]
    bpy.context.view_layer.update()

def key_all(frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert('rotation_euler', frame=frame)
        pb.keyframe_insert('location', frame=frame)
    for k in PROPS:
        params.keyframe_insert(f'["{k}"]', frame=frame)

def make_action(name, setup, frames=(1,)):
    reset_pose()
    if not arm.animation_data: arm.animation_data_create()
    act=bpy.data.actions.new(name); act.use_fake_user=True
    arm.animation_data.action=act
    pact=bpy.data.actions.new(name+'_Params'); pact.use_fake_user=True
    if not params.animation_data: params.animation_data_create()
    params.animation_data.action=pact
    for fr in frames:
        setup(fr); key_all(fr)
    return act

D=math.radians
def set_loc(name, world_delta):
    pb=arm.pose.bones[name]
    pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector(world_delta)
def pose_t(fr):
    reset_pose()
    arm.pose.bones['upper_arm.L'].rotation_euler=(D(30),0,D(-40))
    arm.pose.bones['upper_arm.R'].rotation_euler=(D(30),0,D(40))
make_action('POSE_T_Pose', pose_t)
def pose_wave(fr):
    reset_pose()
    arm.pose.bones['upper_arm.L'].rotation_euler=(D(140),0,D(80))
    arm.pose.bones['forearm.L'].rotation_euler=(D(0),0,D(-18))
    arm.pose.bones['head'].rotation_euler=(0,D(6),D(-7))
    arm.pose.bones['chest'].rotation_euler=(0,0,D(-4))
    params['Finger_Curl_L']=0.15; params['Jaw_Open']=0.35
make_action('POSE_Wave_Smile', pose_wave)
def pose_squat(fr):
    reset_pose()
    set_loc('hips',(0,0.06,-0.34))
    for s in ('L','R'):
        arm.pose.bones[f'thigh.{s}'].rotation_euler=(D(-78),0,0)
        arm.pose.bones[f'shin.{s}'].rotation_euler=(D(95),0,0)
        arm.pose.bones[f'foot.{s}'].rotation_euler=(D(-17),0,0)
        arm.pose.bones[f'upper_arm.{s}'].rotation_euler=(D(-55),0,D(10 if s=='L' else -10))
    arm.pose.bones['spine'].rotation_euler=(D(22),0,0)
make_action('POSE_Squat', pose_squat)
def pose_hero(fr):
    reset_pose(); params['Muscle_Girth']=1.0; params['Head_Ratio']=0.9
    arm.pose.bones['upper_arm.L'].rotation_euler=(D(30),0,D(-40))
    arm.pose.bones['forearm.L'].rotation_euler=(D(20),0,D(-100))
    arm.pose.bones['upper_arm.R'].rotation_euler=(D(30),0,D(40))
    arm.pose.bones['forearm.R'].rotation_euler=(D(-20),0,D(100))
    arm.pose.bones['chest'].rotation_euler=(D(-6),0,0)
    params['Finger_Curl_L']=params['Finger_Curl_R']=1.0
make_action('POSE_Hero_Muscle', pose_hero)
def pose_face(fr):
    reset_pose(); params['Jaw_Open']=1.0; params['Blink']=0.85
    set_loc('brow.L',(0,0,0.018))
    set_loc('brow.R',(0,0,0.018))
    set_loc('cheek.L',(0,-0.01,0.012))
    set_loc('cheek.R',(0,-0.01,0.012))
make_action('POSE_Facial_Expression', pose_face)
def pose_ik(fr):
    reset_pose(); params['IK_FK_Arm_L']=1.0; params['IK_FK_Arm_R']=1.0
    params['IK_FK_Leg_L']=1.0; params['IK_FK_Leg_R']=1.0
    set_loc('ik_hand.L',(0.10,-0.30,0.42))
    set_loc('ik_hand.R',(-0.05,-0.32,0.18))
    set_loc('ik_foot.L',(0.05,-0.22,0.16))
make_action('POSE_IK_Demo', pose_ik)

# Walk cycle animation 1..33 (loop)
def walk(fr):
    reset_pose()
    t=(fr-1)/32*2*math.pi
    swing=math.sin(t); swing2=math.sin(t+math.pi)
    set_loc('hips',(0,0,0.03*abs(math.cos(t))-0.02))
    arm.pose.bones['hips'].rotation_euler=(0,D(4)*swing,0)
    arm.pose.bones['chest'].rotation_euler=(0,D(-5)*swing,0)
    arm.pose.bones['thigh.L'].rotation_euler=(D(32)*swing,0,0)
    arm.pose.bones['thigh.R'].rotation_euler=(D(32)*swing2,0,0)
    arm.pose.bones['shin.L'].rotation_euler=(D(38)*max(0,-math.cos(t)),0,0)
    arm.pose.bones['shin.R'].rotation_euler=(D(38)*max(0,math.cos(t)),0,0)
    arm.pose.bones['foot.L'].rotation_euler=(D(12)*swing2,0,0)
    arm.pose.bones['foot.R'].rotation_euler=(D(12)*swing,0,0)
    arm.pose.bones['upper_arm.L'].rotation_euler=(D(26)*swing2,0,D(4))
    arm.pose.bones['upper_arm.R'].rotation_euler=(D(26)*swing,0,D(-4))
    arm.pose.bones['forearm.L'].rotation_euler=(D(-14)-D(8)*swing,0,0)
    arm.pose.bones['forearm.R'].rotation_euler=(D(-14)-D(8)*swing2,0,0)
    arm.pose.bones['head'].rotation_euler=(0,0,D(2)*swing)
make_action('ANIM_Walk_Cycle', walk, frames=(1,5,9,13,17,21,25,29,33))
scene.frame_start=1; scene.frame_end=33
scene.render.fps=24

# default presentation pose
reset_pose(); arm.animation_data.action=bpy.data.actions['POSE_Wave_Smile']; params.animation_data.action=bpy.data.actions['POSE_Wave_Smile_Params']; scene.frame_set(1)
# pack external resources (none external, but set flag) and save
try: bpy.ops.file.pack_all()
except Exception as e: print('pack skip', e)
out=os.path.join(ROOT,'parametric_character_rig.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
print('BONES', len(arm_data.bones), 'VERTS', len(mesh.data.vertices),
      'GROUPS', len(mesh.vertex_groups), 'ACTIONS', [a.name for a in bpy.data.actions])
