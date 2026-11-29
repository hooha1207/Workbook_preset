# -*- coding: utf-8 -*-
"""한국수어 손 모양(수형)·손 방향(수향) 라이브러리

근거: 국립국어원 한국수어사전 수형 설명 (reference_sldict.md)
사전 손가락 번호: 1지=검지, 2지=중지, 3지=약지, 4지=소지, 5지=엄지

방향은 월드 좌표 기준(캐릭터는 -Y를 바라봄):
  밖(상대 쪽)=-Y, 안(수어자 쪽)=+Y, 수어자 왼쪽=+X, 수어자 오른쪽=-X, 위=+Z
"""

OUT = (0, -1, 0)
IN = (0, 1, 0)
LEFT = (1, 0, 0)
RIGHT = (-1, 0, 0)
UP = (0, 0, 1)
DOWN = (0, 0, -1)

# 손가락 상태: 마디별 굽힘 각도(도). 엄지는 마디별 (x, y, z) 회전.
EXT = (0, 0, 0)
CURL = (75, 95, 70)
HALF = (35, 45, 35)
HOOK = (10, 85, 70)        # ㅁ: 손끝만 갈고리처럼 구부림

THUMB = {
    "fist": ((40, 0, -5), (25, 0, 0), (35, 0, 0)),     # 주먹 쥘 때 검지·중지 위를 덮음
    "tuck": ((55, 0, 10), (40, 0, 0), (40, 0, 0)),     # 손바닥 안으로 접음
    "out": ((-30, 0, 0), (0, 0, 0), (0, 0, 0)),        # 바깥으로 벌려 폄
    "up": ((-30, 0, 60), (0, 0, 0), (0, 0, 0)),        # 곧게 세워 폄
    "half": ((10, 0, 0), (25, 0, 0), (25, 0, 0)),
    "flat": ((25, 0, 35), (10, 0, 0), (0, 0, 0)),      # 편 손: 검지 옆에 붙임
    "circle": ((10, 30, 20), (30, 0, 0), (30, 0, 0)),   # 검지 끝과 맞대 동그라미(끝 간격 4.5mm로 최적화)
}

SPREAD = {"f_index": -9, "f_middle": 3, "f_ring": 10, "f_pinky": 16}


def shape(index=CURL, middle=CURL, ring=CURL, pinky=CURL, thumb="fist", spread=()):
    """spread: 벌릴 손가락 이름들(예: ('f_index', 'f_middle'))"""
    return {
        "f_index": index, "f_middle": middle, "f_ring": ring, "f_pinky": pinky,
        "thumb": thumb, "spread": tuple(spread),
    }


V2 = ("f_index", "f_middle")
V3 = ("f_index", "f_middle", "f_ring")
V4 = ("f_index", "f_middle", "f_ring", "f_pinky")
IP = ("f_index", "f_pinky")
IMP = ("f_index", "f_middle", "f_pinky")

SHAPES = {
    "fist": shape(),
    "flat": shape(EXT, EXT, EXT, EXT, thumb="flat"),
    "flat_tuck": shape(EXT, EXT, EXT, EXT, thumb="tuck"),
    "1": shape(index=EXT),
    "1_5": shape(index=EXT, thumb="out"),
    "1_2": shape(index=EXT, middle=EXT, spread=V2),
    "1_2_5": shape(index=EXT, middle=EXT, thumb="out", spread=V2),
    "1_2_3": shape(index=EXT, middle=EXT, ring=EXT, spread=V3),
    "1_2_3_close": shape(index=EXT, middle=EXT, ring=EXT, spread=("f_index",)),
    "1_2_3_5": shape(index=EXT, middle=EXT, ring=EXT, thumb="out", spread=V3),
    "1_2_3_4": shape(EXT, EXT, EXT, EXT, thumb="tuck", spread=V4),
    "1_2_3_4_close": shape(EXT, EXT, EXT, EXT, thumb="tuck"),
    "4": shape(pinky=EXT),
    "5": shape(thumb="up"),
    "1_4": shape(index=EXT, pinky=EXT, spread=IP),
    "1_2_4": shape(index=EXT, middle=EXT, pinky=EXT, spread=IMP),
    "hook_1_2": shape(index=HOOK, middle=HOOK),
    "half_all": shape(HALF, HALF, HALF, HALF, thumb="half", spread=V4),
    "circle": shape(index=(35, 50, 35), middle=EXT, ring=EXT, pinky=EXT, thumb="circle", spread=V4),
    "k": shape(index=HALF, middle=EXT, thumb="out"),
}

# 지문자: (수형, 손끝 방향, 손바닥 방향, 옮김)   옮김 'right' = 오른쪽으로 한 번 옮김(된소리)
JAMO = {
    "ㄱ": ("1_5", DOWN, IN, None),
    "ㄴ": ("1_5", LEFT, IN, None),
    "ㄷ": ("1_2", LEFT, IN, None),
    "ㄹ": ("1_2_3", LEFT, IN, None),
    "ㅁ": ("hook_1_2", UP, OUT, None),
    "ㅂ": ("1_2_3_4_close", UP, OUT, None),
    "ㅅ": ("1_2", DOWN, IN, None),
    "ㅇ": ("circle", UP, (-0.5, -1, 0), None),   # 고리 구멍이 상대에게 보이도록 살짝 돌림
    "ㅈ": ("1_2_5", DOWN, IN, None),
    "ㅊ": ("1_2_3_5", DOWN, IN, None),
    "ㅋ": ("k", DOWN, IN, None),
    "ㅌ": ("1_2_3_close", LEFT, IN, None),
    "ㅍ": ("half_all", UP, OUT, None),
    "ㅎ": ("5", UP, OUT, None),
    "ㄲ": ("1_5", DOWN, IN, "right"),
    "ㄸ": ("1_2", LEFT, IN, "right"),
    "ㅃ": ("1_2_3_4_close", UP, OUT, "right"),
    "ㅆ": ("1_2", DOWN, IN, "right"),
    "ㅉ": ("1_2_5", DOWN, IN, "right"),
    "ㅏ": ("1", UP, OUT, None),
    "ㅑ": ("1_2", UP, OUT, None),
    "ㅓ": ("1", OUT, LEFT, None),
    "ㅕ": ("1_2", OUT, LEFT, None),
    "ㅗ": ("1", UP, IN, None),
    "ㅛ": ("1_2", UP, IN, None),
    "ㅜ": ("1", DOWN, IN, None),
    "ㅠ": ("1_2", DOWN, IN, None),
    "ㅡ": ("1", LEFT, IN, None),
    "ㅣ": ("4", UP, OUT, None),
    "ㅐ": ("1_4", UP, OUT, None),
    "ㅒ": ("1_2_4", UP, OUT, None),
    "ㅔ": ("1_4", OUT, LEFT, None),
    "ㅖ": ("1_2_4", OUT, LEFT, None),
    "ㅚ": ("1_4", UP, IN, None),
    "ㅟ": ("1_4", DOWN, IN, None),
    "ㅢ": ("1_4", LEFT, IN, None),
}

# 지숫자
NUMBERS = {
    "1": ("1", UP, OUT, None),
    "2": ("1_2", UP, OUT, None),
    "3": ("1_2_3", UP, OUT, None),
    "4": ("1_2_3_4", UP, OUT, None),
    "5": ("thumb_side", UP, OUT, None),
}
# 5: 손등이 안으로 향한 주먹에서 엄지를 펴서 눕힘(엄지가 수어자 왼쪽을 향함)
SHAPES["thumb_side"] = shape(thumb="out")
