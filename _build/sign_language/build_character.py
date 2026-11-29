# -*- coding: utf-8 -*-
"""MPFB2(CC0)로 데모 수어 캐릭터를 만들고 Rigify 리그를 생성해 .blend로 저장
사용법: run_blender.sh build_character.py
"""
import os
import sys

import addon_utils
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_BLEND = os.path.join(HERE, "demo_character.blend")

addon_utils.enable("rigify", default_set=True, persistent=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True, persistent=True)

from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.rigservice import RigService  # noqa: E402

# 기본 씬 비우기
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("rigify", default_set=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)

human_info = HumanService._create_default_human_info_dict()
human_info["name"] = "Sora"
human_info["phenotype"].update({
    "gender": 0.0,       # 여성
    "age": 0.42,         # 20대 초중반
    "muscle": 0.5,
    "weight": 0.45,
    "proportions": 0.75,
    "height": 0.5,
    "cupsize": 0.45,
    "firmness": 0.5,
    "race": {"asian": 1.0, "caucasian": 0.0, "african": 0.0},
})
human_info["rig"] = "rigify.human"
human_info["eyes"] = "high-poly/high-poly.mhclo"
human_info["eyebrows"] = "eyebrow001/eyebrow001.mhclo"
human_info["eyelashes"] = "eyelashes02/eyelashes02.mhclo"
human_info["teeth"] = "teeth_base/teeth_base.mhclo"
human_info["tongue"] = "tongue01/tongue01.mhclo"
human_info["hair"] = "ponytail01/ponytail01.mhclo"
human_info["clothes"] = ["female_casualsuit02/female_casualsuit02.mhclo"]
human_info["skin_mhmat"] = "young_asian_female/young_asian_female.mhmat"
human_info["skin_material_type"] = "ENHANCED_SSS"
human_info["eyes_material_type"] = "MAKESKIN"

settings = HumanService.get_default_deserialization_settings()
basemesh = HumanService.deserialize_from_dict(human_info, settings)

metarig = basemesh.parent
print("METARIG:", metarig and metarig.name)
rig = RigService.generate_rigify_rig(metarig, name="Sora.rig", meta_rig_action="hide")
print("RIG:", rig and rig.name, "bones:", rig and len(rig.pose.bones))

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED", OUT_BLEND)
