# -*- coding: utf-8 -*-
"""국제 음성 기호와 한글 대조표 문제집 생성기.

출처: 외래어 표기법 [표 1] 국제 음성 기호와 한글 대조표
      (문화체육관광부 고시 제2017-14호, 2017. 3. 28. 시행, 국립국어원 한국어 어문 규범)
      https://korean.go.kr/kornorms/regltn/regltnView.do?regltn_code=0003

표의 모든 칸을 문항으로 만든다.
  - 자음 27개 x (모음 앞 / 자음 앞 또는 어말) = 54문항
  - 반모음 3개, 모음 19개 = 22문항
출력: Workbook_Public_Samples/국제음성기호/국제음성기호_문제집.html, cover.png
"""
import html
import os
import random
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "Workbook_Public_Samples", "국제음성기호")
FILE_NAME = "국제음성기호_문제집.html"
TITLE = "국제 음성 기호와 한글 대조표"
DESC = (
    "국립국어원 외래어 표기법 [표 1] 국제 음성 기호와 한글 대조표의 내용을 모두 담은 객관식 문제집입니다. "
    "국제 음성 기호를 보고 외래어 표기법에 따라 한글로 어떻게 적는지 고릅니다. "
    "(출처: 문화체육관광부 고시 제2017-14호)"
)

STAR = "표의 * 표시: [j], [w]의 '이'와 '오, 우', 그리고 [ɲ]의 '니'는 모음과 결합할 때 제3장 표기 세칙에 따릅니다."

# (기호, 모음 앞, 자음 앞 또는 어말, 소리 설명)
CONSONANTS = [
    ("p", "ㅍ", "ㅂ, 프", "두 입술을 닫았다가 터뜨리는 무성 파열음입니다."),
    ("b", "ㅂ", "브", "두 입술을 닫았다가 터뜨리는 유성 파열음으로, [p]의 짝입니다."),
    ("t", "ㅌ", "ㅅ, 트", "혀끝을 윗잇몸에 댔다가 떼는 무성 파열음입니다."),
    ("d", "ㄷ", "드", "혀끝을 윗잇몸에 댔다가 떼는 유성 파열음으로, [t]의 짝입니다."),
    ("k", "ㅋ", "ㄱ, 크", "혀 뒤쪽을 여린입천장에 댔다가 떼는 무성 파열음입니다."),
    ("g", "ㄱ", "그", "혀 뒤쪽을 여린입천장에 댔다가 떼는 유성 파열음으로, [k]의 짝입니다."),
    ("f", "ㅍ", "프", "윗니를 아랫입술에 대고 내는 무성 마찰음입니다."),
    ("v", "ㅂ", "브", "윗니를 아랫입술에 대고 내는 유성 마찰음으로, [f]의 짝입니다."),
    ("θ", "ㅅ", "스", "혀끝을 윗니와 아랫니 사이에 두고 내는 무성 마찰음입니다(영어 think의 th)."),
    ("ð", "ㄷ", "드", "혀끝을 윗니와 아랫니 사이에 두고 내는 유성 마찰음입니다(영어 this의 th)."),
    ("s", "ㅅ", "스", "혀끝을 윗잇몸 가까이 두고 내는 무성 마찰음입니다."),
    ("z", "ㅈ", "즈", "혀끝을 윗잇몸 가까이 두고 내는 유성 마찰음으로, [s]의 짝입니다."),
    ("ʃ", "시", "슈, 시", "혀를 [s]보다 조금 뒤에 두고 내는 무성 마찰음입니다(영어 she의 sh)."),
    ("ʒ", "ㅈ", "지", "[ʃ]와 같은 자리에서 내는 유성 마찰음입니다(영어 vision의 s)."),
    ("ʦ", "ㅊ", "츠", "[t]와 [s]를 한 번에 붙여 내는 무성 파찰음입니다(독일어 Zeit의 z)."),
    ("ʣ", "ㅈ", "즈", "[d]와 [z]를 한 번에 붙여 내는 유성 파찰음으로, [ʦ]의 짝입니다."),
    ("ʧ", "ㅊ", "치", "[t]와 [ʃ]를 한 번에 붙여 내는 무성 파찰음입니다(영어 church의 ch)."),
    ("ʤ", "ㅈ", "지", "[d]와 [ʒ]를 한 번에 붙여 내는 유성 파찰음으로, [ʧ]의 짝입니다(영어 jump의 j)."),
    ("m", "ㅁ", "ㅁ", "두 입술을 닫고 코로 내는 비음입니다."),
    ("n", "ㄴ", "ㄴ", "혀끝을 윗잇몸에 대고 코로 내는 비음입니다."),
    ("ɲ", "니", "뉴", "혓바닥을 센입천장에 대고 코로 내는 비음입니다(에스파냐어 ñ, 프랑스어 gn)."),
    ("ŋ", "ㅇ", "ㅇ", "혀 뒤쪽을 여린입천장에 대고 코로 내는 비음입니다(영어 sing의 ng)."),
    ("l", "ㄹ, ㄹㄹ", "ㄹ", "혀끝을 윗잇몸에 대고 혀 양옆으로 소리를 내보내는 설측음입니다."),
    ("r", "ㄹ", "르", "혀끝을 떨거나 말아서 내는 소리입니다."),
    ("h", "ㅎ", "흐", "목청 사이로 숨을 내보내는 무성 마찰음입니다."),
    ("ç", "ㅎ", "히", "혓바닥을 센입천장 가까이 두고 내는 무성 마찰음입니다(독일어 ich의 ch)."),
    ("x", "ㅎ", "흐", "혀 뒤쪽을 여린입천장 가까이 두고 내는 무성 마찰음입니다(독일어 Bach의 ch)."),
]

SEMIVOWELS = [
    ("j", "이", "혓바닥을 센입천장 쪽으로 올렸다가 뒤 모음으로 이어지는 반모음입니다(영어 yes의 y)."),
    ("ɥ", "위", "입술을 둥글게 하고 [j]처럼 내는 반모음입니다(프랑스어 huit의 u)."),
    ("w", "오, 우", "입술을 둥글게 오므렸다가 뒤 모음으로 이어지는 반모음입니다(영어 we의 w)."),
]

VOWELS = [
    ("i", "이", "혀를 높고 앞쪽에 두는 모음입니다."),
    ("y", "위", "[i]의 혀 위치에서 입술을 둥글게 오므린 모음입니다(독일어 ü, 프랑스어 u)."),
    ("e", "에", "혀를 조금 높고 앞쪽에 두는 모음입니다."),
    ("ø", "외", "[e]의 혀 위치에서 입술을 둥글게 한 모음입니다(독일어 ö, 프랑스어 eu)."),
    ("ɛ", "에", "[e]보다 입을 조금 더 벌린 모음입니다. 한글로는 [e]와 같이 '에'로 적습니다."),
    ("ɛ̃", "앵", "[ɛ]를 코로 울려 내는 비모음입니다(프랑스어 vin)."),
    ("œ", "외", "[ɛ]의 혀 위치에서 입술을 둥글게 한 모음입니다. 한글로는 [ø]와 같이 '외'로 적습니다."),
    ("œ̃", "욍", "[œ]를 코로 울려 내는 비모음입니다(프랑스어 un)."),
    ("æ", "애", "입을 크게 벌리고 혀를 앞쪽 낮게 두는 모음입니다(영어 cat의 a)."),
    ("a", "아", "입을 크게 벌리고 혀를 낮게 두는 앞쪽 모음입니다."),
    ("ɑ", "아", "입을 크게 벌리고 혀를 낮고 뒤쪽에 두는 모음입니다. 한글로는 [a]와 같이 '아'로 적습니다."),
    ("ɑ̃", "앙", "[ɑ]를 코로 울려 내는 비모음입니다(프랑스어 enfant의 an·en)."),
    ("ʌ", "어", "혀를 가운데보다 조금 뒤에 두고 짧게 내는 모음입니다(영어 cup의 u)."),
    ("ɔ", "오", "입을 둥글게 벌리고 혀를 뒤쪽에 두는 모음입니다."),
    ("ɔ̃", "옹", "[ɔ]를 코로 울려 내는 비모음입니다(프랑스어 bon의 on)."),
    ("o", "오", "[ɔ]보다 입을 덜 벌리고 입술을 둥글게 한 모음입니다. 한글로는 [ɔ]와 같이 '오'로 적습니다."),
    ("u", "우", "입술을 둥글게 오므리고 혀를 높고 뒤쪽에 두는 모음입니다."),
    ("ə", "어", "힘을 빼고 약하게 내는 가운데 모음(슈와)입니다. 표의 ** 표시: 독일어의 경우에는 '에', 프랑스어의 경우에는 '으'로 적습니다."),
    ("ɚ", "어", "[ə]에 r 소리가 섞인 모음입니다(미국 영어 teacher의 er)."),
]


def build_items():
    """(번호제목, 지문, 질문, 정답, 오답 후보 풀, 해설) 목록."""
    items = []
    pre = [c[1] for c in CONSONANTS]
    post = [c[2] for c in CONSONANTS]
    for sym, before, after, desc in CONSONANTS:
        s = f"[{sym}]"
        star = " " + STAR if sym == "ɲ" else ""
        items.append((
            f"{s} 자음 - 모음 앞",
            f"자음 {s}가 <strong>모음 앞</strong>에 올 때를 생각해 보세요.",
            f"외래어 표기법에서 자음 {s}가 모음 앞에 올 때 한글로 어떻게 적나요?",
            before, pre,
            f"{s}는 {desc} 외래어 표기법 [표 1]에서 {s}는 모음 앞에서 '{before}', 자음 앞 또는 어말에서 '{after}'로 적습니다.{star}",
        ))
        items.append((
            f"{s} 자음 - 자음 앞 또는 어말",
            f"자음 {s}가 <strong>자음 앞 또는 어말(단어 끝)</strong>에 올 때를 생각해 보세요.",
            f"외래어 표기법에서 자음 {s}가 자음 앞 또는 어말에 올 때 한글로 어떻게 적나요?",
            after, post,
            f"{s}는 {desc} 외래어 표기법 [표 1]에서 {s}는 모음 앞에서 '{before}', 자음 앞 또는 어말에서 '{after}'로 적습니다.{star}",
        ))
    semi_pool = [v[1] for v in SEMIVOWELS] + [v[1] for v in VOWELS]
    for sym, kor, desc in SEMIVOWELS:
        s = f"[{sym}]"
        star = " " + STAR if sym in ("j", "w") else ""
        items.append((
            f"{s} 반모음",
            f"반모음 {s}를 떠올려 보세요.",
            f"외래어 표기법에서 반모음 {s}는 한글로 어떻게 적나요?",
            kor, semi_pool,
            f"{s}는 {desc} 외래어 표기법 [표 1]에서 {s}는 '{kor}'로 적습니다.{star}",
        ))
    vowel_pool = [v[1] for v in VOWELS]
    for sym, kor, desc in VOWELS:
        s = f"[{sym}]"
        items.append((
            f"{s} 모음",
            f"모음 {s}를 떠올려 보세요.",
            f"외래어 표기법에서 모음 {s}는 한글로 어떻게 적나요?",
            kor, vowel_pool,
            f"{s}는 {desc} 외래어 표기법 [표 1]에서 {s}는 '{kor}'로 적습니다.",
        ))
    return items


def toggle(summary, inner):
    return f'<ul class="toggle"><li><details open=""><summary>{summary}</summary>{inner}</details></li></ul>'


def build_html(items):
    rng = random.Random(20261129)
    head = (
        '<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"/>'
        f"<title>{TITLE}</title><style>html{{-webkit-print-color-adjust:exact;}}*{{box-sizing:border-box;-webkit-print-color-adjust:exact;}}"
        "html,body{margin:0;padding:0;}@media only screen{body{margin:2em auto;max-width:900px;color:rgb(55,53,47);}}"
        'body{line-height:1.5;white-space:pre-wrap;font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;}'
        ".page-title{font-size:2.5rem;font-weight:700;margin-top:0;margin-bottom:0.75em;}details{margin:0.35em 0;}summary{cursor:pointer;}"
        ".indented{padding-left:1.5em;}.toggle{padding-inline-start:0em;list-style-type:none;}.toggle>li{list-style:none;}"
        ".toggle>li>details{padding-left:1.7em;}.toggle>li>details>summary{margin-left:-1.1em;}p{margin-top:0.5em;margin-bottom:0.5em;}"
        "strong{font-weight:600;}</style></head><body><article class=\"page sans\"><header>"
        f'<h1 class="page-title" dir="auto">{TITLE}</h1><p class="page-description" dir="auto">{html.escape(DESC)}</p></header><div class="page-body">'
    )
    parts = [head]
    answers = []
    # 정답 위치를 1~4에 고르게 배분
    slots = [i % 4 for i in range(len(items))]
    rng.shuffle(slots)
    for no, ((title, jimun, question, answer, pool, expl), slot) in enumerate(zip(items, slots), 1):
        wrong = sorted({p for p in pool if p != answer})
        wrong = rng.sample(wrong, 3)
        rng.shuffle(wrong)
        opts = wrong[:slot] + [answer] + wrong[slot:]
        answers.append(slot + 1)
        body = toggle("지문", f"<p>{jimun}</p>")
        bogi = "".join(toggle(str(i), f"<p>{html.escape(o)}</p>") for i, o in enumerate(opts, 1))
        body += toggle("질문", f"<p>{html.escape(question)}</p>" + toggle("보기", bogi)
                       + toggle("정답", f"<p>{slot + 1}</p>")
                       + toggle("해설", f"<p>{html.escape(expl)}</p>"))
        parts.append(
            '<details open=""><summary style="font-weight:600;font-size:1.25em;line-height:1.3;margin:0">'
            f"{no}. {html.escape(title)}</summary><div class=\"indented\">{body}</div></details>"
        )
    parts.append("</div></article></body></html>")
    return "".join(parts), answers


def make_cover(path):
    W = 1024
    navy = (38, 70, 110)
    img = Image.new("RGB", (W, W), (244, 240, 232))
    d = ImageDraw.Draw(img)
    F = "C:/Windows/Fonts/"
    kb = ImageFont.truetype(F + "malgunbd.ttf", 74)
    ks = ImageFont.truetype(F + "malgun.ttf", 38)
    ipa = ImageFont.truetype(F + "arial.ttf", 104)
    kor = ImageFont.truetype(F + "malgunbd.ttf", 56)
    d.rectangle([0, 0, W, 300], fill=navy)

    def center(text, font, y, fill):
        bb = d.textbbox((0, 0), text, font=font)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), text, font=font, fill=fill)

    center("국제 음성 기호와", kb, 62, (255, 255, 255))
    center("한글 대조표", kb, 160, (255, 255, 255))
    pairs = [("[θ]", "ㅅ"), ("[ʃ]", "시"), ("[ŋ]", "ㅇ"), ("[æ]", "애"), ("[ʌ]", "어"), ("[ʧ]", "치")]
    for i, (sy, ko) in enumerate(pairs):
        x = 70 + (i % 3) * 300
        y = 340 + (i // 3) * 200
        d.rounded_rectangle([x, y, x + 260, y + 170], radius=24, fill=(255, 255, 255), outline=navy, width=4)
        bb = d.textbbox((0, 0), sy, font=ipa)
        d.text((x + 20 - bb[0], y + 85 - (bb[3] - bb[1]) / 2 - bb[1]), sy, font=ipa, fill=navy)
        bb = d.textbbox((0, 0), ko, font=kor)
        d.text((x + 240 - bb[2], y + 85 - (bb[3] - bb[1]) / 2 - bb[1]), ko, font=kor, fill=(190, 90, 60))
    center("자음 · 반모음 · 모음 76문항", ks, 790, navy)
    center("국립국어원 외래어 표기법 [표 1] 기준", ks, 856, (110, 100, 90))
    img.save(path, optimize=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    items = build_items()
    doc, answers = build_html(items)
    out = os.path.join(OUT_DIR, FILE_NAME)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    make_cover(os.path.join(OUT_DIR, "cover.png"))
    print("저장:", out, "| 문항:", len(items), "| 정답 분포:", dict(sorted(Counter(answers).items())))


if __name__ == "__main__":
    main()
