# -*- coding: utf-8 -*-
"""데모 미디어 렌더: 지문자·지숫자 정지 PNG, 어휘·지문자 연속 프레임 PNG
사용법: sh run_blender.sh demo_character.blend render_demo.py -- [항목...]
결과: frames/<이름>/ (이후 make_media.py가 WebP로 변환)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import signlib as L  # noqa: E402
import signs as S  # noqa: E402

FRAMES = os.path.join(HERE, "frames")
RES = 600
STEP = 2       # 24fps 타임라인을 2프레임 간격으로 렌더 → 12fps

STILLS = {
    "jamo_g": "ㄱ", "jamo_n": "ㄴ", "jamo_d": "ㄷ", "jamo_s": "ㅅ", "jamo_ng": "ㅇ",
    "jamo_a": "ㅏ", "jamo_o": "ㅗ", "jamo_u": "ㅜ", "jamo_i": "ㅣ", "jamo_h": "ㅎ",
    "num_1": "1", "num_2": "2", "num_5": "5",
}
SPELL = {"spell_oi": "ㅇㅗㅇㅣ"}

only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def want(name):
    return not only or name in only


L.setup_scene(res=RES)
scene = bpy.context.scene

for name, ch in STILLS.items():
    if not want(name):
        continue
    L.clear_anim()
    S.still_jamo(ch)
    os.makedirs(FRAMES, exist_ok=True)
    L.render_still(os.path.join(FRAMES, name + ".png"))

anims = {k: (lambda c=c: S.fingerspell(c)) for k, c in SPELL.items()}
anims.update({"word_" + k: v for k, v in S.WORDS.items()})
for name, fn in anims.items():
    if not want(name):
        continue
    L.clear_anim()
    scene.frame_set(0)
    end = fn()
    folder = os.path.join(FRAMES, name)
    for old in os.listdir(folder) if os.path.isdir(folder) else []:
        os.remove(os.path.join(folder, old))
    L.render_frames(folder, 0, end - STEP, STEP)   # 마지막(=처음과 같은 휴식 자세) 프레임은 반복 재생 시 겹치므로 제외
    print("ANIM", name, "frames", end)
