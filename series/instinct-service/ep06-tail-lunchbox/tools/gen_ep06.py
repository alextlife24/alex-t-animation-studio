"""Writes episodes/ep06_tail_lunchbox/{script,props,shots,acting,sound}.json and script.md. Run from the episode root.

EP06 keeps the EP04/EP05 retention cut: the hook title, Patrick holding his staff meal and Mr. Bear at the bar are all on
screen at frame 0, the first line starts at 0.3 s, and every line / manager message follows the previous one after a fixed
gap (start times are computed here from the real Kokoro durations in build/<ep>/voice_manifest.json).
"""
import json
import os

EP = "ep06_tail_lunchbox"
ED = f"episodes/{EP}/"


def dump(name, d):
    with open(ED + name, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ script
# (id, beat, who, en, zh, one_take voice options - see src/tts.py) in spoken order; manager messages are ("M", id, screen, seconds on screen, zh)
SEQ = [
    ("L01", "B1", "bear", "Staff meal?", "員工餐？", None),
    ("L02", "B1", "patrick", "Christmas dinner.", "聖誕晚餐。", None),
    ("M", "M1", "nomeal", 2.1, "經理：派崔克。\\N今晚沒有員工餐。"),
    ("L03", "B2", "patrick", "It is Christmas.", "今天是聖誕節。", None),
    ("M", "M2", "fat", 2.7, "經理：你的尾巴存了脂肪。\\N你自備晚餐。"),
    ("L04", "B3", "patrick", "That is for emergencies.", "那是應急用的。", None),
    ("L05", "B3", "patrick", "It also steadies me in water.", "游泳時也靠它穩定。", None),
    ("L06", "B3", "bear", "Built-in lunchbox.", "內建便當盒。", None),
    ("L07", "B4", "patrick", "Savings are not dinner.", "存款不是晚餐。", None),
    ("M", "M3", "savings", 2.1, "經理：沒錯。存款更好。"),
    ("L08", "B4", "patrick", "I have three jobs.", "我有三份工作。", None),
    ("L09", "B5", "bear", "Share mine.", "分我的。", None),
    ("L10", "B5", "patrick", "You are a customer.", "你是客人。", None),
    ("L11", "B5", "bear", "Tonight, family.", "今晚，是家人。", None),
    ("L12", "B5", "bear", "Eat. Before it gets cold.", "吃吧。趁熱。", {"cut": [0.15, 0.5], "pause": 0.25, "dur": 2.54}),
    ("M", "M4", "fine", 2.4, "經理：好吧。一盤。\\N為了士氣。"),
    ("L13", "B6", "patrick", "Generous.", "真大方。", None),
    ("L14", "B7", "patrick", "Merry Christmas.", "聖誕快樂。", None),
    ("L15", "B7", "bear", "Merry Christmas, Patrick.", "聖誕快樂，派崔克。", None),
    ("L16", "B7", "patrick", "Still no raise.", "還是沒加薪。", None),
]
GAP, T0 = 0.26, 0.30
_man = f"build/{EP}/voice_manifest.json"
DURS = {k: v["dur"] for k, v in json.load(open(_man, encoding="utf-8")).items()} if os.path.exists(_man) else {}
DURS["L12"] = 2.513   # the slot L12 was cut to; its re-recorded take is 7 ms shorter
lines, MANAGER, t = [], [], T0
for e in SEQ:
    if e[0] == "M":
        MANAGER.append({"id": e[1], "t": [round(t, 2), round(t + e[3], 2)], "screen": e[2], "zh": e[4]})
        t += e[3] + GAP
    else:
        i, b, w, en, zh, sp = e
        d = dict(id=i, beat=b, who=w, at=round(t, 2), en=en, zh=zh)
        if sp:
            d["one_take"] = sp
        lines.append(d)
        t += DURS.get(i, 1.8) + GAP
LAST_END = t - GAP
END_T0 = round(LAST_END + 0.15, 2)
DUR = round(END_T0 + 2.3, 1)
AT = {ln["id"]: ln["at"] for ln in lines}
AT.update({m["id"]: m["t"][0] for m in MANAGER})

script = {
    "episode": 6,
    "title": {"en": "His Tail Is a Lunchbox", "zh": "他的尾巴是便當盒"},
    "duration_s": DUR,
    "trait": {
        "subject": "platypus",
        "facts": [
            "The platypus uses its broad, flat tail to store fat reserves (Australian Museum, Platypus, "
            "https://australian.museum/learn/animals/mammals/platypus/; San Diego Zoo, Platypus, "
            "https://animals.sandiegozoo.org/animals/platypus).",
            "The fat is there for when food is scarce (Queensland Government, Platypus, "
            "https://www.qld.gov.au/environment/plants-animals/animals/discovering-wildlife/platypus).",
            "The tail also works as a stabilizer while swimming (San Diego Zoo, Queensland Government). The pages give the rudder role to the hind feet, "
            "so the episode says 'steadies' and never calls the tail a rudder."],
        "rules": [
            "The joke is the manager's logic (stored fat = already fed), not wrong biology: reserves are not a meal.",
            "Never say or show the tail as food, and never say Patrick can live off it instead of eating.",
            "Patrick still wears the SECURITY badge from EP04.",
            "Only two speaking characters; the manager is text on the register screen only (no voice, no face).",
        ],
    },
    "beats": [{"id": "B1", "t": [0, AT["M1"] - 0.1], "name": "Cold open: the staff meal"},
              {"id": "B2", "t": [AT["M1"] - 0.1, AT["M2"] - 0.1], "name": "Meal cancelled"},
              {"id": "B3", "t": [AT["M2"] - 0.1, AT["L07"] - 0.1], "name": "Biology"},
              {"id": "B4", "t": [AT["L07"] - 0.1, AT["L09"] - 0.1], "name": "Protest"},
              {"id": "B5", "t": [AT["L09"] - 0.1, AT["M4"] - 0.1], "name": "Mr. Bear shares"},
              {"id": "B6", "t": [AT["M4"] - 0.1, AT["L14"] - 0.1], "name": "Half a step back"},
              {"id": "B7", "t": [AT["L14"] - 0.1, DUR], "name": "Ending"}],
    "lines": lines,
    "manager": [{"id": m["id"], "t": m["t"], "zh": m["zh"]} for m in MANAGER],
    "screens": [
        {"id": "idle", "kind": "idle", "en": "BAR · CHRISTMAS EVE\nSTAFF MEAL", "item": "1 ×  Christmas dinner", "zh": ""},
        {"id": "nomeal", "kind": "message", "en": "PATRICK. NO STAFF\nMEAL TONIGHT.", "zh": "派崔克。今晚沒有員工餐。"},
        {"id": "fat", "kind": "message", "en": "YOUR TAIL STORES FAT.\nYOU BROUGHT DINNER.", "zh": "你的尾巴存了脂肪。你自備晚餐。"},
        {"id": "savings", "kind": "message", "en": "CORRECT.\nSAVINGS ARE BETTER.", "zh": "沒錯。存款更好。"},
        {"id": "fine", "kind": "message", "en": "FINE. ONE PLATE.\nFOR MORALE.", "zh": "好吧。一盤。為了士氣。"},
    ],
    "cards": [],
    "hook": {"t": [0.0, 2.6], "y": 130, "en": ["HIS TAIL IS", "A LUNCHBOX."], "zh": "他的尾巴是便當盒"},
    "overlays": [{"id": "tail", "kind": "tail_diagram", "t": [round(AT["M2"] + 1.35, 2), round(AT["L06"] - 0.25, 2)],
                  "box": [548, 290, 500, 640], "title": "鴨嘴獸的尾巴", "fat": "脂肪儲備", "stab": "游泳時的穩定器",
                  "l1": "寬扁的尾巴用來儲存脂肪", "l2": "游泳時也幫忙穩定身體", "l3": "有脂肪儲備，不等於吃飽了"}],
    "end_title": {"t": [END_T0, DUR], "y": 250},
    "end_lines": [
        {"text": "INSTINCT SERVICE  EP.06", "font": "ui_latin_file", "size": 58, "color": [201, 164, 90], "stroke": 3},
        {"text": "HIS TAIL IS A LUNCHBOX", "font": "ui_latin_file", "size": 84, "color": [246, 240, 228], "stroke": 4, "gap": 10},
        {"text": "鴨嘴獸的尾巴儲存脂肪", "font": "ui_cjk_file", "size": 64, "color": [255, 255, 255], "stroke": 4},
        {"text": "但存款不是晚餐", "font": "ui_cjk_file", "size": 64, "color": [255, 255, 255], "stroke": 4},
    ],
    "party": True,
    "clock": "21:47",
    "verify": {"keymoments": []},
}

# ------------------------------------------------------------------ layout (world metres; bar top z = 1.08, Patrick behind at y 0.64)
TOP = 1.08
SP_HOLD = [-0.2, 0.27, 1.25]      # staff plate in Patrick's paws at frame 0
SP_GONE = [-0.62, 0.2, TOP]       # handed in next to the register
SP_BACK = [-0.24, 0.17, TOP]      # given back after the manager's half step
SP_END = [-0.42, -0.19, TOP]      # in front of Patrick once he sits next to Mr. Bear
BP0 = [0.28, -0.14, TOP]          # Mr. Bear's own dinner
BP1 = [-0.03, 0.11, TOP]          # pushed to the middle of the bar
BP_END = [0.2, -0.16, TOP]
GIFT = [-0.5, -0.78, 0.66, 0.62]  # x, y, side, height: the big present he stands on, same height as his step behind the bar
PAT0 = {"pos": [-0.22, 0.64, 0.97], "yaw": 192}
PAT_TURN = {"pos": [-0.26, 0.66, 0.97], "yaw": 128}
PAT_END = {"pos": [-0.5, -0.62, 0.97], "yaw": -8}
CUT = "L14.start-0.2"             # he changes sides on this cut
BITES = {"bite0": ("bear_plate", [-0.02, 0.085, 0.024]), "bite1": ("bear_plate", [-0.02, -0.062, 0.024]), "bite2": ("bear_plate", [0.005, -0.03, 0.03]),
         "bite3": ("staff_plate", [-0.045, -0.04, 0.024]), "bite4": ("staff_plate", [0.0, -0.05, 0.024]), "bite5": ("bear_plate", [0.02, -0.07, 0.024])}
GUESTS = [  # background diners by the tree (no lines); id, kind, outfit, hat, scale, extras, (x, y, yaw)
    ("g1", "rabbit", "#7a1f2a", "santa", 0.95, {"drink": "#d9c26a"}, (1.35, -2.75, 25)),
    ("g2", "fox", "#1f4f3a", "cone", 1.05, {"scarf": "#e8e2d6"}, (1.85, -2.9, -20)),
    ("g3", "deer", "#c9a45a", None, 1.12, {"drink": "#e0c46c"}, (0.6, -2.95, 10)),
]

props = {
    "_doc": "EP06 additions layered over series/set_forest_bar.json by src/blender/main.py. Same bar, holiday decor and SECURITY badge "
            "as EP04/EP05. New: Patrick's staff plate and Mr. Bear's plate (Christmas dinner), loose bites, and a big wrapped present "
            "Patrick stands on beside Mr. Bear at the end.",
    "extras": {
        "entrance": {"wall_y": -3.6, "door": [1.95, 2.85, 2.3], "skip_tables": [1], "tree": [1.1, -3.2], "host_stand": [0.75, -2.45, -15],
                     "key_pos": [1.9, -1.6, 3.05], "key_rot": [-22, 0, 0], "key_energy": 120},
        "guests": [dict(id=g, kind=k, outfit=o, hat=h, scale=s, pos=[p[0], p[1], 0.39 * s], yaw=p[2], **x) for g, k, o, h, s, x, p in GUESTS],
        "supper": {"bites": len(BITES), "gift": GIFT},
        "attach": {
            "badge_security": {"parent": "patrick.body", "pos": [-0.1, 0.198, 0.35], "rot": [-10, 0, -14]},
            **{n: {"parent": f"prop:{pl}", "pos": p, "rot": [0, 0, 40 * i]} for i, (n, (pl, p)) in enumerate(BITES.items())},
        },
    },
    "props": {"glass": {"pos": [-1.3, 0.12, TOP], "yaw": 0}, "uvlamp": {"pos": [-1.62, 0.16, TOP], "yaw": -40},
              **{k: {"pos": [0.0, 0.0, -5.0], "yaw": 0} for k in ("sign", "shades", "serve_tray", "badge")},   # EP04 kit, parked
              "staff_plate": {"pos": SP_HOLD, "yaw": 0}, "bear_plate": {"pos": BP0, "yaw": 0}},
    "grips": {
        "staff_plate": {"pos": [-0.075, 0.055, 0.002], "rot": [0, 0, 180]},     # Patrick's right paw, his side of the plate
        "staff_plate@L": {"pos": [0.08, 0.055, 0.002], "rot": [0, 0, 180]},
        "bear_plate": {"pos": [-0.06, -0.12, 0.01], "rot": [0, 0, 0]},          # Mr. Bear's left paw, near edge
        **{n: {"pos": [0.0, 0.0, 0.006], "rot": [0, 0, 0]} for n in BITES},
    },
    "cameras": {
        "OPEN6": {"pos": [1.55, -0.1, 1.9], "look": [0.05, -0.02, 1.56], "lens": 24, "focus": [0.0, 0.1, 1.3], "fstop": 5.6},
        "PAT_MS6": {"pos": [-0.5, -1.05, 1.62], "look": [-0.2, 0.5, 1.36], "lens": 34, "focus": "patrick_head", "fstop": 3.2},
        "PAT_HOOK6": {"pos": [-0.5, -1.05, 1.5], "look": [-0.2, 0.5, 1.52], "lens": 32, "focus": "patrick_head", "fstop": 3.2},
        "TAKE6": {"pos": [-0.66, -0.62, 1.72], "look": [-0.34, 0.42, 1.21], "lens": 28, "focus": "patrick_head", "fstop": 4.0},
        "PAT_CU6": {"pos": [-0.6, -0.45, 1.68], "look": [-0.14, 0.62, 1.58], "lens": 36, "focus": "patrick_head", "fstop": 2.6},
        "TAIL6": {"pos": [0.02, -0.3, 1.95], "look": [-0.09, 0.68, 1.3], "lens": 22, "focus": "patrick_head", "fstop": 4.0},
        "TAIL6B": {"pos": [0.42, -0.2, 1.9], "look": [-0.09, 0.72, 1.3], "lens": 22, "focus": "patrick_head", "fstop": 4.0},
        "BEAR_CU6": {"pos": [0.0, 0.42, 1.76], "look": [0.32, -0.74, 1.86], "lens": 32, "focus": "bear_head", "fstop": 2.6},
        "PUSH6": {"pos": [-0.92, 0.52, 1.76], "look": [0.0, -0.34, 1.42], "lens": 24, "focus": [0.1, -0.3, 1.5], "fstop": 4.5},
        "PAT_FR6": {"pos": [-0.44, -0.32, 1.6], "look": [-0.09, 0.62, 1.48], "lens": 28, "focus": "patrick_head", "fstop": 2.8},
        "SHARE6": {"pos": [1.45, 0.2, 1.78], "look": [0.0, 0.14, 1.4], "lens": 25, "focus": [0.0, 0.1, 1.3], "fstop": 5.0},
        "BACK6": {"pos": [-0.35, -0.85, 1.6], "look": [-0.24, 0.5, 1.2], "lens": 30, "focus": "patrick_head", "fstop": 3.2},
        "TWO6": {"pos": [-0.12, 1.08, 1.68], "look": [-0.08, -0.7, 1.52], "lens": 25, "focus": "patrick_head", "fstop": 5.0},
        "REAR6": {"pos": [-1.2, -1.95, 1.12], "look": [-0.34, -0.7, 1.02], "lens": 27, "focus": [-0.45, -0.9, 1.0], "fstop": 5.0},
        "END6": {"pos": [-0.14, 0.72, 1.6], "look": [-0.17, -0.7, 1.8], "lens": 20, "focus": "patrick_head", "fstop": 4.0},
    },
}

# ------------------------------------------------------------------ shots
shots = [
    [0.0, "OPEN6", {"push": 0.05}],
    ["L02.start-0.2", "PAT_HOOK6", {"push": 0.04}],
    ["M1.t0-0.1", "SCREEN", {"push": 0.06}],
    ["M1.t0+1.05", "TAKE6", {"push": 0.04}],
    ["L03.start-0.15", "PAT_CU6", {"push": 0.04}],
    ["M2.t0-0.1", "SCREEN", {"push": 0.06}],
    ["M2.t0+1.3", "TAIL6", {"push": 0.04}],
    ["L05.start-0.15", "TAIL6B", {"push": 0.04}],
    ["L06.start-0.2", "BEAR_CU6", {"push": 0.04}],
    ["L07.start-0.2", "PAT_CU6", {"push": 0.04}],
    ["M3.t0-0.1", "SCREEN", {"push": 0.06}],
    ["L08.start-0.2", "PAT_MS6", {"push": 0.05}],
    ["L09.start-0.2", "PUSH6", {"push": 0.05}],
    ["L10.start-0.2", "PAT_FR6", {"push": 0.04}],
    ["L11.start-0.2", "BEAR_CU6", {"push": 0.05}],
    ["L12.start-0.15", "SHARE6", {"push": 0.05}],
    ["M4.t0-0.1", "SCREEN", {"push": 0.06}],
    ["M4.t0+1.35", "BACK6", {"push": 0.04}],
    [CUT, "TWO6", {"push": 0.03}],
    ["L15.start-0.15", "REAR6", {"push": 0.05}],
    ["L16.start-0.25", "END6", {"push": 0.03}],
]
shots_doc = {"_doc": "[start, camera preset (series/set_forest_bar.json + episodes/ep06_tail_lunchbox/props.json), options]. "
                     "Times may be line/manager anchors. Same grammar as EP01-EP05.", "shots": shots}

# ------------------------------------------------------------------ acting
pat = {"root": [[0, PAT0], ["M2.t0+1.0", PAT0], ["M2.t0+1.75", PAT_TURN, 0.75], ["L06.start-0.1", PAT_TURN], ["L06.start+0.6", PAT0, 0.6],
                [CUT, PAT0], [CUT, PAT_END, 0.0]],
       "channels": {}, "hands": {"L": [[0, "prop:staff_plate@L"]], "R": [[0, {"carry": "staff_plate", "pos": SP_HOLD, "rot": [0, 0, 0]}]]}, "blinks": []}
C = pat["channels"]
C["head"] = [[0, [-10, 4, 0]], ["L01.start+0.5", [2, 12, 0], 0.35], ["L02.start", [6, 0, 0], 0.3],
             ["M1.t0+0.1", [-4, -26, 0], 0.35], ["M1.t0+1.0", [-16, -14, 0], 0.4], ["M1.t0+1.9", [-18, -18, 0], 0.4],
             ["L03.start", [6, -4, 0], 0.3],
             ["M2.t0+0.1", [-4, -26, 0], 0.35], ["M2.t0+1.75", [-16, 62, 0], 0.6],          # looks back at his own tail
             ["L04.start+0.2", [4, 48, 0], 0.4], ["L05.start+0.3", [-10, 58, 0], 0.4], ["L05.end", [2, 48, 0], 0.4],
             ["L06.start+0.5", [0, 8, 0], 0.5], ["L07.start", [6, 0, 0], 0.3],
             ["M3.t0+0.1", [-4, -26, 0], 0.35], ["L08.start", [8, 0, 0], 0.3],
             ["L09.start+0.3", [-12, 10, 0], 0.4], ["L10.start", [4, 12, 0], 0.3], ["L11.end", [2, 12, 0], 0.3],
             ["L12.start+0.4", [-14, 4, 0], 0.4], ["L12.end-0.5", [2, 6, 0], 0.35],
             ["M4.t0+0.1", [-4, -26, 0], 0.35], ["M4.t0+1.35", [-10, -16, 0], 0.4], ["M4.t1", [-16, 0, 0], 0.4],
             ["L13.start+0.1", [7, 0, 3], 0.3],
             [CUT, [7, 0, 3]], [CUT, [2, -26, 0], 0.0], ["L14.end", [2, -24, 0], 0.4], ["L15.start+0.4", [-12, -8, 0], 0.5],
             ["L16.start-0.3", [6, 2, 0], 0.45], ["L16.end+0.3", [5, 2, 3], 0.6]]
C["look"] = [[0, [0, -0.5]], ["L01.start+0.5", [0.2, 0.1], 0.3], ["M1.t0+0.1", [-0.6, -0.2], 0.25], ["M1.t0+1.0", [-0.2, -0.6], 0.3],
             ["L03.start", [0, 0.1], 0.3], ["M2.t0+0.1", [-0.6, -0.2], 0.25], ["M2.t0+1.75", [0.4, -0.6], 0.3], ["L04.start+0.2", [0, 0], 0.3],
             ["L05.start+0.3", [0.4, -0.6], 0.3], ["L05.end", [0, 0], 0.3], ["M3.t0+0.1", [-0.6, -0.2], 0.25], ["L08.start", [0, 0.1], 0.3],
             ["L09.start+0.3", [0.1, -0.6], 0.3], ["L10.start", [0.1, 0.1], 0.3], ["L12.start+0.4", [0, -0.6], 0.3], ["L12.end-0.4", [0, 0], 0.3],
             ["M4.t0+0.1", [-0.6, -0.2], 0.25], ["M4.t1", [0, -0.5], 0.3], ["L13.start", [0, 0.1], 0.3],
             ["L16.start-0.3", [0, 0.05], 0.4]]
C["mouth_open"] = [[0, 0]]
C["worry"] = [[0, 0.1], ["M1.t0+0.3", 0.8, 0.3], ["L03.start", 0.9, 0.3], ["L04.start", 0.5, 0.4], ["L07.start", 0.7, 0.3], ["M3.t0+0.2", 0.95, 0.3],
              ["L09.start+0.3", 0.6, 0.3], ["L11.end", 0.25, 0.4], ["M4.t0+0.2", 0.5, 0.3], ["L13.start", 0.2, 0.4], ["L14.start", 0.0, 0.4], ["L16.start", 0.5, 0.4]]
C["brow"] = [[0, 0.3], ["M1.t0+0.2", 0.8, 0.2], ["L04.start", 0.4, 0.4], ["L07.start", 0.7, 0.2], ["M3.t0+0.2", 0.95, 0.2], ["L09.start+0.3", 0.8, 0.2],
             ["L12.start", 0.3, 0.4], ["M4.t0+0.2", 0.8, 0.2], ["L13.start", 0.3, 0.3], ["L16.start", 0.5, 0.4]]
C["smile"] = [[0, 0.3], ["M1.t0+0.2", 0.0, 0.2], ["L11.end", 0.35, 0.4], ["M4.t0", 0.1, 0.2], ["L14.start", 0.55, 0.4], ["L16.start-0.1", 0.15, 0.3]]
C["lid"] = [[0, 0.12], ["L07.start", 0.25, 0.4], ["L09.start", 0.1, 0.3], ["L13.start", 0.38, 0.3], ["L14.start", 0.15, 0.3], ["L16.start", 0.24, 0.4]]
C["bowtie_tilt"] = [[0, 11]]
C["swallow"] = [[0, 0]]
C["lean"] = [[0, 0], ["M1.t0+0.9", 0], ["M1.t0+1.5", 14, 0.5], ["M1.t0+1.95", 14], ["L03.start+0.1", 0, 0.4],
             ["L12.start", 0], ["L12.start+0.4", 15, 0.35], ["L12.start+0.6", 15], ["L12.start+1.3", 0, 0.4],
             ["M4.t0+1.3", 0], ["M4.t0+1.6", 14, 0.3], ["M4.t0+1.95", 14], ["M4.t0+2.5", 0, 0.4],
             ["L14.start+1.0", 0], ["L14.start+1.4", 12, 0.35], ["L14.start+1.6", 12], ["L14.start+2.0", 0, 0.35]]
# the tail: resting, lifted into view for the biology beat, then patting the present he stands on
pats = []
p0 = AT["L15"] + 0.1
N_PAT = 9
for i in range(N_PAT):
    tt = p0 + i * 0.42
    pats += [[round(tt, 2), -22, 0.2], [round(tt + 0.2, 2), -47, 0.16]]
PAT_HITS = [round(p0 + i * 0.42 + 0.2, 2) for i in range(N_PAT)]
C["tail_lift"] = [[0, 0], ["M2.t0+1.2", 0], ["M2.t0+1.95", 34, 0.7], ["L05.start+0.3", 34], ["L05.start+0.8", 22, 0.4], ["L05.end", 34, 0.4],
                  ["L06.start+0.5", 0, 0.5], [CUT, 0], [CUT, -40, 0.0], [round(p0 - 0.25, 2), -44]] + pats
C["tail_wag"] = [[0, 0], ["M2.t0+1.95", 0], ["L04.start+0.5", 9, 0.4], ["L04.start+1.0", -7, 0.4], ["L04.start+1.5", 0, 0.4],
                 ["L05.start+0.6", 14, 0.4], ["L05.start+1.05", -14, 0.4], ["L05.start+1.5", 12, 0.4], ["L05.end+0.1", 0, 0.4]]


def bite(name, grab, who, hand, chew_n=5, pose=None):
    """hand picks a bite off a plate, brings it to the mouth, it disappears, then a few slow chews"""
    p = pose or [0.0, 0.29, -0.09]
    c = {"carry": name, "space": "head", "pos": p, "rot": [0, 0, 90]}
    H = (pat if who == "patrick" else bear)["hands"][hand]
    H += [[grab, f"prop:{name}", 0.32], [round(grab + 0.05, 2), f"prop:{name}"], [round(grab + 0.45, 2), c, 0.38], [round(grab + 0.6, 2), c]]
    props_ev.setdefault(name, []).append([round(grab + 0.03, 2), "grab", f"{who}.{hand}", {"snap": 0.1}])
    VIS[name] = [[0, 1, 0], [round(grab + 0.58, 2), 0, 0]]
    ch = (C if who == "patrick" else B).setdefault("mouth_open", [[0, 0]])
    ch += [[round(grab + 0.38, 2), 0.6, 0.15], [round(grab + 0.62, 2), 0.0, 0.14]]
    for i in range(chew_n):
        a = grab + 0.85 + i * 0.32
        ch += [[round(a, 2), 0.2, 0.13], [round(a + 0.16, 2), 0.0, 0.13]]
        CHEWS.append(round(a, 2))
    return round(grab + 0.6, 2)


VIS, CHEWS, props_ev = {}, [], {}
bear = {"channels": {}, "hands": {"L": [[0, "rest"]], "R": [[0, "rest"]]}, "taps": [], "blinks": [[3.6, 0.5], ["L06.end", 0.5], ["M3.t0", 0.5], ["L15.end", 0.5]]}
B = bear["channels"]
B["head"] = [[0, [-20, -8, 0]], ["L01.end+0.2", [-16, -4, 0], 0.4], ["L02.end", [-8, 18, 0], 0.4], ["M1.t0+0.1", [-12, 34, 0], 0.4], ["M1.t1", [-12, 18, 0], 0.4],
             ["M2.t0+0.1", [-12, 34, 0], 0.4], ["M2.t0+1.8", [-14, 18, 0], 0.4], ["L06.start", [-12, 10, 3], 0.3], ["L07.start", [-12, 16, 0], 0.4],
             ["L09.start-0.1", [-26, 8, 0], 0.4], ["L09.end", [-14, 14, 0], 0.4], ["L11.start", [-10, 10, 0], 0.3],
             ["L12.start+0.3", [-14, 14, 0], 0.3], ["L12.start+1.0", [-10, 14, 0], 0.4],
             ["M4.t0+0.1", [-12, 34, 0], 0.4], ["M4.t1", [-14, 16, 0], 0.4],
             [CUT, [-14, 16, 0]], [CUT, [-14, 40, 0], 0.0], ["L15.start", [-10, 46, 0], 0.4], ["L16.start-0.3", [-16, 30, 0], 0.4],
             ["L16.end", [-18, 12, 0], 0.5]]
B["look"] = [[0, [0, -0.1]], ["L09.start-0.1", [0, -0.5], 0.3], ["L09.end", [0, 0], 0.3]]
B["lid"] = [[0, 0.4], ["L11.start", 0.3, 0.3], ["L12.end", 0.4, 0.4]]
B["brow"] = [[0, 0.2], ["L01.start", 0.55, 0.2], ["L01.end+0.3", 0.15, 0.4], ["L06.start", 0.55, 0.2], ["L06.end+0.4", 0.1, 0.4],
             ["L11.start", 0.45, 0.2], ["L15.start", 0.5, 0.3]]
B["frown"] = [[0, 0.3], ["L06.start", 0.1, 0.3], ["L08.start", 0.5, 0.3], ["L11.start", 0.0, 0.3]]
B["lean"] = [[0, 18], ["L02.start", 4, 0.5], ["L09.start-0.1", 4], ["L09.start+0.5", 20, 0.5], ["L09.end+0.1", 20], ["L10.start+0.5", 6, 0.5],
             ["L12.start-0.2", 6], ["L12.start+0.2", 16, 0.35], ["M4.t0", 16], ["M4.t0+0.5", 4, 0.5]]
# hand keys are filled in time order
PL, PR = pat["hands"]["L"], pat["hands"]["R"]
BL, BR = bear["hands"]["L"], bear["hands"]["R"]
# M1: he hands his plate in beside the register
PL += [["M1.t0+0.95", "prop:staff_plate@L"], ["M1.t0+1.3", "rest", 0.3]]
PR += [["M1.t0+0.95", {"carry": "staff_plate", "pos": SP_HOLD, "rot": [0, 0, 0]}],
       ["M1.t0+1.75", {"carry": "staff_plate", "pos": SP_GONE, "rot": [0, 0, 0]}, 0.7], ["M1.t0+1.95", "prop:staff_plate"], ["L03.start+0.1", "rest", 0.35]]
props_ev["staff_plate"] = [[0, "grab", "patrick.R", {}], ["M1.t0+1.85", "release", {"place": {"pos": SP_GONE, "yaw": 0}, "dur": 0.08}]]
# the turn: paws stay on the bar edge as far as they reach, then hang by his sides
for H in (PL, PR):
    H += [["M2.t0+0.95", "rest"], ["M2.t0+1.6", "home", 0.5], ["L06.start-0.1", "home"], ["L06.start+0.6", "rest", 0.5]]
# L08: counts three jobs - both paws up
PL += [["L08.start-0.1", "rest"], ["L08.start+0.25", {"body": [-0.3, 0.3, 0.42]}, 0.3], ["L08.end-0.1", {"body": [-0.3, 0.3, 0.42]}], ["L08.end+0.2", "rest", 0.3]]
PR += [["L08.start-0.1", "rest"], ["L08.start+0.25", {"body": [0.3, 0.3, 0.42]}, 0.3], ["L08.end-0.1", {"body": [0.3, 0.3, 0.42]}], ["L08.end+0.2", "rest", 0.3]]
# L09: Mr. Bear slides his own plate to the middle
BL += [["L09.start-0.25", "rest"], ["L09.start+0.1", "prop:bear_plate", 0.32], ["L09.start+0.25", "prop:bear_plate"],
       ["L09.start+1.0", {"carry": "bear_plate", "pos": BP1, "rot": [0, 0, 0]}, 0.75], ["L09.start+1.15", "prop:bear_plate"], ["L10.start+0.4", "rest", 0.5]]
props_ev["bear_plate"] = [["L09.start+0.2", "grab", "bear.L", {"snap": 0.05}], ["L09.start+1.08", "release", {"place": {"pos": BP1, "yaw": 0}, "dur": 0.06}]]
# L12: both take a bite from the shared plate
bite("bite0", AT["L12"] + 0.45, "patrick", "L")
PL += [[round(AT["L12"] + 1.45, 2), "rest", 0.4]]
bite("bite1", AT["L12"] + 1.35, "bear", "L", 4, [0.0, 0.36, -0.11])
BL += [["M4.t0+0.5", "rest", 0.4]]
# M4: his own plate comes back
PR += [["M4.t0+1.2", "rest"], ["M4.t0+1.55", "prop:staff_plate", 0.3], ["M4.t0+1.65", "prop:staff_plate"],
       ["M4.t0+2.35", {"carry": "staff_plate", "pos": SP_BACK, "rot": [0, 0, 0]}, 0.65], ["M4.t0+2.5", "prop:staff_plate"], ["M4.t0+2.95", "rest", 0.4]]
props_ev["staff_plate"] += [["M4.t0+1.6", "grab", "patrick.R", {"snap": 0.05}], ["M4.t0+2.42", "release", {"place": {"pos": SP_BACK, "yaw": 0}, "dur": 0.06}]]
# ending: side by side on the customer side
RL, RR = {"world": [-0.62, -0.28, 1.115]}, {"world": [-0.3, -0.27, 1.115]}
PL += [[CUT, "rest"], [CUT, RL, 0.0]]
PR += [[CUT, "rest"], [CUT, RR, 0.0]]
bite("bite4", AT["L14"] + 1.45, "patrick", "R", 5)
PR += [[round(AT["L14"] + 2.5, 2), RR, 0.4]]
bite("bite5", AT["L15"] - 1.25, "bear", "R", 1, [0.0, 0.36, -0.11])
BR += [[round(AT["L15"] - 0.2, 2), "rest", 0.4]]
# Mr. Bear's resting paws lie flat on the bar (the default pose follows the forearm's slope and sank into the wood)
FLAT = {"L": {"world": [0.0, -0.26, 1.14], "rot": [0, 0, 8]}, "R": {"world": [0.6, -0.24, 1.14], "rot": [0, 0, 14]}}
for sd in "LR":
    for k in bear["hands"][sd]:
        if k[1] == "rest":
            k[1] = FLAT[sd]
B["mouth_open"].sort(key=lambda k: k[0])
C["mouth_open"].sort(key=lambda k: k[0])
pat["blinks"] = [[2.0, 0.18], ["M1.t0+0.5", 0.2], ["L05.end", 0.25], ["L11.end", 0.3], ["L13.end", 0.45], ["L16.end+0.5", 0.5]]

guests = {g: {"root": [[0, {"pos": [p[0], p[1], 0.39 * s], "yaw": p[2]}]],
              "channels": {"head": [[0, [-4, 0, 0]]], "lean": [[0, 0]], "drink": [[0, 1.0 if "drink" in x else 0.0]]},
              "jostle": [[0, 0.15]]} for g, k, o, h, s, x, p in GUESTS}

acting = {"_doc": "Performance for EP06. Same vocabulary as EP01-EP05 (see src/blender/perform.py). New here: 'tail_lift' and "
                  "'tail_wag' (Patrick's tail).",
          "patrick": pat, "bear": bear, "guests": guests, "props": props_ev, "paths": {}, "ripples": [],
          "props_pose": {
              "menu": [[0, {"pos": [-1.85, 0.05, 1.089], "rot": [0, 0, 12], "close": 1.0}]], "fridge_door": [[0, 0]], "dimmer": [[0, 0]],
              "screen": [[0, "idle"]] + [[f"{m['id']}.t0", m["screen"], 0.0] for m in MANAGER],
              "buzz": [[f"{m['id']}.t0", 0.55] for m in MANAGER],
              "move": {"door_leaf": [[0, {"pos": [2.84, -3.6, 0.0], "yaw": 0}]],
                       "staff_plate": [[0, {"pos": SP_HOLD, "yaw": 0}], [CUT, {"pos": SP_END, "yaw": 0}, 0.0]],
                       "bear_plate": [[0, {"pos": BP0, "yaw": 0}], [CUT, {"pos": BP_END, "yaw": 0}, 0.0]]},
              "visible": {"sign": [[0, 0, 0]], "shades": [[0, 0, 0]], "badge": [[0, 0, 0]], "serve_tray": [[0, 0, 0]], **VIS},
          },
          "lights": {}, "uv": [[0, 0]]}

sound = {
    "_doc": "Sound design for EP06. Same mixer as EP04/EP05 (holiday bed, sleigh bells, auto-ducking under every line). "
            "cues: [t, sfx, gain dB, pan].",
    "music": {"db": -27.0, "key": "F", "bpm": 88, "bells": True},
    "auto_duck": {"music_db": -7.0, "ambience_db": -4.0},
    "ambience": {"room_db": -46.0, "murmur_db": -42.0, "clink_db": -42.0, "fridge_hum_db": -50.0, "fridge_open_boost_db": 0.0},
    "shimmer": [1e9, 1e9],
    "duck": [[DUR - 3.0, DUR, -4.0, -2.0]],
    "silences": [],
    "cues": [
        [0.05, "plate_lift", -31, -0.05],
        *[[f"{m['id']}.t0", "buzz", -24, -0.35] for m in MANAGER],
        *[[f"{m['id']}.t0+0.12", "notify", -27, -0.35] for m in MANAGER],
        ["M1.t0+1.05", "plate_slide", -29, -0.2], ["M1.t0+1.82", "plate_set", -26, -0.3],
        ["M2.t0+1.3", "jacket_rustle", -36, -0.05], ["L08.start+0.1", "jacket_rustle", -36, -0.05],
        ["L09.start+0.3", "plate_slide", -28, 0.1], ["L09.start+1.05", "plate_set", -27, 0.0],
        [round(AT["L12"] + 0.45, 2), "spoon_pick", -35, -0.05], [round(AT["L12"] + 1.35, 2), "spoon_pick", -35, 0.1],
        ["M4.t0+1.65", "plate_slide", -29, -0.2], ["M4.t0+2.4", "plate_set", -27, -0.1],
        [round(AT["L14"] + 1.45, 2), "spoon_pick", -35, -0.1],
        *[[c, "chew", -33, -0.05] for c in CHEWS if c < DUR - 0.5],
        *[[h, "pat", -25, -0.1] for h in PAT_HITS if h < DUR - 0.3],
        [round(END_T0 + 0.3, 2), "glass_set", -32, 0.0],
    ],
}

KEY = sorted({0.0, 0.5, 1.5} | {round(AT[k] + 0.6, 1) for k in AT} | {round(END_T0 + 1.0, 1), round(DUR - 0.2, 1)})
script["verify"]["keymoments"] = KEY


SHOT_NOTE = [
    "跨吧台廣角：開場大字；派崔克端著員工餐，黑熊先生坐在吧台前",
    "派崔克中景：端著他的聖誕晚餐",
    "收銀機螢幕：NO STAFF MEAL TONIGHT.",
    "派崔克把餐盤交回收銀機旁",
    "派崔克特寫：It is Christmas.",
    "收銀機螢幕：YOUR TAIL STORES FAT.",
    "派崔克轉身看自己抬起的尾巴＋右上方 2D 線稿",
    "尾巴近景＋線稿：左右擺動，示範穩定作用",
    "黑熊先生特寫：Built-in lunchbox.",
    "派崔克特寫：Savings are not dinner.",
    "收銀機螢幕：SAVINGS ARE BETTER.",
    "派崔克中景：攤手，SECURITY 名牌",
    "快切 1：黑熊先生把自己的餐盤推到中間",
    "快切 2：派崔克：You are a customer.",
    "快切 3：黑熊先生：Tonight, family.",
    "側面：兩人從同一盤分食",
    "收銀機螢幕：FINE. ONE PLATE.",
    "派崔克把自己的餐盤拉回來：Generous.",
    "吧台後方正面：派崔克站在大禮物盒上，和黑熊先生並肩",
    "背面：派崔克的尾巴輕拍禮物盒",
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
    ev.append((o["t"][0], f"- **{o['t'][0]:.2f}** 2D 線稿（至 {o['t'][1]:.2f}）：俯視的鴨嘴獸與寬扁尾巴，標註 FAT RESERVES／STABILIZER，"
                          f"「{o['l1']}」「{o['l2']}」「{o['l3']}」"))
    et = script["end_title"]
    ev.append((et["t"][0], f"- **{et['t'][0]:.2f}** 片尾標題（至 {et['t'][1]:.1f}）：" + " / ".join(x["text"] for x in script["end_lines"])))
    ev.sort(key=lambda e: e[0])
    out = ["# EP.06《他的尾巴是便當盒｜His Tail Is a Lunchbox》劇本", "",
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
