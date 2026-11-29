# -*- coding: utf-8 -*-
"""Rigify 캐릭터 수어 포즈·렌더 공용 라이브러리 (Blender 안에서 import)

Rigify 표준 제어 본 이름만 사용하므로, 나중에 다른 Rigify 캐릭터로 바꿔도
RIG_NAME만 맞추면 그대로 동작한다.
"""
import math
import os

import bpy
from mathutils import Euler, Matrix, Vector

RIG_NAME = "Sora.rig"
FINGERS = ("thumb", "f_index", "f_middle", "f_ring", "f_pinky")


def rig():
    return bpy.data.objects[RIG_NAME]


def pb(name):
    return rig().pose.bones[name]


# ---------------------------------------------------------------- 씬

def setup_scene(res=600, bg=(0.86, 0.90, 0.95)):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.fps = 24

    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bgnode = world.node_tree.nodes.get("Background")
    bgnode.inputs[0].default_value = (*bg, 1.0)
    bgnode.inputs[1].default_value = 1.0

    head = rig().matrix_world @ pb("head").head
    top = max((o.matrix_world @ Vector(c)).z for o in bpy.data.objects
              if o.type == "MESH" and o.visible_get() and o.name.startswith("Sora.")
              for c in o.bound_box)
    # 카메라: 정면(캐릭터는 -Y를 바라봄). 허리~머리 위 여백까지 담는 상반신 구도
    frame_h = 0.74
    center_z = top + 0.06 - frame_h / 2
    cam_data = bpy.data.cameras.get("SignCam") or bpy.data.cameras.new("SignCam")
    cam_data.lens = 85
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 36
    dist = frame_h * cam_data.lens / cam_data.sensor_height
    cam = bpy.data.objects.get("SignCam") or bpy.data.objects.new("SignCam", cam_data)
    if cam.name not in scene.collection.objects:
        scene.collection.objects.link(cam)
    target = Vector((0.0, 0.0, center_z))
    cam.location = Vector((0.0, -dist, center_z))
    cam.rotation_euler = (math.radians(90), 0.0, 0.0)
    scene.camera = cam

    def area(name, loc, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
        if lo.name not in scene.collection.objects:
            scene.collection.objects.link(lo)
        lo.location = loc
        direction = Vector((0.0, 0.0, head.z)) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    area("Key", (-1.0, -1.6, head.z + 0.5), 45, 1.5, (1.0, 0.96, 0.92))
    area("Fill", (1.2, -1.5, head.z), 18, 2.0, (0.92, 0.96, 1.0))
    area("Rim", (0.5, 1.2, head.z + 0.7), 40, 1.0)

    style_clothes()


def style_clothes(color=(0.035, 0.05, 0.09)):
    """수어 영상 관례: 손이 잘 보이도록 짙은 단색 상의(로고 제거)"""
    mat = bpy.data.materials.get("SignShirt") or bpy.data.materials.new("SignShirt")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    for o in bpy.data.objects:
        if o.type == "MESH" and "casualsuit" in o.name:
            o.data.materials.clear()
            o.data.materials.append(mat)


# ---------------------------------------------------------------- 포즈

def reset_pose():
    for b in rig().pose.bones:
        b.location = (0, 0, 0)
        b.rotation_mode = b.rotation_mode
        if b.rotation_mode == "QUATERNION":
            b.rotation_quaternion = (1, 0, 0, 0)
        else:
            b.rotation_euler = (0, 0, 0)
        b.scale = (1, 1, 1)


def set_rot(name, x=0.0, y=0.0, z=0.0):
    """제어 본의 로컬 회전(도)"""
    b = pb(name)
    e = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ")
    if b.rotation_mode == "QUATERNION":
        b.rotation_quaternion = e.to_quaternion()
    else:
        b.rotation_euler = e


def use_ik(side, ik=True):
    pb(f"upper_arm_parent.{side}")["IK_FK"] = 0.0 if ik else 1.0


def update():
    bpy.context.view_layer.update()


def bone_world(name, tail=False):
    b = pb(name)
    return rig().matrix_world @ (b.tail if tail else b.head)


def place_hand_ik(side, world_loc, rot_euler_deg=None):
    """hand_ik 제어 본을 월드 좌표에 배치. rot_euler_deg는 월드 기준 손 방향(도)."""
    r = rig()
    b = pb(f"hand_ik.{side}")
    update()
    m = b.matrix.copy()
    if rot_euler_deg is not None:
        rot = Euler([math.radians(a) for a in rot_euler_deg], "XYZ").to_matrix().to_4x4()
        m = (r.matrix_world.inverted().to_3x3().to_4x4() @ rot)
    m.translation = r.matrix_world.inverted() @ Vector(world_loc)
    b.matrix = m
    update()


def orient_hand(side, world_loc, finger_dir, palm_dir):
    """손목을 world_loc에 두고, 손가락이 finger_dir, 손바닥이 palm_dir(월드)을 향하게 한다.
    Rigify 손 본: Y=손가락 방향, Z=엄지 쪽, 손바닥 법선 = -X(오른손) / +X(왼손)."""
    y = Vector(finger_dir).normalized()
    n = Vector(palm_dir)
    n = (n - n.dot(y) * y).normalized()
    x = -n if side == "R" else n
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(world_loc)
    r = rig()
    update()
    pb(f"hand_ik.{side}").matrix = r.matrix_world.inverted() @ m
    update()


def curl_finger(side, finger, amount, spread=0.0):
    """amount: 0=펴짐, 1=완전히 굽힘. 마디 3개에 나눠 굽힘(로컬 X축)."""
    angles = (70, 90, 70) if finger != "thumb" else (20, 45, 50)
    for i, a in enumerate(angles, start=1):
        set_rot(f"{finger}.0{i}.{side}", x=a * amount, z=spread if i == 1 else 0.0)


# ---------------------------------------------------------------- 렌더

def render_closeup(path, center, size=0.22, res=400, side=False):
    """디버그용: 정면 카메라로 center 주변 size(m) 영역만 렌더"""
    scene = bpy.context.scene
    main = scene.camera
    cd = bpy.data.cameras.get("CloseCam") or bpy.data.cameras.new("CloseCam")
    cd.type = "ORTHO"
    cd.ortho_scale = size
    co = bpy.data.objects.get("CloseCam") or bpy.data.objects.new("CloseCam", cd)
    if co.name not in scene.collection.objects:
        scene.collection.objects.link(co)
    if side:   # 수어자 오른쪽에서 본 측면
        co.location = Vector(center) + Vector((-1.5, 0, 0))
        co.rotation_euler = (math.radians(90), 0, math.radians(-90))
    else:
        co.location = Vector(center) + Vector((0, -1.5, 0))
        co.rotation_euler = (math.radians(90), 0, 0)
    rx, ry = scene.render.resolution_x, scene.render.resolution_y
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.camera = co
    render_still(path)
    scene.camera = main
    scene.render.resolution_x, scene.render.resolution_y = rx, ry


def render_still(path):
    scene = bpy.context.scene
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- 수형·수향

def apply_shape(side, shape):
    from handshapes import SHAPES, THUMB, SPREAD
    if isinstance(shape, str):
        shape = SHAPES[shape]
    for f in ("f_index", "f_middle", "f_ring", "f_pinky"):
        spread = SPREAD[f] if f in shape["spread"] else 0.0
        for i, a in enumerate(shape[f], start=1):
            set_rot(f"{f}.0{i}.{side}", x=a, z=spread if i == 1 else 0.0)
    for i, rot in enumerate(THUMB[shape["thumb"]], start=1):
        set_rot(f"thumb.0{i}.{side}", *rot)


def signing_point(name="chest_r"):
    """수어 공간의 기준점(월드). 머리 본 위치 기준으로 계산"""
    h = bone_world("head")
    pts = {
        "spell": Vector((-0.12, -0.30, h.z - 0.10)),   # 지문자: 오른쪽 어깨 앞, 턱 높이
        "chest_r": Vector((-0.10, -0.28, h.z - 0.25)),
        "chest_l": Vector((0.10, -0.28, h.z - 0.25)),
    }
    return pts[name]


def pose_hand(side, shape, finger_dir, palm_dir, point, hand_len=0.085):
    """손 중심이 point에 오도록 손목을 배치하고 수형을 적용"""
    d = Vector(finger_dir).normalized()
    wrist = Vector(point) - d * hand_len
    use_ik(side, True)
    orient_hand(side, wrist, finger_dir, palm_dir)
    apply_shape(side, shape)


def rest_arm(side):
    """손을 내린 기본 자세(화면 아래로 빠짐)"""
    sx = -1 if side == "R" else 1
    use_ik(side, True)
    orient_hand(side, (sx * 0.20, -0.02, 0.62), (sx * 0.15, -0.1, -1), (-sx, 0.0, 0.0))
    apply_shape(side, "flat")
    for f in ("f_index", "f_middle", "f_ring", "f_pinky"):
        set_rot(f"{f}.01.{side}", x=15)
        set_rot(f"{f}.02.{side}", x=20)


# ---------------------------------------------------------------- 신체 기준점

def surface_point(x, z, offset=0.0):
    """정면에서 몸(옷 포함) 표면을 찾아 (x, 표면y - offset, z)를 돌려준다"""
    update()
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x, -1.0, z)), Vector((0, 1, 0)))
    y = loc.y if hit else -0.12
    return Vector((x, y - offset, z))


# ---------------------------------------------------------------- 애니메이션

ANIM_BONES = None


def _anim_bones():
    global ANIM_BONES
    if ANIM_BONES is None:
        names = []
        for s in ("L", "R"):
            names.append(f"hand_ik.{s}")
            for f in FINGERS:
                names += [f"{f}.0{i}.{s}" for i in (1, 2, 3)]
        names += ["head", "neck"]
        ANIM_BONES = [n for n in names if n in rig().pose.bones]
    return ANIM_BONES


def key_pose(frame):
    """현재 포즈를 frame에 키프레임으로 기록"""
    for n in _anim_bones():
        b = pb(n)
        b.keyframe_insert("location", frame=frame)
        if b.rotation_mode == "QUATERNION":
            b.keyframe_insert("rotation_quaternion", frame=frame)
        else:
            b.keyframe_insert("rotation_euler", frame=frame)


def clear_anim():
    r = rig()
    if r.animation_data:
        r.animation_data_clear()


def render_frames(folder, start, end, step=1):
    scene = bpy.context.scene
    os.makedirs(folder, exist_ok=True)
    for f in range(start, end + 1, step):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(folder, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- 표정(비수지)

def nudge(name, offset):
    """제어 본을 월드 기준 offset(m)만큼 옮김"""
    r = rig()
    b = pb(name)
    update()
    m = b.matrix.copy()
    m.translation = m.translation + r.matrix_world.inverted().to_3x3() @ Vector(offset)
    b.matrix = m
    update()


def smile(amount=1.0):
    """입꼬리를 살짝 올려 부드러운 인상"""
    for s, sx in (("L", 1), ("R", -1)):
        nudge(f"lip_end.{s}.001", (sx * 0.002 * amount, 0, 0.003 * amount))
