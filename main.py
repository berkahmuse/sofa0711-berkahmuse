#!/usr/bin/env python3
"""Sofa Fluff Denial - original painterly portrait, drawn procedurally with PIL.
A proud golden retriever fills the frame wearing exploded cushion fluff like
a crown, side-eyeing the viewer in front of a torn sofa with jumping springs.
Deterministic, no external assets, fonts or network."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersample, downscaled at the end
W = 1024 * SS
rng = random.Random(71011)


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def pts(seq):
    return [(s(x), s(y)) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def blur_paste(base, lay, radius):
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(s(radius))))


# ---------------------------------------------------------------- background
def background():
    img = Image.new("RGB", (W, W))
    d = ImageDraw.Draw(img)
    top, mid, bot = (58, 96, 98), (126, 150, 138), (214, 190, 150)
    for y in range(W):
        t = y / W
        c = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, bot, (t - 0.5) * 2)
        d.line([(0, y), (W, y)], fill=c)
    img = img.convert("RGBA")
    # soft window light, upper left
    glow = layer(); gd = ImageDraw.Draw(glow)
    gd.ellipse(box(-260, -300, 620, 560), fill=(255, 236, 190, 120))
    gd.ellipse(box(620, -340, 1300, 300), fill=(255, 220, 170, 60))
    blur_paste(img, glow, 90)
    # wall picture frames (tilted by the blast)
    d = ImageDraw.Draw(img)
    for (cx, cy, w, h, tilt, inner) in [(150, 130, 170, 130, -7, (238, 214, 170)),
                                        (882, 118, 150, 180, 9, (206, 224, 214))]:
        fr = layer(); fd = ImageDraw.Draw(fr)
        fd.rounded_rectangle(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                             radius=s(10), fill=(96, 64, 40, 255))
        fd.rounded_rectangle(box(cx - w / 2 + 14, cy - h / 2 + 14,
                                 cx + w / 2 - 14, cy + h / 2 - 14),
                             radius=s(6), fill=inner + (255,))
        fd.ellipse(box(cx - 34, cy - 30, cx + 34, cy + 38), fill=(120, 160, 140, 255))
        fd.polygon(pts([(cx - 60, cy + h / 2 - 14), (cx - 8, cy + 6),
                        (cx + 30, cy + h / 2 - 14)]), fill=(90, 130, 110, 255))
        img.alpha_composite(fr.rotate(tilt, resample=Image.BICUBIC,
                                      center=(s(cx), s(cy))))
    # floor + rug
    d = ImageDraw.Draw(img)
    d.rectangle(box(0, 842, 1024, 1024), fill=(146, 104, 72, 255))
    for i in range(9):
        y = 856 + i * 20
        d.line([(0, s(y)), (W, s(y + 6))], fill=(128, 90, 62, 255), width=s(3))
    d.ellipse(box(60, 866, 964, 1080), fill=(178, 84, 70, 255))
    d.ellipse(box(120, 886, 904, 1064), fill=(196, 108, 88, 255))
    d.ellipse(box(200, 912, 824, 1046), fill=(214, 140, 110, 255))
    return img


# --------------------------------------------------------------------- fluff
def puff(d, cx, cy, r, shade=0):
    """One cloud of cushion stuffing: shadowed base, cream body, highlights."""
    base = [(232, 222, 200), (222, 210, 186), (240, 232, 212)][shade % 3]
    for dx, dy, rr in [(0.34, 0.30, 0.72), (-0.38, 0.26, 0.66), (0, 0.42, 0.78)]:
        d.ellipse(box(cx + dx * r - rr * r, cy + dy * r - rr * r,
                      cx + dx * r + rr * r, cy + dy * r + rr * r),
                  fill=(196, 182, 158, 255))
    for dx, dy, rr in [(0, 0, 1.0), (-0.55, 0.18, 0.68), (0.55, 0.16, 0.70),
                       (-0.30, -0.42, 0.66), (0.32, -0.40, 0.64), (0, 0.34, 0.72)]:
        d.ellipse(box(cx + dx * r - rr * r, cy + dy * r - rr * r,
                      cx + dx * r + rr * r, cy + dy * r + rr * r),
                  fill=base + (255,))
    for dx, dy, rr in [(-0.28, -0.34, 0.42), (0.30, -0.26, 0.36), (0.02, -0.52, 0.34)]:
        d.ellipse(box(cx + dx * r - rr * r, cy + dy * r - rr * r,
                      cx + dx * r + rr * r, cy + dy * r + rr * r),
                  fill=(252, 248, 238, 255))
    # wispy curls
    for _ in range(5):
        a = rng.uniform(0, math.tau); rr = rng.uniform(0.35, 0.8) * r
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8
        d.arc(box(x - 13, y - 9, x + 13, y + 9), rng.uniform(0, 180),
              rng.uniform(200, 340), fill=(205, 192, 166, 255), width=s(3))


def spring(d, cx, cy, length, angle, coils=5, rad=17):
    """A boinging sofa spring: helix projected along `angle` degrees."""
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    path = []
    for i in range(121):
        t = i / 120
        off = math.sin(t * coils * math.tau) * rad * (0.55 + 0.45 * t)
        path.append((cx + ux * length * t + vx * off,
                     cy + uy * length * t + vy * off))
    d.line(pts([(x + 3, y + 4) for x, y in path]), fill=(70, 74, 80, 160),
           width=s(9), joint="curve")
    d.line(pts(path), fill=(150, 158, 168, 255), width=s(8), joint="curve")
    d.line(pts([(x - 2, y - 2) for x, y in path]), fill=(226, 232, 238, 255),
           width=s(3), joint="curve")
    ex, ey = path[-1]
    return ex, ey


def sparkle(d, cx, cy, r, col=(255, 214, 110, 255)):
    d.polygon(pts([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
                   (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
                   (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
                   (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)]), fill=col)


# ---------------------------------------------------------------------- sofa
def sofa(img):
    sh = layer(); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle(box(38, 330, 986, 880), radius=s(90), fill=(30, 40, 38, 150))
    blur_paste(img, sh, 26)
    d = ImageDraw.Draw(img)
    teal, teal_d, teal_l = (44, 112, 116), (32, 86, 92), (70, 140, 142)
    # backrest (top rail stays visible behind the fluff crown)
    d.rounded_rectangle(box(40, 258, 984, 700), radius=s(96), fill=teal + (255,))
    d.rounded_rectangle(box(40, 258, 984, 392), radius=s(96), fill=teal_l + (255,))
    d.rectangle(box(40, 362, 984, 430), fill=teal_l + (255,))
    d.rounded_rectangle(box(40, 258, 984, 700), radius=s(96),
                        outline=teal_d + (255,), width=s(7))
    # back cushions + seams + buttons
    for x0 in (92, 362, 632):
        d.rounded_rectangle(box(x0, 336, x0 + 252, 640), radius=s(56),
                            outline=teal_d + (255,), width=s(7))
        for bx in (x0 + 70, x0 + 126, x0 + 182):
            for by in (430, 530):
                d.ellipse(box(bx - 9, by - 9, bx + 9, by + 9), fill=teal_d + (255,))
                d.ellipse(box(bx - 4, by - 5, bx + 3, by + 2), fill=teal_l + (255,))
    # seat base
    d.rounded_rectangle(box(70, 620, 954, 856), radius=s(60), fill=teal_d + (255,))
    d.rounded_rectangle(box(96, 636, 928, 760), radius=s(48), fill=teal + (255,))
    d.line(pts([(512, 640), (512, 756)]), fill=teal_d + (255,), width=s(7))
    # arms with rolled tops
    for x0, x1 in [(16, 204), (820, 1008)]:
        d.rounded_rectangle(box(x0, 452, x1, 862), radius=s(72), fill=teal + (255,))
        d.rounded_rectangle(box(x0 + 10, 466, x1 - 10, 586), radius=s(56),
                            fill=teal_l + (255,))
        cx = (x0 + x1) / 2
        d.ellipse(box(cx - 58, 500, cx + 58, 616), fill=teal + (255,),
                  outline=teal_d + (255,), width=s(6))
        d.ellipse(box(cx - 30, 528, cx + 30, 588), fill=teal_l + (255,))
        d.rounded_rectangle(box(x0, 452, x1, 862), radius=s(72),
                            outline=teal_d + (255,), width=s(6))
    # legs
    for lx in (120, 880):
        d.polygon(pts([(lx, 846), (lx + 34, 846), (lx + 26, 906), (lx + 8, 906)]),
                  fill=(96, 64, 40, 255))
    # ---- exploded holes: jagged dark tear, fabric flaps, bursting fluff
    def tear(cx, cy, r, seed):
        r2 = random.Random(seed)
        jag = []
        for i in range(18):
            a = i / 18 * math.tau
            rr = r * r2.uniform(0.62, 1.05)
            jag.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.86))
        d.polygon(pts(jag), fill=(24, 34, 36, 255))
        inner = [(cx + (x - cx) * 0.72, cy + (y - cy) * 0.72) for x, y in jag]
        d.polygon(pts(inner), fill=(48, 40, 34, 255))
        # peeled fabric flaps
        for i in range(0, 18, 3):
            x, y = jag[i]
            ox, oy = cx + (x - cx) * 1.45, cy + (y - cy) * 1.45
            d.polygon(pts([(x, y), jag[(i + 1) % 18], (ox, oy)]),
                      fill=(92, 168, 166, 255))
        puff(d, cx - r * 0.25, cy - r * 0.1, r * 0.52, 1)
        puff(d, cx + r * 0.38, cy + r * 0.28, r * 0.42, 2)
        puff(d, cx + r * 0.05, cy - r * 0.48, r * 0.38, 0)
    tear(150, 420, 112, 41)     # left back cushion, blown open
    tear(878, 404, 100, 97)     # right back cushion, blown open
    tear(108, 712, 76, 63)      # left arm front, ripped wide
    tear(916, 700, 70, 29)      # right arm front
    # springs leaping out of the wreckage
    spring(d, 176, 392, 150, -128)
    spring(d, 862, 376, 138, -52)
    spring(d, 118, 676, 92, -96, coils=4, rad=13)
    # the murder weapon: a torn cushion dumped on the floor, spilling fluff
    cush = layer(); cd = ImageDraw.Draw(cush)
    cd.rounded_rectangle(box(48, 806, 300, 948), radius=s(42), fill=teal + (255,))
    cd.rounded_rectangle(box(48, 806, 300, 948), radius=s(42),
                         outline=teal_d + (255,), width=s(7))
    img.alpha_composite(cush.rotate(-8, resample=Image.BICUBIC,
                                    center=(s(174), s(877))))
    d = ImageDraw.Draw(img)
    tear(178, 872, 74, 55)
    sparkle(d, 96, 268, 26); sparkle(d, 936, 300, 30); sparkle(d, 880, 560, 20)


# ----------------------------------------------------------------------- dog
def fur_strokes(img, mask, palette, count, length=(16, 40), width=4, droop=0.85,
                bbox=(0, 0, 1024, 1024)):
    lay = layer(); d = ImageDraw.Draw(lay)
    tries = 0; done = 0
    px = mask.load()
    while done < count and tries < count * 30:
        tries += 1
        x = rng.uniform(bbox[0], bbox[2]); y = rng.uniform(bbox[1], bbox[3])
        if px[int(s(x)) % W, int(s(y)) % W][3] < 200:
            continue
        ln = rng.uniform(*length)
        sway = rng.uniform(-0.45, 0.45)
        col = palette[rng.randrange(len(palette))]
        d.line(pts([(x, y), (x + sway * ln * 0.5, y + ln * droop * 0.55),
                    (x + sway * ln, y + ln * droop)]),
               fill=col + (rng.randint(34, 82),), width=s(width), joint="curve")
        done += 1
    lay.putalpha(Image.composite(lay.split()[3], Image.new("L", (W, W), 0),
                                 mask.split()[3]))
    img.alpha_composite(lay)


def ellipse_mask(cx, cy, rx, ry):
    m = layer(); d = ImageDraw.Draw(m)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, 255))
    return m


def dog(img):
    gold, gold_d, gold_l = (216, 154, 74), (176, 112, 46), (240, 192, 110)
    cream = (250, 230, 196)
    # ground shadow
    sh = layer(); sd = ImageDraw.Draw(sh)
    sd.ellipse(box(210, 900, 820, 1006), fill=(40, 26, 18, 140))
    blur_paste(img, sh, 22)

    # tail sweeping low along the floor, fluff stuck to its tip
    d = ImageDraw.Draw(img)
    tail = [(680, 920), (820, 910), (922, 862), (962, 806)]
    for wdt, col in [(66, gold_d), (50, gold), (30, gold_l)]:
        d.line(pts(tail), fill=col + (255,), width=s(wdt), joint="curve")
    puff(d, 966, 798, 36, 2)

    # ears (behind head), long, hanging beside the cheeks
    for cx, tilt in [(214, 13), (810, -13)]:
        ear = layer(); ed = ImageDraw.Draw(ear)
        ed.ellipse(box(cx - 88, 372, cx + 88, 806), fill=gold_d + (255,))
        ed.ellipse(box(cx - 60, 414, cx + 52, 766), fill=(196, 130, 58, 255))
        for i in range(7):  # wavy lower edge
            ex = cx - 84 + i * 28
            ed.ellipse(box(ex - 24, 700, ex + 24, 782), fill=gold_d + (255,))
        img.alpha_composite(ear.rotate(tilt, resample=Image.BICUBIC,
                                       center=(s(cx), s(360))))
    d = ImageDraw.Draw(img)

    # chest / body filling the lower frame
    body_mask = ellipse_mask(512, 920, 330, 330)
    d.ellipse(box(512 - 330, 920 - 330, 512 + 330, 920 + 330), fill=gold + (255,))
    d.ellipse(box(512 - 210, 700, 512 + 210, 1150), fill=cream + (255,))  # bib
    # head
    head_mask = ellipse_mask(512, 462, 292, 268)
    d.ellipse(box(512 - 292, 462 - 268, 512 + 292, 462 + 268), fill=gold + (255,))
    # cheek ruff: jagged fur around the jaw
    ruff = []
    for i in range(41):
        a = math.radians(18 + i * (144 / 40))
        rr = 300 if i % 2 == 0 else 268
        ruff.append((512 + math.cos(a) * rr, 470 + math.sin(a) * rr * 0.92))
    d.polygon(pts([(512, 470)] + ruff), fill=gold + (255,))
    # forehead light + soft shading
    shade = layer(); shd = ImageDraw.Draw(shade)
    shd.ellipse(box(330, 190, 700, 470), fill=(255, 224, 160, 110))
    shd.ellipse(box(210, 520, 430, 800), fill=(150, 92, 34, 90))
    shd.ellipse(box(600, 520, 820, 800), fill=(150, 92, 34, 90))
    blur_paste(img, shade, 46)
    fur_strokes(img, head_mask,
                [(196, 128, 52), (240, 192, 110), (226, 168, 88), (176, 112, 46)],
                650, length=(22, 48), width=5, bbox=(220, 194, 804, 730))
    fur_strokes(img, body_mask,
                [(196, 128, 52), (250, 230, 196), (226, 168, 88)],
                480, length=(30, 64), width=6, bbox=(182, 590, 842, 1024))
    d = ImageDraw.Draw(img)

    # collar + tag peeking over the bib
    d.arc(box(372, 640, 652, 850), 18, 162, fill=(196, 62, 58, 255), width=s(30))
    d.ellipse(box(484, 756, 540, 812), fill=(244, 196, 84, 255),
              outline=(176, 128, 40, 255), width=s(5))
    sparkle(d, 512, 784, 13, (255, 240, 190, 255))

    # muzzle
    d.ellipse(box(512 - 172, 512, 512 + 172, 730), fill=cream + (255,))
    d.ellipse(box(512 - 140, 528, 512 + 140, 700), fill=(253, 240, 214, 255))
    # nose
    d.rounded_rectangle(box(512 - 82, 520, 512 + 82, 612), radius=s(44),
                        fill=(62, 40, 34, 255))
    d.ellipse(box(462, 534, 516, 566), fill=(130, 96, 84, 255))
    d.ellipse(box(478, 540, 502, 556), fill=(210, 180, 166, 255))
    # smug innocent mouth: closed smile, one corner lifted higher
    d.line(pts([(512, 612), (512, 640)]), fill=(110, 70, 48, 255), width=s(7))
    d.arc(box(408, 596, 512, 688), 8, 118, fill=(110, 70, 48, 255), width=s(8))
    d.arc(box(512, 590, 628, 682), 62, 172, fill=(110, 70, 48, 255), width=s(8))
    # freckle dots on muzzle
    for fx, fy in [(420, 616), (446, 632), (600, 610), (576, 628)]:
        d.ellipse(box(fx - 5, fy - 5, fx + 5, fy + 5), fill=(196, 150, 104, 255))
    # blush
    bl = layer(); bd = ImageDraw.Draw(bl)
    bd.ellipse(box(268, 560, 392, 640), fill=(240, 140, 110, 90))
    bd.ellipse(box(632, 560, 756, 640), fill=(240, 140, 110, 90))
    blur_paste(img, bl, 18)
    d = ImageDraw.Draw(img)

    # eyes: big, glossy, pupils slid hard to the side (guilty side-eye)
    for cx in (392, 632):
        d.ellipse(box(cx - 62, 404, cx + 62, 492), fill=(255, 252, 246, 255))
        ix = cx - 30                      # iris shoved left: "wasn't me"
        d.ellipse(box(ix - 38, 408, ix + 38, 488), fill=(96, 56, 28, 255))
        d.ellipse(box(ix - 24, 420, ix + 24, 478), fill=(40, 24, 16, 255))
        d.ellipse(box(ix - 16, 424, ix + 6, 448), fill=(255, 255, 255, 255))
        d.ellipse(box(ix + 8, 456, ix + 22, 470), fill=(255, 240, 210, 255))
        # heavy upper lid + lash line
        d.arc(box(cx - 64, 398, cx + 64, 494), 180, 360,
              fill=(92, 56, 30, 255), width=s(11))
        d.arc(box(cx - 58, 412, cx + 58, 496), 24, 156,
              fill=(150, 100, 56, 255), width=s(5))
    # raised innocent brows
    for cx in (392, 632):
        d.arc(box(cx - 72, 322, cx + 72, 420), 196, 332,
              fill=(146, 92, 40, 255), width=s(15))
        d.arc(box(cx - 72, 314, cx + 72, 412), 206, 322,
              fill=(196, 138, 70, 255), width=s(7))
    # forehead worry crease (one, subtle)
    d.arc(box(452, 300, 572, 372), 200, 340, fill=(190, 130, 64, 255), width=s(6))

    # ---- the fluff crown: stuffing worn like a wig / royal crown
    puff(d, 512, 196, 86, 0)
    puff(d, 396, 228, 66, 1)
    puff(d, 628, 228, 66, 2)
    puff(d, 306, 292, 48, 2)
    puff(d, 718, 292, 48, 1)
    puff(d, 452, 150, 52, 2)
    puff(d, 576, 148, 50, 1)
    puff(d, 512, 116, 44, 0)
    # one guilty strand dangling over the forehead
    d.line(pts([(560, 210), (574, 262), (562, 306)]),
           fill=(240, 232, 212, 255), width=s(13), joint="curve")
    puff(d, 560, 318, 26, 0)
    # fluff on ear + nose tip
    puff(d, 252, 640, 44, 1)
    puff(d, 512, 512, 24, 2)

    # ---- front legs: one paw planted proudly on the torn seat cushion
    # left leg straight down, tapered
    d.polygon(pts([(316, 756), (424, 756), (440, 972), (300, 972)]),
              fill=gold + (255,))
    d.ellipse(box(304, 716, 436, 824), fill=gold + (255,))  # rounded shoulder
    d.ellipse(box(288, 930, 452, 1024), fill=gold_l + (255,))
    for tx in (340, 386):
        d.arc(box(tx - 20, 944, tx + 20, 1006), 300, 80,
              fill=(150, 98, 48, 255), width=s(6))
    # torn cushion piece under the right paw (the evidence, claimed)
    cush = layer(); cd = ImageDraw.Draw(cush)
    cd.rounded_rectangle(box(706, 716, 936, 848), radius=s(44),
                         fill=(44, 112, 116, 255))
    cd.rounded_rectangle(box(706, 716, 936, 848), radius=s(44),
                         outline=(32, 86, 92, 255), width=s(7))
    img.alpha_composite(cush.rotate(6, resample=Image.BICUBIC,
                                    center=(s(821), s(782))))
    d = ImageDraw.Draw(img)
    puff(d, 752, 736, 46, 1)
    puff(d, 884, 748, 42, 2)
    # right leg reaching diagonally, paw on top of the evidence
    # (tapered limb: overlapping discs shrinking toward the paw)
    for i in range(25):
        t = i / 24
        lx = 596 + (796 - 596) * t
        ly = 852 + (742 - 852) * t - math.sin(t * math.pi) * 14
        rr = 62 - 20 * t
        d.ellipse(box(lx - rr, ly - rr, lx + rr, ly + rr), fill=gold + (255,))
    d.ellipse(box(540, 796, 664, 916), fill=gold + (255,))  # shoulder blend
    puff(d, 812, 736, 54, 0)                       # fluff squished under paw
    paw = layer(); pd = ImageDraw.Draw(paw)
    pd.ellipse(box(736, 664, 888, 780), fill=gold_l + (255,))
    pd.ellipse(box(736, 664, 888, 780), outline=(150, 98, 48, 255), width=s(5))
    for tx in (784, 828):
        pd.arc(box(tx - 22, 688, tx + 22, 766), 310, 90,
               fill=(150, 98, 48, 255), width=s(7))
    img.alpha_composite(paw.rotate(-7, resample=Image.BICUBIC,
                                   center=(s(812), s(722))))
    d = ImageDraw.Draw(img)
    puff(d, 876, 692, 32, 2)                       # fluff escaping the paw


def foreground(img):
    d = ImageDraw.Draw(img)
    # drifts of fluff across the floor, dog enthroned in the middle of it
    for cx, cy, r, sh in [(120, 952, 78, 1), (250, 986, 64, 0), (640, 982, 70, 2),
                          (790, 950, 82, 1), (930, 978, 72, 0), (66, 862, 52, 2),
                          (958, 856, 56, 1), (470, 1002, 58, 1)]:
        puff(d, cx, cy, r, sh)
    # floating bits still settling from the explosion
    for cx, cy, r in [(140, 300, 30), (884, 210, 34), (760, 120, 24),
                      (238, 128, 26), (96, 560, 34), (934, 640, 30),
                      (330, 84, 20), (690, 66, 18)]:
        puff(d, cx, cy, r, rng.randrange(3))
    sparkle(d, 196, 196, 20); sparkle(d, 838, 96, 18)
    # warm vignette
    vig = layer(); vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-240, -240, 1264, 1264), outline=(30, 22, 14, 66), width=s(170))
    blur_paste(img, vig, 90)


def main():
    img = background()
    sofa(img)
    dog(img)
    foreground(img)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    final.save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
