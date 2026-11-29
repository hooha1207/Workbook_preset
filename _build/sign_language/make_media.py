# -*- coding: utf-8 -*-
"""렌더 결과(frames/)를 앱용 WebP로 변환하고 표지를 만든다.
- 정지 이미지 → WebP
- 프레임 폴더 → 반복 재생되는 움직이는 WebP (앱에서 <img>로 자동 재생·반복)
사용법: python make_media.py
"""
import glob
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
WB_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "Workbook_Public_Samples", "한국수어")
MEDIA = os.path.join(WB_DIR, "media")
SIZE = 480
FPS = 12


def load(path):
    return Image.open(path).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)


def main():
    os.makedirs(MEDIA, exist_ok=True)
    total = 0
    for png in sorted(glob.glob(os.path.join(FRAMES, "*.png"))):
        name = os.path.splitext(os.path.basename(png))[0]
        out = os.path.join(MEDIA, name + ".webp")
        load(png).save(out, "WEBP", quality=82, method=6)
        total += os.path.getsize(out)
    for folder in sorted(d for d in glob.glob(os.path.join(FRAMES, "*")) if os.path.isdir(d)):
        name = os.path.basename(folder)
        frames = [load(p) for p in sorted(glob.glob(os.path.join(folder, "f*.png")))]
        out = os.path.join(MEDIA, name + ".webp")
        frames[0].save(out, "WEBP", save_all=True, append_images=frames[1:],
                       duration=int(1000 / FPS), loop=0, quality=70, method=6)
        total += os.path.getsize(out)
        print(f"{name}: {len(frames)}프레임, {os.path.getsize(out) // 1024}KB")
    print(f"media 합계 {total // 1024}KB → {MEDIA}")
    make_cover()


def make_cover():
    """표지 1024x1024: 지문자 ㅇ 정지 이미지 + 제목"""
    src = os.path.join(FRAMES, "jamo_ng.png")
    if not os.path.exists(src):
        return
    W = 1024
    cover = Image.new("RGB", (W, W), (232, 238, 246))
    img = Image.open(src).convert("RGB").resize((760, 760), Image.LANCZOS)
    cover.paste(img, ((W - 760) // 2, 236))
    d = ImageDraw.Draw(cover)
    title = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 112)
    sub = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 44)
    d.text((W // 2, 104), "한국수어", font=title, fill=(28, 40, 64), anchor="mm")
    d.text((W // 2, 196), "지문자 · 지숫자 · 기초 어휘 · 농문화", font=sub, fill=(70, 86, 110), anchor="mm")
    cover.save(os.path.join(WB_DIR, "cover.png"), optimize=True)
    print("표지 저장:", os.path.join(WB_DIR, "cover.png"))


if __name__ == "__main__":
    main()
