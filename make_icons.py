#!/usr/bin/env python3
"""work/routine 아이콘 PNG(icon-512, icon-192, apple-touch-icon) 생성 스크립트.
icon.svg와 같은 디자인을 PIL로 그려요. (4배 슈퍼샘플링 후 축소)"""
import math
from PIL import Image, ImageDraw

TOP = (140, 203, 255)   # #8CCBFF
BOT = (47, 123, 255)    # #2F7BFF


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def star_points(cx, cy, R, r, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        ang = math.radians(rot + i * 180 / n)
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


def make(size, path):
    SS = 4
    W = size * SS
    k = W / 512.0

    def s(v):
        return v * k

    def pts(lst):
        return [(x * k, y * k) for x, y in lst]

    def rr(draw, x0, y0, x1, y1, radius, fill):
        draw.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], radius=s(radius), fill=fill)

    # 1) gradient background
    bg = Image.new('RGBA', (W, W), (0, 0, 0, 255))
    d = ImageDraw.Draw(bg)
    for y in range(W):
        d.line([(0, y), (W, y)], fill=lerp(TOP, BOT, y / (W - 1)))
    img = bg

    # 2) soft clouds
    ov = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([s(38), s(86), s(186), s(134)], fill=(255, 255, 255, 66))
    od.ellipse([s(114), s(74), s(202), s(114)], fill=(255, 255, 255, 66))
    od.ellipse([s(336), s(398), s(504), s(450)], fill=(255, 255, 255, 60))
    od.ellipse([s(330), s(388), s(422), s(428)], fill=(255, 255, 255, 60))
    img = Image.alpha_composite(img, ov)

    # 3) white card
    ov = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    rr(od, 94, 158, 418, 378, 64, (255, 255, 255, 247))
    img = Image.alpha_composite(img, ov)

    # 4) car shadow
    ov = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([s(136), s(336), s(376), s(356)], fill=(23, 51, 90, 32))
    img = Image.alpha_composite(img, ov)

    d = ImageDraw.Draw(img)

    # 5) cabin
    cabin = [(182, 266), (188, 250), (198, 236), (212, 225), (226, 221), (248, 219),
             (296, 219), (310, 221), (322, 227), (334, 236), (342, 248), (348, 266)]
    d.polygon(pts(cabin), fill=(47, 123, 255, 255))

    # windows
    d.polygon(pts([(207, 259), (211, 243), (220, 233), (233, 230), (253, 230), (253, 259)]), fill=(196, 226, 255, 255))
    d.polygon(pts([(262, 230), (283, 230), (295, 233), (306, 241), (315, 250), (324, 258), (328, 260), (262, 259)]), fill=(196, 226, 255, 255))

    # 6) body
    rr(d, 141, 265, 373, 319, 26, (49, 130, 246, 255))

    # 7) stripe (soft)
    ov = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    rr(od, 152, 274, 360, 282, 4, (111, 170, 255, 150))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    # 8) lights & face
    rr(d, 141, 280, 148, 293, 3.5, (255, 138, 138, 255))
    d.ellipse([s(357.5), s(279.5), s(370.5), s(292.5)], fill=(255, 224, 102, 255))
    for cx in (314, 340):
        d.ellipse([s(cx - 9.5), s(292 - 9.5), s(cx + 9.5), s(292 + 9.5)], fill=(255, 255, 255, 255))
        px = cx + 2.5
        d.ellipse([s(px - 4.2), s(294.5 - 4.2), s(px + 4.2), s(294.5 + 4.2)], fill=(23, 51, 90, 255))
    d.arc([s(314), s(292), s(340), s(311)], start=18, end=162, fill=(255, 255, 255, 255), width=max(1, int(s(3.6))))

    # 9) wheels
    for cx in (196, 318):
        cy = 318
        d.ellipse([s(cx - 20), s(cy - 20), s(cx + 20), s(cy + 20)], fill=(28, 43, 69, 255))
        d.ellipse([s(cx - 10.5), s(cy - 10.5), s(cx + 10.5), s(cy + 10.5)], fill=(215, 230, 247, 255))
        d.line([s(cx), s(cy - 9.5), s(cx), s(cy + 9.5)], fill=(157, 182, 217, 255), width=max(1, int(s(3.2))))
        d.line([s(cx - 9.5), s(cy), s(cx + 9.5), s(cy)], fill=(157, 182, 217, 255), width=max(1, int(s(3.2))))
        d.ellipse([s(cx - 3.6), s(cy - 3.6), s(cx + 3.6), s(cy + 3.6)], fill=(126, 165, 216, 255))

    # 10) star
    sp = star_points(368, 140, 40, 18)
    d.polygon(pts(sp), fill=(255, 212, 59, 255), outline=(255, 255, 255, 255), width=max(1, int(s(10))))

    out = img.resize((size, size), Image.LANCZOS).convert('RGB')
    out.save(path, 'PNG', optimize=True)
    print('saved', path, out.size)


if __name__ == '__main__':
    base = __file__.rsplit('/', 1)[0]
    make(512, base + '/icon-512.png')
    make(192, base + '/icon-192.png')
    make(180, base + '/apple-touch-icon.png')
