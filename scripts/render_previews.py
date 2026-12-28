"""Render screenshots + walk MP4: blender -b parametric_character_rig.blend --python scripts/render_previews.py"""
import bpy, os, math
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene=bpy.context.scene; arm=bpy.data.objects['Character_Rig']; cam=bpy.data.objects['Camera']; params=bpy.data.objects['Rig_Parameters']
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=16
scene.render.resolution_x=640; scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
def reset():
    for pb in arm.pose.bones: pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
    for k in list(arm.keys()):
        if k=='_RNA_UI': continue
    defaults={'Height_Scale':1,'Head_Ratio':1,'Muscle_Girth':0,'Arm_Length':1,'Leg_Length':1,
      'Shoulder_Width':1,'IK_FK_Arm_L':0,'IK_FK_Arm_R':0,'IK_FK_Leg_L':0,'IK_FK_Leg_R':0,
      'IK_Stretch':0.05,'Finger_Curl_L':0,'Finger_Curl_R':0,'Jaw_Open':0,'Blink':0}
    for k,v in defaults.items(): params[k]=v
def look_at(loc, target=(0,0,0.95)):
    cam.location=loc
    cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def shot(name, action=None, cam_loc=(1.7,-4.3,1.5), cam_rot=None, frame=1):
    arm.animation_data.action=bpy.data.actions[action] if action else None; params.animation_data.action=bpy.data.actions[action+'_Params'] if action else None
    scene.frame_set(frame); arm.update_tag(); params.update_tag(); bpy.context.view_layer.update()
    look_at(cam_loc)
    scene.render.filepath=os.path.join(ROOT,'screenshots',name+'.png')
    bpy.ops.render.render(write_still=True); print('RENDERED',name)
shot('01_wave_pose','POSE_Wave_Smile')
shot('02_t_pose','POSE_T_Pose',(0,-4.6,1.45))
shot('03_hero_muscle','POSE_Hero_Muscle',(1.5,-4.2,1.5))
shot('04_squat','POSE_Squat',(2.2,-3.8,1.25))
shot('05_ik_demo','POSE_IK_Demo',(-1.9,-4.2,1.5))
# face close-up: facial pose, camera near head
arm.animation_data.action=bpy.data.actions['POSE_Facial_Expression']; params.animation_data.action=bpy.data.actions['POSE_Facial_Expression_Params']; scene.frame_set(1)
look_at((0.45,-1.05,1.78),(0,0,1.68)); cam.data.lens=55
scene.render.filepath=os.path.join(ROOT,'screenshots','06_face_closeup.png')
bpy.ops.render.render(write_still=True); print('RENDERED face')
cam.data.lens=42
# proportion variants sheet frames
for name, props in [('07_tall_bighead',{'Height_Scale':1.18,'Head_Ratio':1.45}),
                    ('08_short_slim',{'Height_Scale':0.82,'Head_Ratio':0.85,'Muscle_Girth':-0.6})]:
    arm.animation_data.action=bpy.data.actions['POSE_T_Pose']; params.animation_data.action=None  # variant props set manually below
    scene.frame_set(1)
    for k,v in props.items(): params[k]=v
    arm.update_tag(); params.update_tag(); bpy.context.view_layer.update()
    look_at((0,-4.8,1.45))
    scene.render.filepath=os.path.join(ROOT,'screenshots',name+'.png')
    bpy.ops.render.render(write_still=True); print('RENDERED',name)
# walk MP4
arm.animation_data.action=bpy.data.actions['ANIM_Walk_Cycle']; params.animation_data.action=bpy.data.actions['ANIM_Walk_Cycle_Params']
scene.frame_start=1; scene.frame_end=33; scene.render.fps=24
scene.render.resolution_x=480; scene.render.resolution_y=600
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'; scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.constant_rate_factor='MEDIUM'; scene.render.ffmpeg.ffmpeg_preset='GOOD'
look_at((1.7,-4.3,1.5))
scene.render.filepath=os.path.join(ROOT,'walk_cycle.mp4')
bpy.ops.render.render(animation=True); print('RENDERED walk mp4')
