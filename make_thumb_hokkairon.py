#!/usr/bin/env python3
"""홋카이론 붙이는 핫팩 — 1:1 썸네일 + 작은 공정위 배너 생성
원본 사진(IMG_9162) 그대로 1:1 크롭 + 하단 왼쪽 자막(검은 테두리 없는 두꺼운 파스텔 폰트).
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = "attachments/2026-12-09/IMG_9162-6c54cf4d6e314c3ba724b1a8c20e56d0.jpg"
OUT_THUMB = "downloads/thumb_hokkairon_20261209.jpg"
OUT_SPONSOR = "downloads/sponsor_hokkairon_20261209.png"
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
SIZE = 1080

LINE1 = "14시간 따뜻한"
LINE2 = "홋카이론 붙이는 핫팩"
C1 = (255, 255, 255)
C2 = (255, 214, 156)   # 파스텔 살구
MARGIN = 74

# ── 1. 1:1 썸네일 ──────────────────────────────────────────
im = Image.open(SRC).convert("RGB")
w, h = im.size
top = 520
art = im.crop((0, top, w, top + w))          # 1152 x 1152 (원본 그대로)

# 너무 크면 리사이즈 (원본 비율 유지, 편집 없음)
if art.size[0] != SIZE:
    art = art.resize((SIZE, SIZE), Image.LANCZOS)
art = ImageEnhance.Sharpness(art).enhance(1.08)

canvas = art.copy()

# 하단 어두운 그라데이션
grad = Image.new("L", (1, SIZE))
for y in range(SIZE):
    t = y / (SIZE - 1)
    grad.putpixel((0, y), int(215 * max(0.0, (t - 0.50) / 0.50) ** 1.35))
grad = grad.resize((SIZE, SIZE), Image.BILINEAR)
canvas = Image.composite(Image.new("RGB", (SIZE, SIZE), (8, 6, 4)), canvas, grad)

draw = ImageDraw.Draw(canvas)

# 폰트 크기 자동 (왼쪽 정렬, 좌우 여백 안에 들어오게)
maxw = SIZE - MARGIN * 2
fs = 96
while fs > 40:
    f = ImageFont.truetype(FONT, fs)
    if max(draw.textlength(LINE1, font=f), draw.textlength(LINE2, font=f)) <= maxw:
        break
    fs -= 2
f = ImageFont.truetype(FONT, fs)
lead = int(fs * 0.24)
base_y = SIZE - 78 - (fs * 2 + lead)
y2 = base_y + fs + lead
stroke = max(3, fs // 24)     # 같은 색 stroke로 획을 두껍게 (검은 테두리 아님)

# 부드러운 그림자
sh = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for text, yy in ((LINE1, base_y + 5), (LINE2, y2 + 5)):
    ds.text((MARGIN, yy), text, font=f, fill=(0, 0, 0, 170),
            stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
sh = sh.filter(ImageFilter.GaussianBlur(4.0))
canvas = Image.alpha_composite(canvas.convert("RGBA"), sh).convert("RGB")

draw = ImageDraw.Draw(canvas)
draw.text((MARGIN, base_y), LINE1, font=f, fill=C1, stroke_width=stroke, stroke_fill=C1)
draw.text((MARGIN, y2), LINE2, font=f, fill=C2, stroke_width=stroke, stroke_fill=C2)

canvas.save(OUT_THUMB, quality=95, optimize=True)
print("thumb", OUT_THUMB, canvas.size, "font", fs)


# ── 2. 작은 공정위 배너 ────────────────────────────────────
W, H = 760, 104
banner = Image.new("RGB", (W, H), (255, 255, 255))
bd = ImageDraw.Draw(banner)
bd.rectangle([0, 0, W - 1, H - 1], outline=(226, 219, 208), width=2)

t1 = "리뷰플레이스로부터 제품을 제공받아"
t2 = "직접 사용 후 작성한 솔직한 후기입니다."
fs2 = 26
while fs2 > 12:
    f2 = ImageFont.truetype(FONT, fs2)
    if max(bd.textlength(t1, font=f2), bd.textlength(t2, font=f2)) <= W - 48:
        break
    fs2 -= 1
f2 = ImageFont.truetype(FONT, fs2)
lead2 = int(fs2 * 0.5)
total = fs2 * 2 + lead2
y = (H - total) // 2
for tx, yy in ((t1, y), (t2, y + fs2 + lead2)):
    bd.text(((W - bd.textlength(tx, font=f2)) / 2, yy), tx, font=f2, fill=(120, 112, 102))

banner.save(OUT_SPONSOR, optimize=True)
print("sponsor", OUT_SPONSOR, banner.size, "font", fs2)
