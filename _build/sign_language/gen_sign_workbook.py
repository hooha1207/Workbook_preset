# -*- coding: utf-8 -*-
"""한국수어 문제집(데모) HTML 생성
사용법: python gen_sign_workbook.py
미디어는 make_media.py가 Workbook_Public_Samples/한국수어/media/에 만든 WebP를 사용한다.

앱 파서 규칙(diy_workbook import_export_service.dart):
- 최상위 <details> 하나 = 한 문제, 하위 토글은 반드시 <ul class="toggle"><li>로 감싼다
- 보기·정답·해설은 '질문' 토글 안에 둔다. 보기가 없으면 주관식(정답 <p> 문자열 일치)
- <h2> 등 섹션 제목은 앱에서 무시되므로 문제 제목에 [영역]을 붙인다
- 같은 미디어를 한 문제에서 두 번 쓰면 두 번 내려받으므로 해설에는 미디어를 다시 넣지 않는다
"""
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
WB_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "Workbook_Public_Samples", "한국수어")
OUT_PATH = os.path.join(WB_DIR, "한국수어_문제집.html")
SEED = 20261031

CSS = """@media only screen{body{margin:2em auto;max-width:900px;color:rgb(55,53,47);padding:0 1em;}}
body{line-height:1.5;white-space:pre-wrap;font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;}
.page-title{font-size:2.5rem;font-weight:700;margin-top:0;margin-bottom:0.5em;}
.page-description{font-size:1.05rem;color:rgb(80,80,80);margin-bottom:1.5em;}
h2.section-title{font-size:1.5rem;font-weight:700;border-bottom:2px solid rgb(55,53,47);padding-bottom:0.3em;margin-top:2em;}
details{margin:0.35em 0;}
summary{cursor:pointer;}
.indented{padding-left:1.5em;}
.toggle{padding-inline-start:0em;list-style-type:none;margin:0.2em 0;}
.toggle>li>details{padding-left:1.7em;}
.toggle>li>details>summary{margin-left:-1.1em;}
strong{font-weight:600;}
.sign-img{max-width:400px;width:100%;height:auto;border-radius:8px;border:1px solid #e0e0e0;display:block;margin:0.6em 0;background:#fff;}
.option-img{max-width:260px;width:100%;height:auto;border-radius:8px;border:1px solid #e0e0e0;display:block;margin:0.4em 0;background:#fff;}
.credit-list{font-size:0.85rem;color:#777;}"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def img(name, cls="sign-img", alt="수어 이미지"):
    return f'<img class="{cls}" src="media/{name}.webp" alt="{alt}"/>'


# ---------------------------------------------------------------- 문항 정의
# kind: "choice"(보기 글) / "image_choice"(보기 이미지) / "short"(주관식)
# 보기의 첫 번째 항목이 정답이며, 출력할 때 섞는다(fixed=True면 순서 유지).

Q = []


def q(section, title, passage, question, options, explain, kind="choice", answer=None, fixed=False):
    Q.append(dict(section=section, title=title, passage=passage, question=question,
                  options=options, explain=explain, kind=kind, answer=answer, fixed=fixed))


SEC_JAMO = "지문자"
SEC_NUM = "지숫자"
SEC_WORD = "기초 어휘"
SEC_KNOW = "수어 상식"

q(SEC_JAMO, "지문자 읽기 ①", img("jamo_g"),
  "그림의 지문자는 어떤 자음인가요?",
  ["ㄱ", "ㄴ", "ㅅ", "ㅈ"],
  "검지와 엄지만 편 손을 손등이 상대 쪽으로 가게 세우고, 검지 끝을 아래로 향하게 하면 <strong>ㄱ</strong>입니다. "
  "수어자 쪽에서 보면 엄지가 가로획, 검지가 세로획이 되어 글자 ㄱ의 모양과 같습니다.")

q(SEC_JAMO, "지문자 읽기 ②", img("jamo_n"),
  "그림의 지문자는 어떤 자음인가요?",
  ["ㄴ", "ㄱ", "ㄷ", "ㄹ"],
  "손 모양은 ㄱ과 같이 검지와 엄지만 폅니다. 다만 검지 끝이 수어자의 왼쪽(보는 사람의 오른쪽)을 향하고 엄지가 위로 서서 "
  "<strong>ㄴ</strong> 모양이 됩니다. ㄱ과 ㄴ은 손 모양이 같고 <strong>방향</strong>만 다릅니다.")

q(SEC_JAMO, "지문자 읽기 ③", img("jamo_s"),
  "그림의 지문자는 어떤 자음인가요?",
  ["ㅅ", "ㄷ", "ㅈ", "ㅛ"],
  "검지와 중지를 벌려 펴고, 손등이 상대 쪽을 향하게 하여 손끝을 아래로 내리면 <strong>ㅅ</strong>입니다. "
  "같은 손 모양으로 손끝을 수어자의 왼쪽으로 향하면 ㄷ, 엄지까지 펴면 ㅈ이 됩니다.")

q(SEC_JAMO, "지문자 읽기 ④", img("jamo_ng"),
  "그림의 지문자는 어떤 자음인가요?",
  ["ㅇ", "ㅁ", "ㅍ", "ㅎ"],
  "엄지와 검지 끝을 맞대어 동그라미를 만들고, 나머지 손가락은 펴서 손바닥이 상대 쪽을 향하게 세우면 <strong>ㅇ</strong>입니다. "
  "동그라미 자체가 글자 ㅇ을 닮았습니다.")

q(SEC_JAMO, "지문자 읽기 ⑤", img("jamo_o"),
  "그림의 지문자는 어떤 모음인가요?",
  ["ㅗ", "ㅏ", "ㅜ", "ㅓ"],
  "검지 하나만 펴서 위로 세우고 <strong>손등</strong>이 상대 쪽을 향하면 <strong>ㅗ</strong>입니다. "
  "같은 검지를 손바닥이 상대 쪽을 향하게 세우면 ㅏ, 손등을 상대 쪽으로 한 채 아래로 향하면 ㅜ입니다.")

q(SEC_JAMO, "지문자 읽기 ⑥", img("jamo_i"),
  "그림의 지문자는 어떤 모음인가요?",
  ["ㅣ", "ㅏ", "ㅐ", "ㅡ"],
  "<strong>새끼손가락</strong>만 펴서 위로 세우고 손바닥이 상대 쪽을 향하면 <strong>ㅣ</strong>입니다. "
  "검지와 새끼손가락을 함께 펴면 ㅐ가 됩니다(ㅏ에 ㅣ를 더한 모양).")

q(SEC_JAMO, "지문자 고르기", "",
  "모음 <strong>ㅜ</strong>를 나타낸 그림은 어느 것인가요?",
  ["jamo_u", "jamo_o", "jamo_a", "jamo_i"],
  "ㅜ는 검지 하나를 펴서 손등이 상대 쪽을 향하게 하고 손끝을 <strong>아래</strong>로 내립니다. "
  "검지가 위로 서 있으면 ㅏ(손바닥이 상대 쪽) 또는 ㅗ(손등이 상대 쪽), 새끼손가락이 서 있으면 ㅣ입니다.",
  kind="image_choice")

q(SEC_JAMO, "무엇이 다를까?", img("jamo_d") + img("jamo_s"),
  "위(ㄷ)와 아래(ㅅ) 지문자는 손 모양이 같습니다. 두 지문자를 구분하는 요소는 무엇인가요?",
  ["손끝의 방향(수향)", "손 모양(수형)", "손의 움직임(수동)", "표정(비수지 신호)"],
  "ㄷ과 ㅅ은 모두 검지와 중지를 벌려 편 같은 손 모양이고, 손등도 상대 쪽을 향합니다. "
  "ㄷ은 손끝이 수어자의 왼쪽, ㅅ은 손끝이 아래를 향한다는 <strong>방향(수향)</strong>만 다릅니다. "
  "수어에서는 손 모양·위치·움직임·방향·표정 가운데 하나만 달라져도 뜻이 달라집니다.")

q(SEC_JAMO, "지문자 단어 읽기", img("spell_oi"),
  "영상은 지문자로 한 단어를 표현한 것입니다. 어떤 단어인가요? (한글로 입력)",
  [], "ㅇ → ㅗ → ㅇ → ㅣ 순서로 표현했으므로 <strong>오이</strong>입니다. "
  "지문자는 받침까지 글자를 이루는 자모를 쓰는 순서대로 하나씩 보여 줍니다.",
  kind="short", answer="오이")

q(SEC_NUM, "지숫자 읽기 ①", img("num_2"),
  "그림의 지숫자는 몇인가요?",
  ["2", "3", "6", "7"],
  "검지와 중지를 펴서 손바닥이 상대 쪽을 향하게 세우면 <strong>2</strong>입니다. "
  "한국수어의 1~4는 검지부터 차례로 손가락을 하나씩 더 폅니다.")

q(SEC_NUM, "지숫자 읽기 ②", img("num_5"),
  "그림의 지숫자는 몇인가요?",
  ["5", "1", "6", "10"],
  "한국수어에서 <strong>5</strong>는 다섯 손가락을 모두 펴는 것이 아니라 <strong>엄지 하나</strong>를 펴서 옆으로 눕힙니다. "
  "6은 5(엄지)에 1(검지)을 더해 엄지와 검지를 폅니다.")

q(SEC_NUM, "같은 손 모양, 다른 뜻", img("jamo_a"),
  "그림의 손 모양은 지문자로 쓸 때와 지숫자로 쓸 때 각각 무엇을 나타내나요?",
  ["지문자 ㅏ / 지숫자 1", "지문자 ㅗ / 지숫자 1", "지문자 ㅣ / 지숫자 5", "지문자 ㅏ / 지숫자 5"],
  "검지 하나를 펴서 손바닥이 상대 쪽을 향하게 세운 모양은 지문자 <strong>ㅏ</strong>이면서 지숫자 <strong>1</strong>입니다. "
  "검지와 중지를 편 모양도 지문자 ㅑ와 지숫자 2가 같습니다. 어느 쪽인지는 앞뒤 맥락으로 구분합니다.",
  fixed=True)

q(SEC_WORD, "어휘 ①", img("word_annyeong"),
  "영상의 수어는 어떤 뜻인가요?",
  ["안녕하세요", "감사합니다", "미안합니다", "반갑습니다"],
  "주먹을 쥔 왼팔을 오른 손바닥으로 쓸어내린 다음, 두 주먹을 손등이 위로 가게 하여 가슴 앞에서 함께 내립니다. "
  "‘잘’과 ‘머무르다’를 이어 붙인 합성어로 <strong>안녕하세요</strong>를 뜻하며, 헤어질 때의 인사로도 씁니다.")

q(SEC_WORD, "어휘 ②", img("word_gamsa"),
  "영상의 수어는 어떤 뜻인가요?",
  ["감사합니다", "안녕하세요", "괜찮습니다", "축하합니다"],
  "손바닥을 아래로 향해 편 왼손 등 위에, 손끝이 앞을 향하게 세운 오른손 날(새끼손가락 쪽)을 두 번 댑니다. "
  "<strong>감사합니다·고맙다</strong>를 뜻합니다.")

q(SEC_WORD, "어휘 ③", img("word_ireum"),
  "영상의 수어는 어떤 뜻인가요?",
  ["이름", "나", "친구", "생일"],
  "검지와 엄지를 펴서 손끝이 왼쪽을 향하게 하고 왼쪽 가슴에 댑니다. 가슴에 단 이름표를 떠올리면 기억하기 쉽습니다. "
  "<strong>이름·성함</strong>을 뜻합니다.")

q(SEC_WORD, "어휘 고르기", "",
  "<strong>좋다(잘하다)</strong>를 나타낸 영상은 어느 것인가요?",
  ["word_jota", "word_gamsa", "word_ireum", "word_annyeong"],
  "엄지를 세운 주먹을 앞뒤로 두 번 움직이면 <strong>좋다·잘하다</strong>입니다. "
  "엄지만 세운 손 모양 자체는 지문자 ㅎ과 같으므로, 움직임까지 함께 봐야 합니다.",
  kind="image_choice")

q(SEC_KNOW, "한국수어의 날", "",
  "법으로 정한 ‘한국수어의 날’은 언제인가요?",
  ["2월 3일", "10월 9일", "11월 4일", "4월 20일"],
  "「한국수화언어법」이 제정된 2016년 2월 3일을 기념하여 <strong>매년 2월 3일</strong>을 한국수어의 날로 정했습니다(법 제17조). "
  "10월 9일은 한글날, 11월 4일은 한글 점자의 날, 4월 20일은 장애인의 날입니다.")

q(SEC_KNOW, "한국수어의 지위", "",
  "「한국수화언어법」 제2조는 한국수어를 대한민국 농인의 무엇이라고 정하고 있나요?",
  ["공용어", "보조 언어", "표준어", "제2 외국어"],
  "제2조 제1항은 한국수어가 대한민국 농인의 <strong>공용어</strong>라고 밝힙니다. "
  "제1조(목적)도 한국수어가 국어와 동등한 자격을 가진 농인의 고유한 언어임을 분명히 합니다.")

q(SEC_KNOW, "수어를 이루는 요소", "",
  "다음 중 수어의 뜻을 구별하는 요소(수어소)가 <strong>아닌</strong> 것은 무엇인가요?",
  ["소리의 높낮이", "손 모양(수형)", "손의 위치(수위)", "손의 방향(수향)"],
  "수어소에는 <strong>수형(손 모양)·수위(위치)·수동(움직임)·수향(방향)</strong>과 표정·고개 짓 같은 "
  "<strong>비수지 신호</strong>가 있습니다. 수어는 시각 언어이므로 소리는 뜻을 구별하지 않습니다.")

q(SEC_KNOW, "평서문과 의문문", "",
  "한국수어에서 손동작이 같은 [집에 가다]와 [집에 가니?]를 구분하는 방법은 무엇인가요?",
  ["눈썹을 올리고 눈을 크게 뜬다", "손 모양을 바꾼다", "같은 동작을 두 번 반복한다", "왼손으로 바꿔서 한다"],
  "예/아니요로 답하는 의문문은 손동작은 그대로 두고 <strong>눈썹을 올리고 눈을 크게 뜨는</strong> 등 "
  "얼굴 표정(비수지 신호)으로 나타냅니다. 표정이 문법 역할을 하는 것이 수어의 중요한 특징입니다.")


# ---------------------------------------------------------------- HTML

def toggle(label, inner):
    return f'<ul class="toggle"><li><details open=""><summary>{label}</summary>{inner}</details></li></ul>'


def build(num, item):
    rng = random.Random(f"{SEED}-{num}")
    opts_html = ""
    answer_html = ""
    if item["kind"] == "short":
        answer_html = f"<p>{esc(item['answer'])}</p>"
    else:
        options = list(item["options"])
        correct_value = options[0]
        if not item["fixed"]:
            rng.shuffle(options)
        correct = options.index(correct_value) + 1
        parts = []
        for i, o in enumerate(options, start=1):
            if item["kind"] == "image_choice":
                body = img(o, cls="option-img", alt=f"보기 {i}")
            else:
                body = f"<p>{esc(o)}</p>"
            parts.append(toggle(str(i), body))
        opts_html = toggle("보기", "".join(parts))
        answer_html = f"<p>{correct}</p>"

    passage = toggle("지문", item["passage"]) if item["passage"] else ""
    question = toggle("질문",
                      f"<p>{item['question']}</p>" + opts_html
                      + toggle("정답", answer_html)
                      + toggle("해설", f"<p>{item['explain']}</p>"))
    title = f"{num}. [{item['section']}] {item['title']}"
    return (f'<details open=""><summary style="font-weight:600;font-size:1.25em;line-height:1.3;margin:0">'
            f'{esc(title)}</summary><div class="indented">{passage}{question}</div></details>')


def main():
    sections = []
    current = None
    body = []
    for num, item in enumerate(Q, start=1):
        if item["section"] != current:
            current = item["section"]
            body.append(f'<h2 class="section-title">{esc(current)}</h2>')
        body.append(build(num, item))
        body.append("<hr/>")
    sections = "".join(body)

    html = f"""<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8"/>
<title>한국수어 Quiz</title>
<style>
{CSS}
</style>
</head>
<body>
<article class="page sans">
<header>
<h1 class="page-title">한국수어</h1>
<p class="page-description">3D 캐릭터의 수어 동작을 보고 지문자·지숫자·기초 어휘의 뜻을 맞히고, 한국수어와 농문화 상식을 익히는 문제집입니다. (데모 {len(Q)}문항)</p>
</header>
<div class="page-body">
{sections}
<h2 class="section-title">출처</h2>
<ul class="credit-list">
<li>수어 동작은 국립국어원 한국수어사전(sldict.korean.go.kr)의 수형 설명과 수형 사진을 참고해 3D 캐릭터로 새로 만들었습니다. 해설 문장은 직접 작성했습니다.</li>
<li>법령: 「한국수화언어법」(법률 제13978호, 2016.2.3 제정). 문법: 국립국어원 『한국수어 문법』(2021).</li>
<li>캐릭터: MakeHuman/MPFB 에셋(CC0)으로 만든 데모 캐릭터입니다.</li>
</ul>
</div>
</article>
</body>
</html>
"""
    html = re.sub(r">\s+<", "><", html)
    os.makedirs(WB_DIR, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    missing = sorted({m for m in re.findall(r'src="media/([^"]+)"', html)
                      if not os.path.exists(os.path.join(WB_DIR, "media", m))})
    print(f"생성 완료: {OUT_PATH} ({len(Q)}문항)")
    if missing:
        print("없는 미디어:", missing)


if __name__ == "__main__":
    main()
