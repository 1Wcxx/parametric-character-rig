# Parametric Reusable Character Rig (Blender)

An original, fully editable Blender character Rig built as a parametric /
reusable professional system. Open `parametric_character_rig.blend` and pose,
reshape, or re-proportion the character from the custom properties on the
`Rig_Parameters` control object — no modifier is applied and nothing is baked.

- **Blender version:** 4.0.2 (built and validated headlessly)
- **Contains:** Rig + animation + shape keys + drivers. No simulation, no
  Geometry Nodes, no external textures/assets (all materials are procedural
  Principled BSDF colors, packed in the .blend).
- **Source / licence:** 100% original geometry and Python code created for
  this delivery. Released under CC0 1.0 (see `LICENSE`), which permits use
  for internal evaluation, AI model training/evaluation, analysis, and
  adaptation into derived tasks.

## What is inside

| System | Detail |
|---|---|
| Mesh | One segmented stylized humanoid mesh (`Character_Mesh`), vertex-grouped per body part, smooth shaded, Armature modifier **not applied** |
| Body bones | root, hips, spine, chest, neck, head, clavicles, upper/forearm, hand, thigh, shin, foot, toe |
| Facial bones | jaw, brow.L/R, eyelid.L/R, cheek.L/R (weighted facial vertex groups) |
| Fingers | 5 fingers x 3 joints x 2 hands = 30 finger bones, plus `Finger_Curl_L/R` drivers |
| FK/IK blend | Arms and legs: IK constraint (chain 2) with pole targets (`pole_elbow`, `pole_knee`) and stretch; `IK_FK_Arm_L/R`, `IK_FK_Leg_L/R` blend 0=FK .. 1=IK. Foot copies IK control rotation when IK is on |
| Proportion drivers | `Height_Scale`, `Head_Ratio` (head-body ratio), `Muscle_Girth` (-1 slim .. 1 muscular, shape keys + bone girth), `Arm_Length`, `Leg_Length`, `Shoulder_Width`, `IK_Stretch` |
| Face drivers | `Jaw_Open`, `Blink` |
| Pose library | Actions `POSE_T_Pose`, `POSE_Wave_Smile`, `POSE_Squat`, `POSE_Hero_Muscle`, `POSE_Facial_Expression`, `POSE_IK_Demo` |
| Animation | `ANIM_Walk_Cycle`, 33 frames @ 24 fps, looping; preview in `walk_cycle.mp4` |
| Controls | Custom bone shapes (cube=IK, sphere=pole, ring=root/hips), bone collections `DEF_Body`, `DEF_Face`, `DEF_Fingers`, `CTRL_IK`, `CTRL_Body` |
| Stage | Ground, backdrop, 3-point lighting, camera — ready to render |

## How to use

1. Open the .blend, select `Character_Rig`, go to Pose Mode.
2. Parametric controls: Object Properties > Custom Properties on
   `Rig_Parameters` (empty axes object beside the character) (Height_Scale, Head_Ratio, Muscle_Girth, IK_FK_*, ...).
3. Poses: Dope Sheet > Action Editor, pick a `POSE_*` action, (pose-library style action library)
4. IK: set `IK_FK_Arm_L` to 1, move `ik_hand.L`; aim the elbow with
   `pole_elbow.L`. Blend back to 0 for pure FK.
5. Rebuild from scratch: `blender -b --factory-startup -noaudio --python scripts/build_rig.py`

## Files

- `parametric_character_rig.blend` — the deliverable
- `scripts/build_rig.py` — full reproducible build script
- `scripts/validate_rig.py` — headless validation (writes `validation.json`)
- `scripts/render_previews.py` — regenerates screenshots + `walk_cycle.mp4`
- `screenshots/` — 8 preview renders (poses, IK, face close-up, proportions)
- `walk_cycle.mp4` — walk-cycle preview
- `validation.log` / `validation.json` — real validation command output
- `LICENSE` — CC0 1.0

## Example verifiable tasks that can be derived

- "Set Muscle_Girth to 1 and Head_Ratio to 0.9, render the hero pose" —
  checkable via shape-key value / bone scale / render.
- "Blend the left arm to IK and move ik_hand.L to (x,y,z)" — checkable via
  evaluated hand-bone head position.
- "Apply POSE_Squat and report thigh rotation" — checkable from the action.

## Repository layout / restoring binary files

This public repository contains every deliverable file. Text files
(README, LICENSE, scripts/, validation logs) are stored directly.
Binary files (`parametric_character_rig.blend`, `walk_cycle.mp4`,
`screenshots/*.png`) are stored as `archive/delivery-binaries.zip.b64.part*`
(base64 parts of one zip) because the upload channel only accepts UTF-8
text. To restore them byte-for-byte:

```bash
python3 restore_binaries.py
sha256sum -c MANIFEST.sha256   # optional integrity check
```

Alternatively rebuild the .blend from source:
`blender -b --factory-startup -noaudio --python scripts/build_rig.py`
