"""2D graphics: register-screen textures (mapped onto the 3D POS), info cards and the end title (overlays).

usage: python src/graphics.py ep01_no_milk  ->  build/<ep>/tex/screen_*.png, build/<ep>/overlay/*.png
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from common import build_dir, episode_dir, load, series_cfg

VENUE = "THE SILVER FIR"


def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


def rounded(draw, box, r, fill, outline=None, width=1):
    draw.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def screen_textures(ep, cfg, script):
    F = cfg["fonts"]
    out = build_dir(ep) / "tex"
    out.mkdir(exist_ok=True)
    W, H = 1024, 690
    paths = {}
    for s in script["screens"]:
        im = Image.new("RGB", (W, H), "#0d131c")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 64), fill="#1a2330")
        d.text((28, 14), VENUE, font=font(F["ui_latin_file"], 30), fill="#c9a45a")
        d.text((W - 130, 16), script.get("clock", "21:47"), font=font(F["ui_latin_regular_file"], 28), fill="#7f8da0")
        kind = s.get("kind", s["id"])
        if kind == "idle":
            l1, l2 = s["en"].split("\n")
            d.text((48, 120), l1, font=font(F["ui_latin_file"], 54), fill="#e8edf3")
            d.text((48, 200), l2, font=font(F["ui_latin_regular_file"], 40), fill="#7fb3a0")
            d.line((48, 290, W - 48, 290), fill="#2a3646", width=3)
            d.text((48, 320), s.get("item", "1 ×  Milk, fresh"), font=font(F["ui_latin_regular_file"], 44), fill="#c9d3de")
            d.text((W - 230, 320), "PENDING", font=font(F["ui_latin_file"], 34), fill="#c9a45a")
            rounded(d, (48, 560, W - 48, 640), 18, fill="#1d2836")
            d.text((80, 575), "SEND TO BAR", font=font(F["ui_latin_file"], 38), fill="#7f8da0")
        elif kind == "message":
            # manager message: English lines auto-sized to the panel, Traditional Chinese underneath
            rounded(d, (40, 100, W - 40, 640), 26, fill="#1b2433", outline="#c9a45a", width=4)
            d.ellipse((76, 140, 104, 168), fill="#e0533d")
            d.text((122, 128), "MANAGER · NEW MESSAGE", font=font(F["ui_latin_file"], 34), fill="#e0533d")
            lines = s["en"].split("\n")
            size = 72
            while max(d.textlength(t, font=font(F["ui_latin_file"], size)) for t in lines) > W - 160:
                size -= 2
            y = 215
            for t in lines:
                d.text((76, y), t, font=font(F["ui_latin_file"], size), fill="#f2f4f7")
                y += int(size * 1.25)
            d.text((76, y + 30), s["zh"], font=font(F["ui_cjk_file"], 52), fill="#c9d3de")
            d.text((76, 580), f"Read {script.get('clock', '21:47')}", font=font(F["ui_latin_regular_file"], 28), fill="#5d6b7c")
        elif s["id"] == "manager":
            rounded(d, (40, 100, W - 40, 640), 26, fill="#1b2433", outline="#c9a45a", width=4)
            d.ellipse((76, 140, 104, 168), fill="#e0533d")
            d.text((122, 128), "NEW MESSAGE", font=font(F["ui_latin_file"], 34), fill="#e0533d")
            d.text((76, 210), "MANAGER:", font=font(F["ui_latin_file"], 66), fill="#f2f4f7")
            d.text((76, 300), "Resolve it on the spot.", font=font(F["ui_latin_file"], 62), fill="#f2f4f7")
            d.text((76, 430), s["zh"], font=font(F["ui_cjk_file"], 46), fill="#aab6c4")
            d.text((76, 560), "Read 21:47", font=font(F["ui_latin_regular_file"], 28), fill="#5d6b7c")
        elif s["id"] == "fee":
            rounded(d, (40, 100, W - 40, 640), 26, fill="#1b2433", outline="#35f2c8", width=4)
            d.text((76, 150), "ADD EXPERIENCE FEE?", font=font(F["ui_latin_file"], 68), fill="#f2f4f7")
            d.text((76, 260), s["zh"], font=font(F["ui_cjk_file"], 50), fill="#aab6c4")
            rounded(d, (76, 440, 470, 580), 22, fill="#35f2c8")
            d.text((200, 470), "YES", font=font(F["ui_latin_file"], 60), fill="#0d131c")
            rounded(d, (W - 470, 440, W - 76, 580), 22, fill="#2a3646")
            d.text((W - 330, 470), "NO", font=font(F["ui_latin_file"], 60), fill="#c9d3de")
        p = out / f"screen_{s['id']}.png"
        im.save(p)
        paths[s["id"]] = p
    return paths


def info_card(card, cfg, out):
    """Small floating fact card, top safe area. Transparent PNG at full frame size."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    lay = cfg["layout"]
    cw = lay["card_width"]
    f_en = font(F["ui_latin_regular_file"], 40)
    f_zh = font(F["ui_cjk_file"], 48)
    f_lb = font(F["ui_latin_file"], 26)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w_en = tmp.textlength(card["en"], font=f_en)
    w_zh = tmp.textlength(card["zh"], font=f_zh)
    # shrink the type (never the margins) until both lines fit the card width
    while max(w_en, w_zh) + 120 > cw and f_zh.size > 36:
        f_en = font(F["ui_latin_regular_file"], f_en.size - 2)
        f_zh = font(F["ui_cjk_file"], f_zh.size - 2)
        w_en = tmp.textlength(card["en"], font=f_en)
        w_zh = tmp.textlength(card["zh"], font=f_zh)
    cw = int(min(cw, max(w_en, w_zh) + 120))
    ch = 210
    x0 = (Wf - cw) // 2
    y0 = lay["card_top"]
    im = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
    sh = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x0 + cw, y0 + ch + 10), 30, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 30, fill=(18, 23, 31, 228), outline=(201, 164, 90, 255), width=3)
    d.text((x0 + 46, y0 + 26), "FIELD NOTE · 生物筆記", font=font(F["ui_cjk_file"], 26), fill=(201, 164, 90, 255))
    d.text((x0 + 46, y0 + 70), card["zh"], font=f_zh, fill=(244, 246, 248, 255))
    d.text((x0 + 46, y0 + 140), card["en"], font=f_en, fill=(170, 182, 196, 255))
    p = out / f"card_{card['id']}.png"
    im.save(p)
    return p


def shadow_text(im, xy, txt, f, col, blur=8, alpha=200, stroke=0):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), txt, font=f, fill=(0, 0, 0, alpha), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).text(xy, txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(12, 12, 14, 255))


def fit_font(path, size, txt, maxw, index=0):
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while d.textlength(txt, font=font(path, size, index)) > maxw and size > 20:
        size -= 2
    return font(path, size, index)


def end_title_lines(cfg, script, out):
    """EP04: the end card is given line by line in script.json ("end_lines": [{"text", "font", "size", "color"}])."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    im = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
    y = script["end_title"].get("y", 300)
    if script["end_title"].get("band"):  # EP07: soft dark panel, because a lit pendant hangs behind the text
        tot = sum(int(fit_font(F[q["font"]], q["size"], q["text"], Wf - 140).size * 1.32) + q.get("gap", 0) for q in script["end_lines"])
        band = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
        ImageDraw.Draw(band).rounded_rectangle((26, y - 30, Wf - 26, y + tot + 26), 34, fill=(10, 12, 16, 185))
        im.alpha_composite(band.filter(ImageFilter.GaussianBlur(2)))
    for ln in script["end_lines"]:
        f = fit_font(F[ln["font"]], ln["size"], ln["text"], Wf - 140)
        w = ImageDraw.Draw(im).textlength(ln["text"], font=f)
        shadow_text(im, ((Wf - w) / 2, y), ln["text"], f, tuple(ln["color"]) + (255,), stroke=ln.get("stroke", 0))
        y += int(f.size * 1.32) + ln.get("gap", 0)
    p = out / "end_title.png"
    im.save(p)
    return p


def hook_title(script, cfg, out):
    """EP04: the big centred hook that is on screen from frame 0 (no fade-in). Upper-middle band, clear of faces."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    h = script["hook"]
    im = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
    y = h.get("y", 300)
    band = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
    lines = [(t, F["ui_latin_file"], 118, (255, 214, 92)) if i == 0 else (t, F["ui_latin_file"], 118, (255, 255, 255))
             for i, t in enumerate(h["en"])] + [(h["zh"], F["ui_cjk_file"], 92, (255, 255, 255))]
    fonts = [fit_font(p, sz, t, Wf - 110) for t, p, sz, _ in lines]
    total = sum(int(f.size * 1.18) for f in fonts) + 26
    ImageDraw.Draw(band).rounded_rectangle((26, y - 34, Wf - 26, y + total + 22), 34, fill=(10, 12, 16, 150))
    im.alpha_composite(band.filter(ImageFilter.GaussianBlur(2)))
    for (t, _, _, col), f in zip(lines, fonts):
        if t == h["zh"]:
            y += 26
        w = ImageDraw.Draw(im).textlength(t, font=f)
        shadow_text(im, ((Wf - w) / 2, y), t, f, col + (255,), blur=6, stroke=5)
        y += int(f.size * 1.18)
    p = out / "hook.png"
    im.save(p)
    return p


def spur_diagram(ov, cfg, out):
    """EP04: clean line drawing of a male platypus hind leg seen from the side - webbed foot, the spur on the ankle and
    the duct up to the venom gland in the thigh. No injury, no target, no motion: a field note."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    x0, y0, w, h = ov["box"]
    k = 2
    im = Image.new("RGBA", (Wf * k, Hf * k), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 * k, (y0 + 12) * k, (x0 + w) * k, (y0 + h + 12) * k), 30 * k, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k), 30 * k, fill=(18, 23, 31, 230), outline=(201, 164, 90, 255), width=3 * k)
    gold, ink, dim, red = (201, 164, 90, 255), (236, 240, 244, 255), (150, 162, 176, 255), (224, 83, 61, 255)

    def F_(path, size):
        return font(path, size * k)

    def P(x, y):
        return ((x0 + x) * k, (y0 + y) * k)

    def poly(pts, col, wd):
        d.line([P(*p) for p in pts], fill=col, width=wd * k, joint="curve")

    d.text(P(30, 24), "FIELD NOTE · 生物筆記", font=F_(F["ui_cjk_file"], 24), fill=gold)
    d.text(P(30, 60), ov["title"], font=F_(F["ui_cjk_file"], 40), fill=ink)
    ox, oy = 26, 136

    def Q(x, y):
        return (ox + x, oy + y)

    # hind leg outline (side view, toes to the right, heel to the left): thigh -> shin -> ankle -> webbed foot
    leg = [(80, 10), (160, 18), (195, 75), (190, 140), (205, 180), (285, 184), (318, 203), (205, 218), (140, 205),
           (130, 163), (120, 100), (75, 62), (80, 10)]
    poly([Q(*p) for p in leg], ink, 5)
    for tx in (245, 278, 306):
        poly([Q(tx - 26, 190), Q(tx, 206)], dim, 3)
    # venom gland in the thigh (dashed outline) and the duct running down to the spur
    x0g, y0g = P(*Q(110, 35))
    x1g, y1g = P(*Q(162, 77))
    for a in range(0, 360, 24):
        d.arc((x0g, y0g, x1g, y1g), a, a + 13, fill=gold, width=4 * k)
    poly([Q(136, 77), Q(148, 110), Q(142, 150), Q(134, 172)], gold, 3)
    # the spur: a small horn on the inside of the ankle, pointing back
    d.polygon([P(*Q(*p)) for p in ((134, 166), (94, 178), (134, 188))], outline=red, fill=(224, 83, 61, 90), width=4 * k)
    lx = ox + 336
    poly([Q(164, 52), (lx - 10, oy + 40)], dim, 2)
    d.text(P(lx, oy + 14), "毒腺", font=F_(F["ui_cjk_file"], 36), fill=gold)
    d.text(P(lx, oy + 58), "venom gland", font=F_(F["ui_latin_regular_file"], 21), fill=dim)
    poly([Q(96, 186), Q(96, 252), (lx - 10, oy + 252)], dim, 2)
    d.text(P(lx, oy + 226), "毒刺", font=F_(F["ui_cjk_file"], 36), fill=red)
    d.text(P(lx, oy + 270), "spur (ankle)", font=F_(F["ui_latin_regular_file"], 21), fill=dim)
    yy = oy + 318
    for t, f, c in ((ov["l1"], F["ui_cjk_file"], ink), (ov["l2"], F["ui_cjk_file"], ink), (ov["l3"], F["ui_cjk_regular_file"], dim)):
        d.text(P(30, yy), t, font=F_(f, 32), fill=c)
        yy += 50
    im = im.resize((Wf, Hf), Image.LANCZOS)
    p = out / f"ov_{ov['id']}.png"
    im.save(p)
    return p


def pad_diagram(ov, cfg, out):
    """EP05: clean line drawing of a platypus head seen from the side with the mouth open - bill, the cheek pouch
    (dashed) and the horny grinding pads at the back of the jaws, where the teeth would be crossed out.
    Facts only (no grit / gravel: that is a myth, the pads do the grinding on their own)."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    x0, y0, w, h = ov["box"]
    k = 2
    im = Image.new("RGBA", (Wf * k, Hf * k), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 * k, (y0 + 12) * k, (x0 + w) * k, (y0 + h + 12) * k), 30 * k, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k), 30 * k, fill=(18, 23, 31, 230), outline=(201, 164, 90, 255), width=3 * k)
    gold, ink, dim, red = (201, 164, 90, 255), (236, 240, 244, 255), (150, 162, 176, 255), (224, 83, 61, 255)

    def F_(path, size):
        return font(path, size * k)

    def P(x, y):
        return ((x0 + x) * k, (y0 + y) * k)

    def poly(pts, col, wd):
        d.line([P(*p) for p in pts], fill=col, width=wd * k, joint="curve")

    d.text(P(30, 24), "FIELD NOTE · 生物筆記", font=F_(F["ui_cjk_file"], 24), fill=gold)
    d.text(P(30, 60), ov["title"], font=F_(F["ui_cjk_file"], 40), fill=ink)
    ox, oy = 20, 196

    def Q(x, y):
        return (ox + x, oy + y)

    # head (right) and the open bill pointing left; upper and lower jaw meet at the back of the mouth (x ~ 250)
    head = [(250, 40), (300, 10), (380, 8), (440, 40), (455, 100), (430, 160), (370, 190), (300, 185), (262, 150)]
    poly([Q(*p) for p in head], ink, 5)
    upper = [(250, 40), (150, 38), (40, 50), (14, 70), (30, 84), (150, 80), (252, 92)]
    lower = [(262, 150), (160, 168), (60, 176), (36, 162), (54, 146), (160, 130), (252, 112)]
    poly([Q(*p) for p in upper], ink, 5)
    poly([Q(*p) for p in lower], ink, 5)
    ex, ey = P(*Q(372, 62))
    d.ellipse((ex - 9 * k, ey - 9 * k, ex + 9 * k, ey + 9 * k), fill=ink)
    # cheek pouch: dashed oval behind the corner of the mouth
    cx0, cy0 = P(*Q(270, 104))
    cx1, cy1 = P(*Q(350, 168))
    for a in range(0, 360, 24):
        d.arc((cx0, cy0, cx1, cy1), a, a + 13, fill=gold, width=4 * k)
    # horny grinding pads: hatched plates on the upper and lower jaw near the back of the mouth
    for (ya, yb) in ((84, 96), (118, 130)):
        d.rounded_rectangle((*P(*Q(176, ya)), *P(*Q(246, yb))), 4 * k, outline=red, fill=(224, 83, 61, 70), width=3 * k)
        for xx in range(182, 246, 10):
            poly([Q(xx, yb - 1), Q(xx + 6, ya + 1)], red, 2)
    # where teeth would be: an empty dashed row, crossed out
    for xx in range(70, 160, 18):
        poly([Q(xx, 92), Q(xx + 8, 92)], dim, 2)
    poly([Q(96, 98), Q(128, 120)], red, 4)
    poly([Q(128, 98), Q(96, 120)], red, 4)
    lab = F["ui_latin_file"]
    d.text(P(*Q(14, 196)), "NO TEETH", font=F_(lab, 26), fill=red)
    d.text(P(*Q(14, 230)), ov["no_teeth"], font=F_(F["ui_cjk_file"], 26), fill=ink)
    poly([Q(112, 192), Q(112, 126)], dim, 2)
    d.text(P(*Q(176, 196)), "GRINDING PADS", font=F_(lab, 26), fill=red)
    d.text(P(*Q(176, 230)), ov["pads"], font=F_(F["ui_cjk_file"], 26), fill=ink)
    poly([Q(212, 192), Q(212, 132)], dim, 2)
    pf = F_(F["ui_cjk_file"], 26)
    d.text(P(*Q(274, -62)), ov["pouch"], font=pf, fill=gold)
    # the English label starts after the measured width of the Chinese one, so the two never overlap
    d.text(P(*Q(274 + pf.getlength(ov["pouch"]) / k + 10, -56)), "cheek pouch", font=F_(F["ui_latin_regular_file"], 20), fill=dim)
    poly([Q(310, -26), Q(312, 104)], dim, 2)
    yy = oy + 286
    for t, f, c in ((ov["l1"], F["ui_cjk_file"], ink), (ov["l2"], F["ui_cjk_file"], ink), (ov["l3"], F["ui_cjk_regular_file"], dim)):
        ft = fit_font(f, 30 * k, t, (w - 52) * k)
        d.text(P(26, yy), t, font=ft, fill=c)
        yy += 46
    im = im.resize((Wf, Hf), Image.LANCZOS)
    p = out / f"ov_{ov['id']}.png"
    im.save(p)
    return p


def tail_diagram(ov, cfg, out):
    """EP06: clean line drawing of a platypus seen from above - body, webbed feet and the broad flat tail, whose fat store is
    hatched in gold. Facts only: the tail stores fat and steadies the animal in water. It is never drawn as food."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    x0, y0, w, h = ov["box"]
    k = 2
    im = Image.new("RGBA", (Wf * k, Hf * k), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 * k, (y0 + 12) * k, (x0 + w) * k, (y0 + h + 12) * k), 30 * k, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k), 30 * k, fill=(18, 23, 31, 230), outline=(201, 164, 90, 255), width=3 * k)
    gold, ink, dim = (201, 164, 90, 255), (236, 240, 244, 255), (150, 162, 176, 255)

    def F_(path, size):
        return font(path, size * k)

    def P(x, y):
        return ((x0 + x) * k, (y0 + y) * k)

    def poly(pts, col, wd):
        d.line([P(*p) for p in pts], fill=col, width=wd * k, joint="curve")

    cjk, lat = F["ui_cjk_file"], F["ui_latin_file"]
    d.text(P(30, 24), "FIELD NOTE · 生物筆記", font=F_(cjk, 24), fill=gold)
    d.text(P(30, 60), ov["title"], font=F_(cjk, 40), fill=ink)
    cy = 252
    # tail (right): a broad paddle; the hatching is clipped to an inset copy of the outline
    top = [(262, -26), (300, -46), (350, -60), (400, -60), (440, -44), (462, -16)]
    tail = [(x, cy + y) for x, y in top] + [(x, cy - y) for x, y in top[::-1]]
    cx = sum(p[0] for p in tail) / len(tail)
    inset = [(cx + (x - cx) * 0.8, cy + (y - cy) * 0.74) for x, y in tail]
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon([P(*p) for p in inset], fill=255)
    ht = Image.new("RGBA", im.size, (74, 66, 48, 255))
    hd = ImageDraw.Draw(ht)
    for xx in range(180, 560, 13):
        hd.line([P(xx, cy + 80), P(xx + 90, cy - 80)], fill=gold, width=3 * k)
    im.paste(ht, (0, 0), Image.composite(mask, Image.new("L", im.size, 0), mask))
    d = ImageDraw.Draw(im)
    poly(inset + inset[:1], gold, 3)
    poly(tail, ink, 5)
    # body, head and bill (left), seen from above
    body = [(262, -26), (240, -50), (190, -62), (140, -54), (112, -36), (88, -36), (74, -22)]
    poly([(x, cy + y) for x, y in body], ink, 5)
    poly([(x, cy - y) for x, y in body], ink, 5)
    bill = [(74, -22), (44, -28), (26, -14), (22, 0), (26, 14), (44, 28), (74, 22)]
    poly([(x, cy + y) for x, y in bill], ink, 5)
    poly([(74, cy - 22), (74, cy + 22)], dim, 3)
    for s in (-1, 1):
        ex, ey = P(94, cy + 20 * s)
        d.ellipse((ex - 5 * k, ey - 5 * k, ex + 5 * k, ey + 5 * k), fill=ink)
        poly([(136, cy + 54 * s), (122, cy + 82 * s), (146, cy + 88 * s), (164, cy + 58 * s)], ink, 4)
        poly([(214, cy + 58 * s), (222, cy + 82 * s), (246, cy + 80 * s), (244, cy + 48 * s)], ink, 4)
    # labels: fat reserves under the tail, stabilizer above it (water lines show the swimming role)
    poly([(372, cy + 34), (372, 362)], dim, 2)
    t, f = "FAT RESERVES", F_(lat, 26)
    d.text(P(474 - f.getlength(t) / k, 366), t, font=f, fill=gold)
    f = F_(cjk, 28)
    d.text(P(474 - f.getlength(ov["fat"]) / k, 400), ov["fat"], font=f, fill=ink)
    d.text(P(30, 366), "STABILIZER", font=F_(lat, 26), fill=dim)
    d.text(P(30, 400), ov["stab"], font=F_(cjk, 28), fill=ink)
    poly([(100, 362), (100, 350), (278, 350), (278, cy + 44)], dim, 2)
    for yy in (cy - 84, cy + 84):
        poly([(330 + i * 6, yy + 4 * math.sin(i * 0.9)) for i in range(22)], (110, 150, 190, 255), 3)
    yy = 470
    for t, fp, c in ((ov["l1"], cjk, ink), (ov["l2"], cjk, ink), (ov["l3"], F["ui_cjk_regular_file"], (190, 200, 212, 255))):
        d.text(P(26, yy), t, font=fit_font(fp, 30 * k, t, (w - 52) * k), fill=c)
        yy += 52
    im = im.resize((Wf, Hf), Image.LANCZOS)
    p = out / f"ov_{ov['id']}.png"
    im.save(p)
    return p


def bill_diagram(ov, cfg, out):
    """EP07: clean line drawing - the platypus bill in section (side view) with its electroreceptors as gold dots along the skin, and a live
    shrimp surrounded by faint rings (the weak field of its working muscles). Facts only: the bill receives, nothing leaves it."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    x0, y0, w, h = ov["box"]
    k = 2
    im = Image.new("RGBA", (Wf * k, Hf * k), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 * k, (y0 + 12) * k, (x0 + w) * k, (y0 + h + 12) * k), 30 * k, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k), 30 * k, fill=(18, 23, 31, 230), outline=(201, 164, 90, 255), width=3 * k)
    gold, ink, dim, field = (232, 190, 104, 255), (236, 240, 244, 255), (150, 162, 176, 255), (126, 200, 216, 255)

    def F_(path, size):
        return font(path, size * k)

    def P(x, y):
        return ((x0 + x) * k, (y0 + y) * k)

    def poly(pts, col, wd):
        d.line([P(*p) for p in pts], fill=col, width=wd * k, joint="curve")

    def curve(p0, p1, p2, p3, n=28):
        q = []
        for i in range(n + 1):
            t = i / n
            q.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * e for a, b, c, e in zip(p0, p1, p2, p3)))
        return q

    cjk, lat = F["ui_cjk_file"], F["ui_latin_file"]
    d.text(P(30, 24), "FIELD NOTE · 生物筆記", font=F_(cjk, 24), fill=gold)
    d.text(P(30, 60), ov["title"], font=F_(cjk, 40), fill=ink)
    # head (left, cropped by a soft curve) with a closed eye; the bill points right
    cy = 232
    up = curve((26, cy - 64), (90, cy - 78), (112, cy - 34), (150, cy - 28)) + curve((150, cy - 28), (200, cy - 24), (246, cy - 20), (268, cy - 6))[1:]
    gum = curve((268, cy - 6), (262, cy + 6), (200, cy + 4), (132, cy + 6))
    lo = curve((132, cy + 10), (190, cy + 14), (226, cy + 16), (240, cy + 24)) + curve((240, cy + 24), (224, cy + 40), (150, cy + 38), (112, cy + 46))[1:]
    chin = curve((112, cy + 46), (84, cy + 58), (52, cy + 64), (26, cy + 62), 14)
    poly(up, ink, 5)
    poly(gum, ink, 4)
    poly(lo, ink, 5)
    poly(chin, ink, 5)
    poly(curve((64, cy - 26), (74, cy - 16), (90, cy - 16), (100, cy - 26), 12), ink, 5)   # closed eye
    for i in range(3):
        poly([(70 + 12 * i, cy - 17 + (i == 1) * 2), (67 + 13 * i, cy - 8 + (i == 1) * 2)], ink, 3)
    # receptors: dots just inside the skin of the upper and lower bill
    for pts, off, a, b in ((up, 10, 32, 56), (lo, -9, 32, 52), (up, 19, 34, 50)):
        for q in pts[a:b:2]:
            X, Y = P(q[0], q[1] + off)
            d.ellipse((X - 3.6 * k, Y - 3.6 * k, X + 3.6 * k, Y + 3.6 * k), fill=gold)
    # live shrimp (right) with its weak field: broken rings that fade outwards
    sx, sy = 398, cy + 6
    for i, r in enumerate((44, 62, 80, 98)):
        col = field[:3] + (230 - 52 * i,)
        for a in range(0, 360, 18):
            d.arc((*P(sx - r, sy - r * 0.8), *P(sx + r, sy + r * 0.8)), a, a + 11, fill=col, width=3 * k)
    back = curve((sx - 30, sy + 2), (sx - 22, sy - 26), (sx + 20, sy - 24), (sx + 28, sy + 8))
    belly = curve((sx + 28, sy + 8), (sx + 8, sy - 4), (sx - 8, sy + 2), (sx - 30, sy + 2))
    poly(back, ink, 4)
    poly(belly, ink, 4)
    poly([(sx + 28, sy + 8), (sx + 20, sy + 22), (sx + 38, sy + 20), (sx + 28, sy + 8)], ink, 4)
    for i in range(4):
        xx = sx - 18 + 10 * i
        poly([(xx, sy + 1 - i), (xx - 4, sy + 14)], ink, 3)
        poly([(xx + 4, sy - 17 + abs(i - 1) * 1.5), (xx + 6, sy - 3)], dim, 2)
    poly(curve((sx - 30, sy + 2), (sx - 40, sy - 12), (sx - 46, sy - 22), (sx - 34, sy - 34), 10), ink, 2)
    X, Y = P(sx - 22, sy - 5)
    d.ellipse((X - 3 * k, Y - 3 * k, X + 3 * k, Y + 3 * k), fill=ink)
    # labels
    poly([(196, cy + 34), (196, 326), (150, 344)], dim, 2)
    d.text(P(30, 348), "ELECTRORECEPTORS", font=F_(lat, 25), fill=gold)
    d.text(P(30, 382), ov["rec"], font=F_(cjk, 27), fill=ink)
    f = F_(lat, 25)
    d.text(P(w - 26 - f.getlength("LIVE PREY") / k, 348), "LIVE PREY", font=f, fill=field)
    f = F_(cjk, 27)
    d.text(P(w - 26 - f.getlength(ov["prey"]) / k, 382), ov["prey"], font=f, fill=ink)
    d.line([P(28, 436), P(w - 28, 436)], fill=(70, 80, 94, 255), width=2 * k)
    yy = 456
    for t, fp, c in ((ov["l1"], cjk, ink), (ov["l2"], cjk, ink), (ov["l3"], F["ui_cjk_regular_file"], (190, 200, 212, 255))):
        d.text(P(26, yy), t, font=fit_font(fp, 30 * k, t, (w - 52) * k), fill=c)
        yy += 54
    im = im.resize((Wf, Hf), Image.LANCZOS)
    p = out / f"ov_{ov['id']}.png"
    im.save(p)
    return p


def fluor_diagram(ov, cfg, out):
    """EP08: clean line drawing - UV arrows go into the fur, blue-green visible arrows come back out. Nothing is emitted without UV."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    x0, y0, w, h = ov["box"]
    k = 2
    im = Image.new("RGBA", (Wf * k, Hf * k), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 * k, (y0 + 12) * k, (x0 + w) * k, (y0 + h + 12) * k), 30 * k, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k), 30 * k, fill=(18, 23, 31, 235), outline=(201, 164, 90, 255), width=3 * k)
    gold, ink, dim = (232, 190, 104, 255), (236, 240, 244, 255), (150, 162, 176, 255)
    uv, cyan, fur = (176, 130, 255, 255), (64, 236, 206, 255), (196, 146, 100, 255)
    cjk, lat = F["ui_cjk_file"], F["ui_latin_file"]

    def P(x, y):
        return ((x0 + x) * k, (y0 + y) * k)

    def poly(pts, col, wd):
        d.line([P(*p) for p in pts], fill=col, width=wd * k, joint="curve")

    def text(x, y, t, fp, size, col, anchor="la"):
        d.text(P(x, y), t, font=font(fp, size * k), fill=col, anchor=anchor)

    def wave(p, q, col, amp=7, waves=4, wd=5):
        """wavy ray from p to q with a solid arrow head at q"""
        L_ = math.hypot(q[0] - p[0], q[1] - p[1])
        ux, uy = (q[0] - p[0]) / L_, (q[1] - p[1]) / L_
        body = L_ - 24
        poly([(p[0] + ux * s_ - uy * amp * math.sin(2 * math.pi * waves * s_ / body), p[1] + uy * s_ + ux * amp * math.sin(2 * math.pi * waves * s_ / body))
              for s_ in [body * i / 60 for i in range(61)]], col, wd)
        d.polygon([P(*q), P(q[0] - ux * 28 - uy * 14, q[1] - uy * 28 + ux * 14), P(q[0] - ux * 28 + uy * 14, q[1] - uy * 28 - ux * 14)], fill=col)

    text(30, 24, "FIELD NOTE · 生物筆記", cjk, 24, gold)
    text(30, 60, ov["title"], cjk, 40, ink)
    f = fit_font(lat, 36 * k, "BIOFLUORESCENCE", (w - 60) * k)
    d.text(P(30, 114), "BIOFLUORESCENCE", font=f, fill=cyan)
    # fur: a skin line with slightly curved hairs
    sy = 440
    poly([(30, sy), (w - 30, sy)], fur, 5)
    for i in range(25):
        x = 40 + i * (w - 80) / 24
        hh = 48 + 10 * math.sin(i * 1.9)
        poly([(x, sy), (x + 4, sy - hh * 0.5), (x + 13, sy - hh)], fur, 4)
    text(w / 2, sy + 12, ov["fur"], cjk, 28, fur, "ma")
    # UV in (left, downwards), blue-green light out (right, upwards)
    for i in range(3):
        wave((44 + i * 58, 218), (112 + i * 58, 372), uv)
        wave((290 + i * 58, 372), (358 + i * 58, 218), cyan, amp=9, waves=3)
    text(30, 172, ov["uv"], cjk, 28, uv)
    text(w - 28, 172, ov["vis"], cjk, 28, cyan, "ra")
    d.line([P(28, 500), P(w - 28, 500)], fill=(70, 80, 94, 255), width=2 * k)
    yy = 518
    for t, fp, c in ((ov["l1"], cjk, ink), (ov["l2"], cjk, ink)):
        d.text(P(28, yy), t, font=fit_font(fp, 31 * k, t, (w - 56) * k), fill=c)
        yy += 52
    im = im.resize((Wf, Hf), Image.LANCZOS)
    p = out / f"ov_{ov['id']}.png"
    im.save(p)
    return p


def critic_textures(ep, cfg, script):
    """EP05: the notebook page Mr. Bear writes in (a few scribbled lines and a heading)."""
    out = build_dir(ep) / "tex"
    im = Image.new("RGB", (512, 640), "#f4efe2")
    d = ImageDraw.Draw(im)
    for y in range(90, 640, 44):
        d.line((24, y, 488, y), fill="#b9c7d6", width=3)
    d.line((70, 0, 70, 640), fill="#d98c8c", width=3)
    F = cfg["fonts"]
    d.text((90, 28), "TASTING NOTES", font=font(F["ui_latin_file"], 40), fill="#2a2f3a")
    import random as _r
    r = _r.Random(5)
    for row in range(4):
        x, y = 92, 104 + row * 44
        pts = [(x, y + 18)]
        while x < 300 + row * 40:
            x += r.randint(8, 16)
            pts.append((x, y + 18 + r.randint(-9, 9)))
        d.line(pts, fill="#22314a", width=4, joint="curve")
    im.save(out / "notebook.png")


def party_textures(ep, cfg, script):
    """EP04 props: PLEASE WAIT paddle face, Patrick's name badge and the SECURITY badge that replaces it."""
    F = cfg["fonts"]
    out = build_dir(ep) / "tex"
    im = Image.new("RGB", (780, 450), "#f3ead6")
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 766, 436), outline="#7a1f28", width=10)
    for i, t in enumerate(("PLEASE", "WAIT")):
        f = fit_font(F["ui_latin_file"], 150, t, 700)
        w = d.textlength(t, font=f)
        d.text(((780 - w) / 2, 40 + i * 185), t, font=f, fill="#7a1f28")
    im.save(out / "sign.png")
    for key, rows in (("badge", [("PATRICK", "#1d2026", "#e9e2cf")]),
                      ("badge_security", [("PATRICK", "#1d2026", "#e9e2cf"), ("SECURITY", "#ffffff", "#b3202a")])):
        H = 300 if key == "badge" else 410
        im = Image.new("RGB", (600, H), "#e9e2cf")
        d = ImageDraw.Draw(im)
        y = 0
        for t, fg, bg in rows:
            hh = 300 if len(rows) == 1 else (230 if t == "PATRICK" else 180)
            d.rectangle((0, y, 600, y + hh), fill=bg)
            f = fit_font(F["ui_latin_file"], 120 if t == "PATRICK" else 112, t, 520)
            w = d.textlength(t, font=f)
            d.text(((600 - w) / 2, y + (hh - f.size) / 2 - 12), t, font=f, fill=fg)
            y += hh
        im.save(out / f"{key}.png")


def end_title(cfg, script, out):
    if script.get("end_lines"):
        return end_title_lines(cfg, script, out)
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    im = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = cfg["series"]
    f1 = font(F["ui_cjk_file"], 92)
    f2 = font(F["ui_latin_file"], 50)
    f3 = font(F["ui_cjk_regular_file"], 38)
    y = 300
    for txt, f, col, dy in ((s["zh"], f1, (246, 240, 228, 255), 120), (s["en"].upper(), f2, (201, 164, 90, 255), 90),
                            (f"EP.{script['episode']:02d}  {script['title']['zh']}", f3, (220, 226, 232, 255), 56),
                            (script["title"]["en"], font(F["ui_latin_regular_file"], 34), (170, 182, 196, 255), 0)):
        w = d.textlength(txt, font=f)
        x = (Wf - w) / 2
        # soft shadow for legibility over the scene
        sh = Image.new("RGBA", (Wf, Hf), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x, y + 4), txt, font=f, fill=(0, 0, 0, 200))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        d.text((x, y), txt, font=f, fill=col)
        y += dy
    p = out / "end_title.png"
    im.save(p)
    return p


def phone_texture(ep, cfg, script):
    """Lock screen of Mr. Bear's phone: time, date, and a red, nearly empty battery that reads at 1080 px."""
    F = cfg["fonts"]
    W, H = 600, 1290
    im = Image.new("RGB", (W, H), "#0b0f16")
    d = ImageDraw.Draw(im)
    for y in range(H):  # quiet night gradient
        k = y / H
        d.line((0, y, W, y), fill=(int(14 + 18 * k), int(20 + 22 * k), int(34 + 30 * k)))
    d.text((W / 2, 150), "21:52", font=font(F["ui_latin_regular_file"], 120), fill="#e9edf2", anchor="mm")
    d.text((W / 2, 245), "Thursday", font=font(F["ui_latin_regular_file"], 40), fill="#9aa6b5", anchor="mm")
    pct = script["phone"]["battery"]
    # big battery glyph, 1% sliver in red
    bx0, by0, bx1, by1 = 120, 520, 450, 680
    d.rounded_rectangle((bx0, by0, bx1, by1), 28, outline="#e9edf2", width=12)
    d.rounded_rectangle((bx1 + 8, 570, bx1 + 34, 630), 8, fill="#e9edf2")
    d.rounded_rectangle((bx0 + 22, by0 + 22, bx0 + 40, by1 - 22), 6, fill="#ff3b30")
    d.text((W / 2, 800), pct, font=font(F["ui_latin_file"], 150), fill="#ff3b30", anchor="mm")
    d.text((W / 2, 930), "Low Battery", font=font(F["ui_latin_file"], 44), fill="#e9edf2", anchor="mm")
    d.rounded_rectangle((W / 2 - 90, H - 40, W / 2 + 90, H - 30), 5, fill="#c8ced6")
    p = build_dir(ep) / "tex" / "phone.png"
    im.save(p)
    return p


def gut_diagram(ov, cfg, out):
    """EP03: line diagram of a platypus gut for the viewer. Bill -> oesophagus -> straight into the intestine;
    where a stomach would sit there is only an empty dashed outline. Drawn at 2x and downsampled for clean lines."""
    F = cfg["fonts"]
    Wf, Hf = cfg["video"]["width"], cfg["video"]["height"]
    x0, y0, w, h = ov["box"]
    k = 2
    im = Image.new("RGBA", (Wf * k, Hf * k), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(((x0) * k, (y0 + 12) * k, (x0 + w) * k, (y0 + h + 12) * k), 30 * k, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * k)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k), 30 * k, fill=(18, 23, 31, 226), outline=(201, 164, 90, 255), width=3 * k)
    gold, ink, dim, red = (201, 164, 90, 255), (236, 240, 244, 255), (150, 162, 176, 255), (224, 83, 61, 255)

    def F_(path, size):
        return font(path, size * k)

    d.text(((x0 + 40) * k, (y0 + 30) * k), "FIELD NOTE · 生物筆記", font=F_(F["ui_cjk_file"], 26), fill=gold)
    cx = x0 + w * 0.47
    # bill (top) - a rounded platypus bill outline, seen from the front-ish
    by = y0 + 120
    d.rounded_rectangle(((cx - 70) * k, by * k, (cx + 70) * k, (by + 58) * k), 26 * k, outline=ink, width=5 * k)
    d.text(((cx + 90) * k, (by + 6) * k), "嘴", font=F_(F["ui_cjk_file"], 40), fill=ink)
    # oesophagus: a tube straight down
    t0, t1 = by + 58, y0 + h * 0.47
    for xo in (-14, 14):
        d.line(((cx + xo) * k, t0 * k, (cx + xo) * k, t1 * k), fill=ink, width=5 * k)
    d.text(((cx + 40) * k, (t0 + 40) * k), "食道", font=F_(F["ui_cjk_file"], 40), fill=ink)
    d.text(((cx + 40) * k, (t0 + 92) * k), "oesophagus", font=F_(F["ui_latin_regular_file"], 28), fill=dim)
    # where a stomach would be: dashed empty outline + a small red cross
    gx, gy, gr = cx - 108, t1 - 40, 60
    import math as _m
    for a in range(0, 360, 20):
        a0, a1 = _m.radians(a), _m.radians(a + 11)
        d.arc(((gx - gr) * k, (gy - gr * 0.75) * k, (gx + gr) * k, (gy + gr * 0.75) * k), a, a + 11, fill=dim, width=4 * k)
    d.line(((gx - 20) * k, (gy - 20) * k, (gx + 20) * k, (gy + 20) * k), fill=red, width=6 * k)
    d.line(((gx - 20) * k, (gy + 20) * k, (gx + 20) * k, (gy - 20) * k), fill=red, width=6 * k)
    d.text(((gx - 34) * k, (gy + gr * 0.75 + 10) * k), "胃？", font=F_(F["ui_cjk_file"], 40), fill=dim)
    # intestine: the tube continues straight into a few loops
    ix, iy = cx, t1
    pts = [(ix, iy)]
    loops = [(cx, t1 + 40), (cx + 120, t1 + 70), (cx - 90, t1 + 120), (cx + 120, t1 + 170), (cx - 90, t1 + 220), (cx + 60, t1 + 262), (cx + 60, t1 + 300)]
    pts += loops
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d.line((xa * k, ya * k, xb * k, yb * k), fill=ink, width=22 * k, joint="curve")
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d.line((xa * k, ya * k, xb * k, yb * k), fill=(18, 23, 31, 255), width=12 * k, joint="curve")
    d.line(((cx - 14) * k, t1 * k, (cx + 14) * k, t1 * k), fill=(18, 23, 31, 255), width=6 * k)
    d.text(((cx + 140) * k, (t1 + 120) * k), "腸", font=F_(F["ui_cjk_file"], 40), fill=ink)
    d.text(((cx + 100) * k, (t1 + 172) * k), "intestine", font=F_(F["ui_latin_regular_file"], 28), fill=dim)
    d.text(((x0 + 40) * k, (y0 + h - 70) * k), ov["zh"], font=F_(F["ui_cjk_file"], 36), fill=ink)
    im = im.resize((Wf, Hf), Image.LANCZOS)
    p = out / f"ov_{ov['id']}.png"
    im.save(p)
    return p


def main(ep):
    cfg = series_cfg()
    script = load(episode_dir(ep) / "script.json")
    screen_textures(ep, cfg, script)
    if "phone" in script:
        phone_texture(ep, cfg, script)
    out = build_dir(ep) / "overlay"
    out.mkdir(exist_ok=True)
    for c in script["cards"]:
        info_card(c, cfg, out)
    for ov in script.get("overlays", []):
        if ov["kind"] == "gut_diagram":
            gut_diagram(ov, cfg, out)
        elif ov["kind"] == "spur_diagram":
            spur_diagram(ov, cfg, out)
        elif ov["kind"] == "pad_diagram":
            pad_diagram(ov, cfg, out)
        elif ov["kind"] == "tail_diagram":
            tail_diagram(ov, cfg, out)
        elif ov["kind"] == "bill_diagram":
            bill_diagram(ov, cfg, out)
        elif ov["kind"] == "fluor_diagram":
            fluor_diagram(ov, cfg, out)
    if script.get("hook"):
        hook_title(script, cfg, out)
    if script.get("party") or script.get("badges"):
        party_textures(ep, cfg, script)
    if script.get("critic"):
        critic_textures(ep, cfg, script)
    end_title(cfg, script, out)
    print("graphics ok")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "ep01_no_milk")
