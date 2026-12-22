"""Writes episodes/ep05_toothless_critic/{script,props,shots,acting,sound}.json and script.md. Run from the episode root.

EP05 keeps EP04's retention cut: the hook title, Mr. Bear holding the tasting plate and Patrick behind the bar are all on
screen at frame 0, the first line starts at 0.3 s, and every line / manager message follows the previous one after a
fixed 0.28 s gap (start times are computed here from the real Kokoro durations in build/<ep>/voice_manifest.json).
"""
import json
import os

EP = "ep05_toothless_critic"
ED = f"episodes/{EP}/"


def dump(name, d):
    with open(ED + name, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ script
# (id, beat, who, en, zh, sentence_pause) in spoken order; manager messages are ("M", id, screen, seconds on screen, zh)
SEQ = [
    ("L01", "B1", "bear", "Taste this. Critic.", "嚐嚐這個。評論家。", 0.3),
    ("L02", "B1", "patrick", "I have no teeth.", "我沒有牙齒。", None),
    ("M", "M1", "mouth", 1.9, "經理：派崔克。張嘴。"),
    ("L03", "B2", "patrick", "That is the problem.", "問題就在這裡。", None),
    ("L04", "B3", "patrick", "Adults lose our teeth.", "成年後牙齒會脫落。", None),
    ("L05", "B3", "patrick", "We grind with pads instead.", "我們改用研磨墊。", None),
    ("L06", "B3", "bear", "Built-in equipment.", "內建設備。", None),
    ("M", "M2", "grinder", 2.0, "經理：完美。\\N你現在是磨豆機。"),
    ("L07", "B4", "patrick", "I am security.", "我是保全。", None),
    ("M", "M3", "three", 1.8, "經理：現在你有三份工作。"),
    ("L08", "B5", "patrick", "Cheek pouches. For storage.", "頰囊。用來存放。", 0.3),
    ("L09", "B5", "patrick", "Still not a grinder.", "還不是磨豆機。", None),
    ("L10", "B5", "bear", "Notes taken.", "筆記完成。", None),
    ("M", "M4", "coffee", 2.0, "經理：一杯咖啡。現磨。"),
    ("L11", "B6", "patrick", "By hand. Apparently.", "用手搖。顯然。", 0.3),
    ("L12", "B7", "patrick", "No teeth. Three jobs.", "沒牙齒。三份工作。", 0.3),
    ("L13", "B7", "patrick", "Still no raise.", "還是沒加薪。", None),
]
GAP, T0 = 0.26, 0.30
_man = f"build/{EP}/voice_manifest.json"
DURS = {k: v["dur"] for k, v in json.load(open(_man, encoding="utf-8")).items()} if os.path.exists(_man) else {}
lines, MANAGER, t = [], [], T0
for e in SEQ:
    if e[0] == "M":
        MANAGER.append({"id": e[1], "t": [round(t, 2), round(t + e[3], 2)], "screen": e[2], "zh": e[4]})
        t += e[3] + GAP
    else:
        i, b, w, en, zh, sp = e
        d = dict(id=i, beat=b, who=w, at=round(t, 2), en=en, zh=zh)
        if sp:
            d["sentence_pause"] = sp
        lines.append(d)
        t += DURS.get(i, 1.8) + GAP
LAST_END = t - GAP
END_T0 = round(LAST_END + 0.15, 2)
DUR = round(END_T0 + 2.2, 1)
AT = {ln["id"]: ln["at"] for ln in lines}
AT.update({m["id"]: m["t"][0] for m in MANAGER})

script = {
    "episode": 5,
    "title": {"en": "The Toothless Food Critic", "zh": "沒有牙齒，還是升職了"},
    "duration_s": DUR,
    "trait": {
        "subject": "platypus",
        "facts": [
            "Adult platypuses have no teeth. Juveniles have true teeth (molars/premolars) that are shed around the time they leave "
            "the nesting burrow and start eating solid food; adults grind prey into a fine paste between rough horny (keratin) "
            "pads at the back of the jaws (Australian Platypus Conservancy, Some platypus myths, https://platypus.asn.au/platypus-myths/; "
            "San Diego Zoo, Platypus, https://animals.sandiegozoo.org/animals/platypus).",
            "Cheek pouches store prey while the platypus is underwater; it eats at the surface (same sources).",
            "Myth avoided: 'platypuses use gravel to help mash their food'. APC calls this a myth - mud or sand in the cheek pouches "
            "is an incidental inconvenience; the pads grind on their own. (The San Diego Zoo page repeats the gravel claim, so it is "
            "not used as a source for that point.)"],
        "rules": [
            "Never present grit, sand or gravel as a grinding tool; grit is not mentioned at all.",
            "The joke is the manager's logic (grinding pads = built-in coffee grinder), not wrong biology.",
            "Patrick still wears the SECURITY badge from EP04 (continuity gag: 'I am security.').",
            "Only two speaking characters; the manager is text on the register screen only (no voice, no face).",
        ],
    },
    "beats": [{"id": "B1", "t": [0, AT["M1"] - 0.1], "name": "Cold open: the tasting plate"},
              {"id": "B2", "t": [AT["M1"] - 0.1, AT["L04"] - 0.1], "name": "The manager notices"},
              {"id": "B3", "t": [AT["L04"] - 0.1, AT["M2"] - 0.1], "name": "Biology"},
              {"id": "B4", "t": [AT["M2"] - 0.1, AT["L08"] - 0.1], "name": "Promotion"},
              {"id": "B5", "t": [AT["L08"] - 0.1, AT["M4"] - 0.1], "name": "Tasting montage"},
              {"id": "B6", "t": [AT["M4"] - 0.1, AT["L12"] - 0.1], "name": "Reversal: one coffee"},
              {"id": "B7", "t": [AT["L12"] - 0.1, DUR], "name": "Ending"}],
    "lines": lines,
    "manager": [{"id": m["id"], "t": m["t"], "zh": m["zh"]} for m in MANAGER],
    "screens": [
        {"id": "idle", "kind": "idle", "en": "BAR · CRITIC NIGHT\nTASTING MENU", "item": "1 ×  Chef's bites", "zh": ""},
        {"id": "mouth", "kind": "message", "en": "PATRICK.\nOPEN YOUR MOUTH.", "zh": "派崔克。張嘴。"},
        {"id": "grinder", "kind": "message", "en": "PERFECT.\nYOU ARE THE GRINDER NOW.", "zh": "完美。你現在是磨豆機。"},
        {"id": "three", "kind": "message", "en": "NOW YOU ARE\nTHREE JOBS.", "zh": "現在你有三份工作。"},
        {"id": "coffee", "kind": "message", "en": "ONE COFFEE.\nFRESHLY GROUND.", "zh": "一杯咖啡。現磨。"},
    ],
    "cards": [],
    "hook": {"t": [0.0, 2.6], "y": 130, "en": ["NO TEETH.", "STILL PROMOTED."], "zh": "沒有牙齒，還是升職了"},
    "overlays": [{"id": "pads", "kind": "pad_diagram", "t": [round(AT["L04"] - 0.15, 2), round(AT["L06"] - 0.25, 2)],
                  "box": [548, 290, 500, 660], "title": "鴨嘴獸的嘴", "no_teeth": "沒有牙齒", "pads": "角質研磨墊", "pouch": "頰囊",
                  "l1": "成年後沒有牙齒（幼年的牙會脫落）", "l2": "顎後方的角質研磨墊把食物磨成糊",
                  "l3": "頰囊：水下暫存獵物，浮上水面再吃"}],
    "end_title": {"t": [END_T0, DUR], "y": 250},
    "end_lines": [
        {"text": "INSTINCT SERVICE  EP.05", "font": "ui_latin_file", "size": 58, "color": [201, 164, 90], "stroke": 3},
        {"text": "THE TOOTHLESS FOOD CRITIC", "font": "ui_latin_file", "size": 84, "color": [246, 240, 228], "stroke": 4, "gap": 10},
        {"text": "成年鴨嘴獸沒有牙齒", "font": "ui_cjk_file", "size": 64, "color": [255, 255, 255], "stroke": 4},
        {"text": "用研磨墊磨食物", "font": "ui_cjk_file", "size": 64, "color": [255, 255, 255], "stroke": 4},
    ],
    "party": True,
    "critic": True,
    "clock": "21:47",
    "verify": {"keymoments": []},
}

# ------------------------------------------------------------------ layout (world metres; bar top z = 1.08, Patrick behind at y 0.64)
TOP = 1.08
PLATE0 = [0.42, -0.12, 1.095]     # in Mr. Bear's right paw (camera side) at frame 0, lifted a little
PLATE1 = [0.12, 0.04, TOP]        # where he pushes it
PLATE2 = [-0.16, 0.22, TOP]       # Patrick pulls it to his side
GRIND0 = [-0.64, 0.23, TOP]       # the hand grinder waits on the bar by the register; Patrick gets shooed over to it
PAT2 = [-0.5, 0.62, 0.97]         # where Patrick ends up: right paw on the crank, left paw on the grinder
NOTE = [0.05, -0.22, TOP]
PEN0 = {"pos": [0.44, -0.1, TOP + 0.005], "yaw": 70, "rot": [90, 0, 70]}
SNACK = [("shrimp0", [-0.08, 0.025, 0.013], 20), ("shrimp1", [0.0, -0.03, 0.013], -150), ("shrimp2", [0.08, 0.03, 0.013], 40),
         ("worm0", [-0.04, -0.04, 0.013], 10), ("worm1", [0.05, -0.01, 0.013], -30)]
GUESTS = [  # background diners by the tree (no lines); id, kind, outfit, hat, scale, extras, (x, y, yaw)
    ("g1", "rabbit", "#7a1f2a", "santa", 0.95, {"drink": "#d9c26a"}, (1.35, -2.75, 25)),
    ("g2", "fox", "#1f4f3a", "cone", 1.05, {"scarf": "#e8e2d6"}, (1.85, -2.9, -20)),
    ("g3", "deer", "#c9a45a", None, 1.12, {"drink": "#e0c46c"}, (0.6, -2.95, 10)),
]

props = {
    "_doc": "EP05 additions layered over series/set_forest_bar.json by src/blender/main.py. Same bar as EP01-EP03 (register back "
            "on the bar); EP04's holiday decor and Patrick's SECURITY badge stay. New: slate tasting plate with cooked shrimp and "
            "two worm-shaped bites (each its own prop, riding on the plate), a hand coffee grinder (animated crank, grounds "
            "falling into the catch cup), loose beans, Mr. Bear's notebook and pen.",
    "extras": {
        "entrance": {"wall_y": -3.6, "door": [1.95, 2.85, 2.3], "skip_tables": [1], "tree": [1.1, -3.2], "host_stand": [0.75, -2.45, -15],
                     "key_pos": [1.9, -1.6, 3.05], "key_rot": [-22, 0, 0], "key_energy": 120},
        "guests": [dict(id=g, kind=k, outfit=o, hat=h, scale=s, pos=[p[0], p[1], 0.39 * s], yaw=p[2], **x) for g, k, o, h, s, x, p in GUESTS],
        "critic": {"shrimp": 3, "worms": 2},
        "attach": {
            "badge_security": {"parent": "patrick.body", "pos": [-0.1, 0.198, 0.35], "rot": [-10, 0, -14]},
            **{n: {"parent": "prop:taste_plate", "pos": p, "rot": [0, 0, r]} for n, p, r in SNACK},
        },
    },
    "props": {"glass": {"pos": [-1.3, 0.12, TOP], "yaw": 0}, "uvlamp": {"pos": [-1.62, 0.16, TOP], "yaw": -40},
              **{k: {"pos": [0.0, 0.0, -5.0], "yaw": 0} for k in ("sign", "shades", "serve_tray", "badge")},   # EP04 kit, parked
              "taste_plate": {"pos": PLATE0, "yaw": 0}, "grinder": {"pos": GRIND0, "yaw": 0},
              "beans": {"pos": [-0.5, 0.1, TOP], "yaw": 20}, "notebook": {"pos": NOTE, "yaw": 12},
              "pen": {"pos": PEN0["pos"], "yaw": 70}},
    "grips": {
        "taste_plate": {"pos": [-0.09, -0.06, 0.008], "rot": [0, 0, 0]},        # pushed from the customer side, far corner (plate stays in view)
        "taste_plate@pull": {"pos": [0.0, 0.075, 0.008], "rot": [0, 0, 180]},   # pulled from the bartender side
        "shrimp0": {"pos": [0.0, 0.0, 0.004], "rot": [0, 0, 0]},
        "grinder": {"pos": [0.0, -0.085, 0.03], "rot": [0, 0, 0]},
        "grinder@pull": {"pos": [0.0, 0.085, 0.03], "rot": [0, 0, 180]},
        "grinder@hold": {"pos": [0.06, 0.035, 0.15], "rot": [0, 0, 90]},
        "grinder_crank": {"pos": [0.105, 0.0, 0.05], "rot": [0, 0, 0]},
        "pen": {"pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]},
    },
    "cameras": {
        "OPEN5": {"pos": [1.5, -0.12, 1.98], "look": [0.05, -0.02, 1.3], "lens": 24, "focus": [0.1, -0.1, 1.3], "fstop": 5.6},
        "PAT_MS5": {"pos": [-0.55, -1.05, 1.55], "look": [-0.18, 0.5, 1.36], "lens": 34, "focus": "patrick_head", "fstop": 3.2},
        "PAT_CU5": {"pos": [-0.6, -0.45, 1.68], "look": [-0.22, 0.62, 1.58], "lens": 38, "focus": "patrick_head", "fstop": 2.6},
        "BIO5": {"pos": [0.75, -0.25, 1.62], "look": [-0.19, 0.68, 1.47], "lens": 28, "focus": "patrick_head", "fstop": 3.2},
        "BIO5B": {"pos": [0.4, -0.15, 1.52], "look": [-0.2, 0.7, 1.52], "lens": 34, "focus": "patrick_head", "fstop": 2.8},
        "BEAR_CU5": {"pos": [0.0, 0.42, 1.76], "look": [0.32, -0.74, 1.86], "lens": 32, "focus": "bear_head", "fstop": 2.6},
        "MONT_A": {"pos": [-0.5, -0.55, 1.62], "look": [-0.22, 0.64, 1.55], "lens": 32, "focus": "patrick_head", "fstop": 2.4},
        "MONT_B": {"pos": [-0.05, -0.55, 1.55], "look": [-0.22, 0.64, 1.47], "lens": 36, "focus": "patrick_head", "fstop": 2.8},
        "MONT_C": {"pos": [0.3, 0.55, 1.7], "look": [0.15, -0.45, 1.52], "lens": 28, "focus": [0.07, -0.3, 1.3], "fstop": 4.0},
        "WIDE5": {"pos": [1.85, 0.2, 1.72], "look": [-0.1, 0.02, 1.3], "lens": 28, "focus": [-0.1, 0.1, 1.2], "fstop": 5.0},
        "GRIND_MS": {"pos": [-0.8, -0.7, 1.52], "look": [-0.6, 0.35, 1.35], "lens": 32, "focus": [-0.62, 0.3, 1.3], "fstop": 3.5},
        "GRIND_CU": {"pos": [-0.6, -0.2, 1.3], "look": [-0.63, 0.22, 1.22], "lens": 38, "focus": [-0.63, 0.2, 1.2], "fstop": 3.2},
        "END5P": {"pos": [-0.56, -0.72, 1.5], "look": [-0.48, 0.55, 1.62], "lens": 32, "focus": "patrick_head", "fstop": 3.2},
    },
}

# ------------------------------------------------------------------ shots (each 1.5-5 s)
shots = [
    [0.0, "OPEN5", {"push": 0.05}],
    ["L02.start-0.2", "PAT_MS5", {"push": 0.04}],
    ["M1.t0-0.1", "SCREEN", {"push": 0.06}],
    ["M1.t0+1.0", "PAT_CU5", {"push": 0.04}],
    ["L04.start-0.2", "BIO5", {"push": 0.04}],
    ["L05.start-0.15", "BIO5B", {"push": 0.04}],
    ["L06.start-0.2", "BEAR_CU5", {"push": 0.04}],
    ["M2.t0-0.1", "SCREEN", {"push": 0.06}],
    ["L07.start-0.2", "PAT_MS5", {"push": 0.04}],
    ["M3.t0-0.1", "SCREEN", {"push": 0.06}],
    ["L08.start-0.25", "MONT_A", {"push": 0.05}],
    ["L09.start-0.2", "MONT_B", {"push": 0.04}],
    ["L10.start-0.25", "MONT_C", {"push": 0.05}],
    ["M4.t0-0.1", "SCREEN", {"push": 0.06}],
    ["M4.t0+1.25", "WIDE5", {"push": 0.04}],
    ["L11.start+1.25", "GRIND_MS", {"push": 0.04}],
    ["L12.start-0.2", "GRIND_CU", {"push": 0.05}],
    ["L13.start-0.3", "END5P", {"push": 0.04}],
]
shots_doc = {"_doc": "[start, camera preset (series/set_forest_bar.json + episodes/ep05_toothless_critic/props.json), options]. "
                     "Times may be line/manager anchors. Same grammar as EP01-EP04.", "shots": shots}

# ------------------------------------------------------------------ acting
pat = {"root": [[0, {"pos": [-0.22, 0.64, 0.97], "yaw": 192}], ["M4.t0+1.3", {"pos": [-0.22, 0.64, 0.97], "yaw": 192}],
                ["M4.t0+2.1", {"pos": PAT2, "yaw": 188}, 0.75]],
       "channels": {}, "hands": {"L": [[0, "rest"]], "R": [[0, "rest"]]}, "blinks": []}
C = pat["channels"]
C["head"] = [[0, [-10, 6, 0]], [0.9, [6, 2, 0], 0.4],                               # glances at the plate, then at the bear
             ["L02.start", [8, 0, 0], 0.3], ["L02.end", [-16, 4, 0], 0.4],          # looks down at the plate he pulls in
             ["M1.t0+0.1", [-4, -26, 0], 0.35],                                     # the register buzzes on his right
             ["M1.t0+0.95", [14, 0, 0], 0.35], ["M1.t0+1.75", [6, 0, 0], 0.3],      # obeys: head back, bill open
             ["L03.start+0.1", [6, 0, 3], 0.3],
             ["L04.start", [8, 0, 0], 0.3], ["L05.start+0.2", [4, 0, -3], 0.4], ["L06.start", [6, 4, 0], 0.3],
             ["M2.t0+0.1", [-4, -26, 0], 0.35], ["L07.start", [8, 0, 0], 0.3],
             ["M3.t0+0.1", [-4, -26, 0], 0.35], ["M3.t1", [-12, 4, 0], 0.4],
             ["L08.start-0.6", [-18, 6, 0], 0.3], ["L08.start+0.2", [4, 0, 0], 0.35],
             ["L09.start", [2, 0, 0], 0.3], ["L10.start", [0, 10, 0], 0.4],
             ["M4.t0+0.1", [-4, -26, 0], 0.35], ["M4.t0+1.0", [-10, 8, 0], 0.4], ["L11.start", [-18, -6, 0], 0.4],
             ["L11.start+1.2", [-8, -4, 0], 0.5], ["L12.start", [-22, -10, 0], 0.5],
             ["L13.start-0.3", [6, -4, 0], 0.5], ["L13.end+0.2", [4, -4, 2], 0.6]]
C["look"] = [[0, [0.1, -0.5]], [0.9, [0, 0.1], 0.3], ["L02.end", [0.1, -0.6], 0.3], ["M1.t0+0.1", [-0.6, -0.2], 0.25],
             ["M1.t0+0.95", [0, 0.2], 0.3], ["L03.start", [0, 0.1], 0.3], ["M2.t0+0.1", [-0.6, -0.2], 0.25], ["L07.start", [0, 0.1], 0.3],
             ["M3.t0+0.1", [-0.6, -0.2], 0.25], ["L08.start-0.6", [0.1, -0.6], 0.3], ["L08.start+0.2", [0, 0.1], 0.3],
             ["L10.start", [0.3, 0.0], 0.3], ["M4.t0+0.1", [-0.6, -0.2], 0.25], ["M4.t0+1.0", [0.2, -0.5], 0.3],
             ["L11.start", [-0.2, -0.6], 0.3], ["L13.start-0.3", [0, 0.05], 0.4]]
C["mouth_open"] = [[0, 0]]
C["gape"] = [[0, 0], ["M1.t0+0.95", 1.0, 0.3], ["M1.t0+1.75", 1.0], ["M1.t0+2.05", 0.0, 0.25]]
C["worry"] = [[0, 0.3], ["L02.start", 0.45, 0.3], ["M1.t0", 0.6, 0.3], ["L04.start", 0.35, 0.4], ["M2.t0", 0.75, 0.3],
              ["L07.start", 0.85, 0.3], ["M3.t0", 0.95, 0.3], ["L08.start", 0.45, 0.4], ["M4.t0", 0.8, 0.3], ["L12.start", 0.6, 0.5]]
C["brow"] = [[0, 0.2], ["L02.start", 0.45, 0.25], ["M1.t0", 0.7, 0.2], ["L04.start", 0.2, 0.4], ["M2.t0", 0.75, 0.2],
             ["L07.start", 0.9, 0.2], ["M3.t0", 0.95, 0.2], ["L08.start", 0.3, 0.4], ["M4.t0", 0.85, 0.2], ["L13.start", 0.45, 0.4]]
C["smile"] = [[0, 0.05], ["L06.start", 0.15, 0.3], ["L07.start", 0.0, 0.2]]
C["lid"] = [[0, 0.15], ["L09.start", 0.32, 0.4], ["L10.end", 0.18, 0.4], ["L12.start", 0.3, 0.5], ["L13.start", 0.38, 0.4]]
C["bowtie_tilt"] = [[0, 11]]
C["swallow"] = [[0, 0]]
C["lean"] = [[0, 0], ["L02.end", 0], ["L02.end+0.3", 14, 0.35], ["L02.end+0.9", 14], ["L02.end+1.3", 2, 0.4],
             ["M4.t0+1.6", 0], ["M4.t0+1.9", 16, 0.3], ["M4.t0+2.5", 16], ["M4.t0+2.9", 4, 0.4]]
# montage: one shrimp goes into the bill, the cheek pouches fill, then he chews it down slowly on his pads
PICK = round(AT["L08"] - 0.2, 2)
C["pouch"] = [[0, 0], ["L08.start+0.55", 1.0, 0.45], ["L09.start+0.2", 1.0], ["L10.end", 0.25, 1.4]]
chew = []
k0 = AT["L09"] + 0.1
for i in range(9):
    t_ = k0 + i * 0.32
    chew += [[round(t_, 2), 0.22, 0.13], [round(t_ + 0.16, 2), 0.02, 0.13]]
C["mouth_open"] += [["L08.start+0.3", 0.45, 0.15], ["L08.start+0.5", 0.0, 0.15]] + chew + [[round(k0 + 9 * 0.32, 2), 0.0, 0.15]]
pat["blinks"] = [[2.2, 0.18], ["M1.t0+0.5", 0.2], ["L06.end", 0.25], ["L09.start+0.6", 0.35], ["L13.end+0.4", 0.5]]
PL, PR = pat["hands"]["L"], pat["hands"]["R"]
# L02: pulls the plate in to his side of the bar (left paw, bartender-side grip)
PL += [["L02.end+0.05", "prop:taste_plate@pull", 0.35], ["L02.end+0.35", "prop:taste_plate@pull"],
       ["L02.end+1.05", {"carry": "taste_plate", "pos": PLATE2, "rot": [0, 0, 0]}, 0.7], ["L02.end+1.15", "prop:taste_plate@pull"],
       ["L02.end+1.6", "rest", 0.4]]
# L05/L08: points at his cheek
PL += [["L08.start+1.0", {"bone": "head", "off": [-0.2, 0.14, -0.05]}, 0.3], ["L08.end-0.3", {"bone": "head", "off": [-0.2, 0.14, -0.05]}],
       ["L08.end+0.1", "rest", 0.4]]
SH_BILL = {"carry": "shrimp0", "space": "head", "pos": [0.0, 0.33, -0.075], "rot": [0, 0, 90]}
PR += [[PICK, "prop:shrimp0", 0.35], [PICK + 0.4, "prop:shrimp0"], [PICK + 0.65, SH_BILL, 0.3], ["L08.start+0.5", SH_BILL],
       ["L08.start+0.85", "rest", 0.4]]
# reversal: pulls the grinder in, holds it with the left paw and turns the crank with the right
PL += [["M4.t0+2.2", "prop:grinder@hold", 0.45]]
PR += [["M4.t0+2.25", "prop:grinder_crank", 0.45]]
props_ev = {
    "taste_plate": [[0, "grab", "bear.R", {}], ["L01.start+1.0", "release", {"place": {"pos": PLATE1, "yaw": 0}, "dur": 0.1}],
                    ["L02.end+0.35", "grab", "patrick.L", {"snap": 0.1, "grip": "taste_plate@pull"}],
                    ["L02.end+1.1", "release", {"place": {"pos": PLATE2, "yaw": 0}, "dur": 0.1}]],
    "shrimp0": [[PICK + 0.4, "grab", "patrick.R", {"snap": 0.12}]],
}

bear = {"channels": {}, "hands": {"L": [[0, "rest"]], "R": [[0, {"carry": "taste_plate", "pos": PLATE0, "rot": [0, 0, 0]}]]},
        "taps": [], "blinks": [[3.6, 0.5], ["L06.end", 0.5], ["M3.t0", 0.5]]}
B = bear["channels"]
B["head"] = [[0, [-24, -6, 0]], ["L01.start+0.5", [-14, -6, 2], 0.4], ["L01.end", [-14, -6, 0], 0.4],
             ["M1.t0+0.1", [-12, -24, 0], 0.4], ["M1.t1", [-16, -6, 0], 0.4],
             ["L04.start", [-14, -6, 0], 0.3], ["L06.start", [-12, -6, 3], 0.3], ["M2.t0+0.1", [-12, -24, 0], 0.4],
             ["L07.start", [-15, -6, 0], 0.4], ["L09.start-0.3", [-28, 18, 0], 0.4],           # writes in the notebook
             ["L10.end", [-14, -6, 0], 0.4], ["M4.t0+0.1", [-12, -24, 0], 0.4], ["M4.t0+1.0", [-24, -4, 0], 0.4],
             ["L11.start+0.5", [-16, -6, 0], 0.4]]
B["look"] = [[0, [0, -0.4]], ["L01.start+0.5", [0, 0], 0.3], ["L09.start-0.3", [0.2, -0.7], 0.3], ["L10.end", [0, 0], 0.3]]
B["lid"] = [[0, 0.4]]
B["brow"] = [[0, 0.2], ["L01.start", 0.45, 0.2], ["L01.end+0.3", 0.15, 0.4], ["L06.start", 0.5, 0.2], ["L06.end+0.4", 0.1, 0.4],
             ["L10.start", 0.4, 0.2], ["L10.end+0.4", 0.1, 0.4]]
B["frown"] = [[0, 0.35], ["L06.start", 0.1, 0.3], ["L10.start", 0.5, 0.2]]
B["lean"] = [[0, 18], ["L01.start+1.0", 18], ["L01.start+1.5", 0, 0.5],
             ["L09.start-0.4", 8, 0.4], ["L10.end+0.2", 0, 0.4],
             ["M4.t0+0.3", 0], ["M4.t0+0.6", 20, 0.3], ["M4.t0+1.4", 20], ["M4.t0+1.9", 0, 0.5]]
BL, BR = bear["hands"]["L"], bear["hands"]["R"]
BR += [["L01.start+0.95", {"carry": "taste_plate", "pos": PLATE1, "rot": [0, 0, 0]}, 0.95], ["L01.start+1.05", "prop:taste_plate"],
       ["L01.start+1.6", "rest", 0.5]]
BL += [
       # the shoo: a flat paw pushed across the bar towards Patrick, twice
       ["M4.t0+0.6", {"world": [-0.12, 0.12, 1.2]}, 0.35], ["M4.t0+0.95", {"world": [-0.05, -0.02, 1.18]}, 0.2],
       ["M4.t0+1.2", {"world": [-0.16, 0.16, 1.2]}, 0.25], ["M4.t0+1.6", {"world": [-0.16, 0.16, 1.2]}], ["M4.t0+2.1", "rest", 0.5]]
# the pen: picked up for the montage, writes in the notebook during "Notes taken.", put down
PEN_UP = {"pos": [NOTE[0] + 0.03, NOTE[1] - 0.02, TOP + 0.075], "yaw": 0, "rot": [12, 0, 0]}
pen_keys = [[0, PEN0], ["L09.start-0.45", PEN0], ["L09.start-0.05", PEN_UP, 0.4]]
w0 = AT["L09"] + 0.1
for i in range(int((AT["L10"] + 1.3 - w0) / 0.14)):
    tt = round(w0 + i * 0.14, 2)
    dx = 0.012 * ((i % 4) - 1.5) / 1.5 + 0.004 * (i // 4)
    pen_keys.append([tt, {"pos": [NOTE[0] + 0.02 + dx, NOTE[1] - 0.03 + 0.003 * (i % 2), TOP + 0.052 + 0.006 * (i % 2)], "yaw": 0, "rot": [12, 0, 0]}, 0.12])
pen_keys += [["L10.end+0.2", PEN_UP, 0.3], ["L10.end+0.75", PEN0, 0.45]]
BR += [["L09.start-0.5", "prop:pen", 0.35], ["L10.end+0.8", "prop:pen"], ["L10.end+1.3", "rest", 0.4]]

guests = {g: {"root": [[0, {"pos": [p[0], p[1], 0.39 * s], "yaw": p[2]}]],
              "channels": {"head": [[0, [-4, 0, 0]]], "lean": [[0, 0]], "drink": [[0, 1.0 if "drink" in x else 0.0]]},
              "jostle": [[0, 0.15]]} for g, k, o, h, s, x, p in GUESTS}

acting = {"_doc": "Performance for EP05. Same vocabulary as EP01-EP04 (see src/blender/perform.py). New here: 'pouch' (cheek "
                  "pouches fill), props_pose.crank / grounds / pile (hand grinder) and the 'prop:grinder_crank' hand target.",
          "patrick": pat, "bear": bear, "guests": guests, "props": props_ev, "paths": {}, "ripples": [],
          "props_pose": {
              "menu": [[0, {"pos": [-1.85, 0.05, 1.089], "rot": [0, 0, 12], "close": 1.0}]], "fridge_door": [[0, 0]], "dimmer": [[0, 0]],
              "screen": [[0, "idle"]] + [[f"{m['id']}.t0", m["screen"], 0.0] for m in MANAGER],
              "buzz": [[f"{m['id']}.t0", 0.55] for m in MANAGER],
              "move": {"door_leaf": [[0, {"pos": [2.84, -3.6, 0.0], "yaw": 0}]], "pen": pen_keys},
              "visible": {"sign": [[0, 0, 0]], "shades": [[0, 0, 0]], "badge": [[0, 0, 0]], "serve_tray": [[0, 0, 0]],
                          "shrimp0": [[0, 1, 0], ["L08.start+0.52", 0, 0]]},
              "crank": [[0, 0.0], ["L11.start+0.7", 0.0], [DUR, round((DUR - AT["L11"] - 0.7) * 0.8, 2), round(DUR - AT["L11"] - 0.7, 2)]],
              "grounds": [[0, 0.0], ["L11.start+1.3", 0.0], ["L11.start+1.7", 1.0, 0.4]],
              "pile": [[0, 0.0], ["L11.start+1.5", 0.0], [DUR, 1.0, round(DUR - AT["L11"] - 1.5, 2)]],
          },
          "lights": {}, "uv": [[0, 0]]}

sound = {
    "_doc": "Sound design for EP05. Same mixer as EP04 (holiday bed, sleigh bells, auto-ducking under every line). "
            "cues: [t, sfx, gain dB, pan]. New: crunchy hand-grinder loop, soft chewing, pen scribble.",
    "music": {"db": -27.0, "key": "F", "bpm": 88, "bells": True},
    "auto_duck": {"music_db": -7.0, "ambience_db": -4.0},
    "ambience": {"room_db": -46.0, "murmur_db": -42.0, "clink_db": -42.0, "fridge_hum_db": -50.0, "fridge_open_boost_db": 0.0},
    "shimmer": [1e9, 1e9],
    "duck": [[DUR - 3.0, DUR, -4.0, -2.0]],
    "silences": [],
    "grind": [["L11.start+0.7", DUR, -27.0]],
    "cues": [
        [0.05, "plate_slide", -29, 0.05], ["L01.start+1.0", "plate_set", -27, 0.0],
        ["L02.end+0.35", "plate_lift", -31, -0.05], ["L02.end+0.45", "plate_slide", -29, -0.05], ["L02.end+1.1", "plate_set", -27, -0.05],
        *[[f"{m['id']}.t0", "buzz", -24, -0.35] for m in MANAGER],
        *[[f"{m['id']}.t0+0.12", "notify", -27, -0.35] for m in MANAGER],
        ["M1.t0+1.0", "jacket_rustle", -36, -0.1],
        [PICK + 0.4, "spoon_pick", -33, -0.1], ["L08.start+0.52", "swallow", -32, -0.05],
        *[[round(k0 + i * 0.32, 2), "chew", -31, -0.05] for i in range(9)],
        ["L09.start-0.4", "jacket_rustle", -34, 0.2],
        *[[round(AT["L09"] + 0.15 + i * 0.42, 2), "scribble", -33, 0.25] for i in range(int((AT["L10"] + 1.2 - AT["L09"] - 0.15) / 0.42))],
        ["M4.t0+0.6", "jacket_rustle", -33, 0.15], ["M4.t0+1.35", "bear_step", -36, -0.15], ["M4.t0+1.75", "bear_step", -38, -0.25],
        ["M4.t0+2.5", "plate_set", -30, -0.25],
        [round(END_T0 + 0.3, 2), "glass_set", -32, 0.0],
    ],
}

KEY = sorted({0.0, 0.5, 1.5} | {round(AT[k] + 0.6, 1) for k in AT} | {round(END_T0 + 1.0, 1), round(DUR - 0.2, 1)})
script["verify"]["keymoments"] = KEY


SHOT_NOTE = [
    "跨吧台廣角：開場大字；黑熊先生端著試吃盤，派崔克在吧台後",
    "派崔克中景：把試吃盤拉到自己這邊",
    "收銀機螢幕：PATRICK. OPEN YOUR MOUTH.",
    "派崔克特寫：抬頭張大嘴",
    "派崔克（右側機位）＋右半邊 2D 線稿",
    "派崔克另一角度＋線稿",
    "黑熊先生特寫：Built-in equipment.",
    "收銀機螢幕：YOU ARE THE GRINDER NOW.",
    "派崔克中景：SECURITY 名牌",
    "收銀機螢幕：NOW YOU ARE THREE JOBS.",
    "蒙太奇 1：夾起一隻蝦放進嘴裡，兩頰鼓起",
    "蒙太奇 2：正面，慢慢咀嚼",
    "蒙太奇 3：黑熊先生在筆記本上寫字",
    "收銀機螢幕：ONE COFFEE. FRESHLY GROUND.",
    "廣角：黑熊先生揮手把派崔克趕到磨豆機前",
    "磨豆機中景：派崔克一手扶機身一手搖把",
    "磨豆機特寫：咖啡粉落進玻璃杯",
    "派崔克看鏡頭；片尾標題",
]


def script_md():
    who = {"bear": "黑熊先生", "patrick": "派崔克"}
    scr = {s["id"]: s for s in script["screens"]}
    ev = [(ln["at"], f"- **{ln['at']:.2f}** {who[ln['who']]}：{ln['en']}　／　{ln['zh']}") for ln in lines]
    for m in MANAGER:
        en = scr[m["screen"]]["en"].replace("\n", " / ")
        ev.append((m["t"][0], f"- **{m['t'][0]:.2f}** 收銀機螢幕（經理，至 {m['t'][1]:.2f}）：{en}　／　{m['zh'].replace(chr(92) + 'N', '')}"))
    h = script["hook"]
    ev.append((-1, f"- **0.00** 開場大字（至 {h['t'][1]:.1f}）：{' '.join(h['en'])}　／　{h['zh']}"))
    o = script["overlays"][0]
    ev.append((o["t"][0], f"- **{o['t'][0]:.2f}** 2D 線稿（至 {o['t'][1]:.2f}）：鴨嘴、頰囊、角質研磨墊，標註 NO TEETH／GRINDING PADS，"
                          f"「{o['l1']}」「{o['l2']}」「{o['l3']}」"))
    et = script["end_title"]
    ev.append((et["t"][0], f"- **{et['t'][0]:.2f}** 片尾標題（至 {et['t'][1]:.1f}）：" + " / ".join(x["text"] for x in script["end_lines"])))
    ev.sort(key=lambda e: e[0])
    out = ["# EP.05《沒有牙齒，還是升職了｜The Toothless Food Critic》劇本", "",
           f"長度 {DUR:g} 秒（1080×1920、30 fps、{int(round(DUR * 30))} 幀）。時間單位為秒，是台詞開始的時間。"
           "經理只以吧台收銀機螢幕上的文字出現，沒有聲音也沒有臉。", ""]
    for b in script["beats"]:
        out += [f"## {b['id']}｜{b['name']}（{b['t'][0]:.2f}–{b['t'][1]:.2f}）", ""]
        out += [e[1] for e in ev if b["t"][0] <= max(e[0], 0) < b["t"][1]]
        out.append("")
    # shot table, resolved against the real line times
    import re as _re
    anc = {}
    for ln in lines:
        anc[(ln["id"], "start")] = ln["at"]
        anc[(ln["id"], "end")] = ln["at"] + DURS.get(ln["id"], 1.8)
    for m in MANAGER:
        anc[(m["id"], "t0")], anc[(m["id"], "t1")] = m["t"]

    def rt(x):
        if isinstance(x, (int, float)):
            return float(x)
        g = _re.match(r"^([A-Z]\d+)\.(start|end|t0|t1)\s*(?:([+-])\s*([\d.]+))?$", x)
        return anc[(g.group(1), g.group(2))] + float(g.group(4) or 0) * (-1 if g.group(3) == "-" else 1)
    st = [rt(sh[0]) for sh in shots] + [DUR]
    out += ["## 鏡頭表", "", "| # | 開始 | 結束 | 長度 | 鏡頭 | 畫面 |", "|---|---|---|---|---|---|"]
    for i, sh in enumerate(shots):
        out.append(f"| {i + 1} | {st[i]:.2f} | {st[i + 1]:.2f} | {st[i + 1] - st[i]:.2f} | {sh[1]} | {SHOT_NOTE[i]} |")
    out.append("")
    with open(ED + "script.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    os.makedirs(ED, exist_ok=True)
    script_md()
    dump("script.json", script)
    dump("props.json", props)
    dump("shots.json", shots_doc)
    dump("acting.json", acting)
    dump("sound.json", sound)
    print(f"written: {len(lines)} lines, last line ends {LAST_END:.2f} s, duration {DUR} s")
