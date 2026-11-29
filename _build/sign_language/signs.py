# -*- coding: utf-8 -*-
"""수어 동작(어휘·지문자 연속) 키프레임 정의

각 함수는 키프레임을 기록하고 마지막 프레임 번호를 돌려준다.
근거: 국립국어원 한국수어사전 수형 설명·수형 사진 (reference_sldict.md)
"""
from mathutils import Vector

import handshapes as H
import signlib as L

HOLD = 10      # 수형 유지 프레임
MOVE = 7       # 수형 사이 전환 프레임
SMILE = 2.0    # 입꼬리 올림 정도(호감 가는 기본 표정)


def rest(frame):
    L.reset_pose()
    L.smile(SMILE)
    L.rest_arm("L")
    L.rest_arm("R")
    L.key_pose(frame)


def _jamo_pose(ch, point):
    shp, fd, pd, mv = (H.JAMO.get(ch) or H.NUMBERS[ch])
    L.pose_hand("R", shp, fd, pd, point)
    return mv


def fingerspell(chars):
    """지문자 연속 표현. 된소리는 수형을 만든 뒤 오른쪽으로 옮긴다."""
    f = 0
    rest(f)
    f += 10
    p = L.signing_point("spell")
    for ch in chars:
        L.rest_arm("L")
        mv = _jamo_pose(ch, p)
        L.key_pose(f)
        if mv == "right":
            f += 6
            _jamo_pose(ch, p + Vector((-0.07, 0, 0)))
            L.key_pose(f)
        f += HOLD
        L.key_pose(f)
        f += MOVE
    f += 4
    rest(f)
    return f


def still_jamo(ch):
    """정지 이미지용 포즈(키프레임 없음)"""
    L.reset_pose()
    L.smile(SMILE)
    L.rest_arm("L")
    _jamo_pose(ch, L.signing_point("spell"))


# ---------------------------------------------------------------- 어휘

def annyeong():
    """안녕하세요 [잘+머무르다]
    ① 주먹 쥔 왼팔을 가슴 앞에 가로로 두고 오른 손바닥으로 팔꿈치 쪽에서 손목 쪽으로 쓸어내림
    ② 두 주먹을 손등이 위로 가게 가슴 앞에 두고 함께 아래로 내림"""
    f = 0
    rest(f)
    h = L.bone_world("head")
    cz = h.z - 0.30
    # 왼팔: 주먹, 팔뚝이 수어자 오른쪽으로 가로놓이게
    left_fist = Vector((-0.06, -0.30, cz - 0.04))

    def left_arm():
        L.pose_hand("L", "fist", (-1, -0.15, -0.2), H.DOWN, left_fist)

    left_arm()
    L.update()
    elbow = L.bone_world("ORG-forearm.L")
    wrist = L.bone_world("ORG-hand.L")
    lift = Vector((0, -0.01, 0.055))
    start = elbow.lerp(wrist, 0.15) + lift
    end = wrist.lerp(elbow, 0.05) + lift + Vector((0, 0, -0.01))
    f += 12
    L.pose_hand("R", "flat", (1, -0.6, 0), H.DOWN, start)
    L.key_pose(f)
    f += 4
    L.key_pose(f)
    f += 12
    L.pose_hand("R", "flat", (1, -0.6, 0), H.DOWN, end)
    L.key_pose(f)
    # ② 두 주먹 내리기
    f += 9
    for s, sx in (("R", -1), ("L", 1)):
        L.pose_hand(s, "fist", (0, -1, 0), H.DOWN, Vector((sx * 0.13, -0.30, cz + 0.02)))
    L.key_pose(f)
    f += 4
    L.key_pose(f)
    f += 9
    for s, sx in (("R", -1), ("L", 1)):
        L.pose_hand(s, "fist", (0, -1, 0), H.DOWN, Vector((sx * 0.13, -0.29, cz - 0.10)))
    L.key_pose(f)
    f += 8
    L.key_pose(f)
    f += 12
    rest(f)
    return f


def gamsa():
    """감사합니다: 손바닥이 아래로 향한 왼 손등에, 손끝이 밖으로 향하게 모로 세운 오른손 새끼손가락 쪽 날을 두 번 댐"""
    f = 0
    rest(f)
    h = L.bone_world("head")
    cz = h.z - 0.36
    left_c = Vector((-0.01, -0.29, cz))

    def left_hand():
        L.pose_hand("L", "flat", H.RIGHT, H.DOWN, left_c)

    up = left_c + Vector((-0.02, -0.03, 0.12))
    touch = left_c + Vector((-0.02, -0.03, 0.055))
    f += 12
    left_hand()
    L.pose_hand("R", "flat", H.OUT, H.LEFT, up)
    L.key_pose(f)
    for _ in range(2):
        f += 5
        L.pose_hand("R", "flat", H.OUT, H.LEFT, touch)
        L.key_pose(f)
        f += 2
        L.key_pose(f)
        f += 5
        L.pose_hand("R", "flat", H.OUT, H.LEFT, up)
        L.key_pose(f)
    f += 6
    L.key_pose(f)
    f += 12
    rest(f)
    return f


def ireum():
    """이름: 검지와 엄지를 펴서 끝이 왼쪽을 향하게 하고 왼쪽 가슴에 옆면을 댐"""
    f = 0
    rest(f)
    h = L.bone_world("head")
    z = h.z - 0.27
    chest = L.surface_point(0.09, z, offset=0.035)
    away = chest + Vector((-0.03, -0.10, 0.0))
    palm = (0, 0.5, -1)
    f += 12
    L.pose_hand("R", "1_5", H.LEFT, palm, away)
    L.key_pose(f)
    f += 7
    L.pose_hand("R", "1_5", H.LEFT, palm, chest)
    L.key_pose(f)
    f += 14
    L.key_pose(f)
    f += 12
    rest(f)
    return f


def jota():
    """좋다(잘하다): 엄지를 세운 오른 주먹을 앞뒤로 두 번 움직임"""
    f = 0
    rest(f)
    h = L.bone_world("head")
    base = Vector((-0.12, -0.27, h.z - 0.24))
    fwd = base + Vector((0, -0.06, 0))
    f += 12
    L.pose_hand("R", "5", H.UP, H.LEFT, base)
    L.key_pose(f)
    for _ in range(2):
        f += 5
        L.pose_hand("R", "5", H.UP, H.LEFT, fwd)
        L.key_pose(f)
        f += 5
        L.pose_hand("R", "5", H.UP, H.LEFT, base)
        L.key_pose(f)
    f += 6
    L.key_pose(f)
    f += 12
    rest(f)
    return f


WORDS = {
    "annyeong": annyeong,
    "gamsa": gamsa,
    "ireum": ireum,
    "jota": jota,
}
