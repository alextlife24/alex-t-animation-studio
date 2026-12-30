"""Writes episodes/ep08_uv_glow/{script,props,shots,acting,sound}.json and script.md. Run from the episode root.

EP08 keeps the EP04-EP07 retention cut: the hook title, Patrick already glowing in the torch beam and Mr. Bear holding the UV torch
are on screen at frame 0, the first line starts at 0.3 s, and every line / manager message follows the previous one after a fixed gap
(start times are computed here from the real Kokoro durations in build/<ep>/voice_manifest.json).

The UV light has exactly one source, Mr. Bear's torch. acting["uv"] switches it; with it off the fur is the plain brown of EP01-EP07.
"""
import json
import math
import os
import re

EP = "ep08_uv_glow"
ED = f"episodes/{EP}/"


def dump(name, d):
    with open(ED + name, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ script
# (id, beat, who, en, zh, extra line options) in spoken order; manager messages are ("M", id, screen, seconds on screen, zh)
SEQ = [
    ("L01", "B1", "bear", "You are glowing.", "你在發光。", None),
    ("L02", "B1", "patrick", "Please stop pointing that.", "拜託不要照我。", None),
    ("L03", "B2", "patrick", "It is called biofluorescence.", "這叫生物螢光。", None),
    ("L04", "B2", "patrick", "Only under UV light.", "只有在紫外線下。", None),
    ("L05", "B3", "patrick", "My fur absorbs UV, and gives back blue-green light.", "我的毛皮吸收紫外線，\\N再放出藍綠色的光。", None),
    ("L06", "B3", "bear", "Why?", "為什麼？", None),
    ("L07", "B3", "patrick", "Nobody knows.", "沒人知道。", None),
    ("M", "M1", "lighting", 3.0, "經理：太好了。\\N你就是派對燈光。"),
    ("L08", "B4", "patrick", "I need the UV lamp.", "我需要那盞紫外線燈。", None),
    ("M", "M2", "move", 2.6, "經理：燈留著。你走動。"),
    ("L09", "B5", "bear", "Very festive.", "很有派對感。", None),
    ("L10", "B5", "patrick", "I am staff, not decor.", "我是員工，不是裝飾。", None),
    ("L11", "B5", "bear", "Table four needs more light.", "四號桌還不夠亮。", None),
    ("M", "M3", "exit", 2.6, "經理：明天，緊急出口標誌。"),
    ("L12", "B6", "patrick", "Without UV, I am just brown.", "沒有紫外線，\\N我只是棕色的。", None),
    ("L13", "B7", "patrick", "Lights out.", "關燈。", None),
    ("L14", "B7", "patrick", "Still no raise.", "還是沒加薪。", None),
]
GAP, T0 = 0.28, 0.30
_man = f"build/{EP}/voice_manifest.json"
DURS = {k: v["dur"] for k, v in json.load(open(_man, encoding="utf-8")).items()} if os.path.exists(_man) else {}
lines, MANAGER, t = [], [], T0
for e in SEQ:
    if e[0] == "M":
        MANAGER.append({"id": e[1], "t": [round(t, 2), round(t + e[3], 2)], "screen": e[2], "zh": e[4]})
        t += e[3] + GAP
    else:
        i, b, w, en, zh, opt = e
        lines.append(dict(id=i, beat=b, who=w, at=round(t, 2), en=en, zh=zh, **(opt or {})))
        t += DURS.get(i, 1.8) + GAP
LAST_END = t - GAP
END_T0 = round(LAST_END + 0.15, 2)
DUR = round(END_T0 + 2.6, 1)
AT = {ln["id"]: ln["at"] for ln in lines}
AT.update({m["id"]: m["t"][0] for m in MANAGER})
ENDS = {ln["id"]: ln["at"] + DURS.get(ln["id"], 1.8) for ln in lines}
M1E = {m["id"]: m["t"][1] for m in MANAGER}

script = {
    "episode": 8,
    "title": {"en": "He Glows Under UV", "zh": "他在紫外線下會發光"},
    "duration_s": DUR,
    "trait": {
        "subject": "platypus",
        "facts": [
            "Anich et al. (2020), Biofluorescence in the platypus (Ornithorhynchus anatinus), Mammalia, DOI 10.1515/mammalia-2020-0027: the fur of three "
            "museum specimens is uniformly brown in visible light and green or cyan under UV; first report in a monotreme mammal "
            "(abstract read at https://agris.fao.org/search/en/records/65dfb3d30f3e94b9e5db7d83).",
            "The fur absorbs UV and re-emits visible light (https://www.sciencedaily.com/releases/2020/10/201029105011.htm).",
            "The purpose is unclear (https://www.nationalgeographic.com/animals/article/glowing-platypus)."],
        "rules": [
            "The joke is the manager's logic (it glows = free lighting / exit sign), not wrong biology.",
            "Patrick never makes light: he is brown the moment the UV torch is off, and he says so.",
            "Only the fur fluoresces; bill, paws and claws do not.",
            "No purpose is claimed for the glow: 'Nobody knows.'",
            "Patrick still wears the SECURITY badge from EP04.",
            "Only two speaking characters; the manager is text on the register screen only (no voice, no face).",
        ],
    },
    "beats": [{"id": "B1", "t": [0, AT["L03"] - 0.1], "name": "Cold open: you are glowing"},
              {"id": "B2", "t": [AT["L03"] - 0.1, AT["L05"] - 0.1], "name": "Off and on"},
              {"id": "B3", "t": [AT["L05"] - 0.1, AT["M1"] - 0.1], "name": "Biology"},
              {"id": "B4", "t": [AT["M1"] - 0.1, AT["L09"] - 0.1], "name": "Promoted to party lighting"},
              {"id": "B5", "t": [AT["L09"] - 0.1, AT["M3"] - 0.1], "name": "Moving light"},
              {"id": "B6", "t": [AT["M3"] - 0.1, AT["L13"] - 0.1], "name": "Emergency exit sign"},
              {"id": "B7", "t": [AT["L13"] - 0.1, DUR], "name": "Lights out"}],
    "lines": lines,
    "manager": [{"id": m["id"], "t": m["t"], "zh": m["zh"]} for m in MANAGER],
    "screens": [
        {"id": "idle", "kind": "idle", "en": "PRIVATE PARTY\nTABLES 1 – 6", "item": "1 ×  Party lighting", "zh": ""},
        {"id": "lighting", "kind": "message", "en": "PERFECT. YOU ARE\nTHE PARTY LIGHTING.", "zh": "太好了。你就是派對燈光。"},
        {"id": "move", "kind": "message", "en": "THE LAMP STAYS.\nYOU MOVE.", "zh": "燈留著。你走動。"},
        {"id": "exit", "kind": "message", "en": "TOMORROW,\nEMERGENCY EXIT SIGN.", "zh": "明天，緊急出口標誌。"},
    ],
    "cards": [],
    "hook": {"t": [0.0, 2.3], "y": 130, "en": ["HE GLOWS", "UNDER UV."], "zh": "他在紫外線下會發光"},
    "overlays": [{"id": "fluor", "kind": "fluor_diagram", "t": [round(AT["L05"] + 0.2, 2), round(ENDS["L06"] + 0.1, 2)],
                  "box": [548, 290, 500, 640], "title": "鴨嘴獸的毛皮", "uv": "紫外線", "vis": "藍綠色可見光", "fur": "毛皮",
                  "l1": "吸收紫外線，放出藍綠色可見光", "l2": "沒有紫外線，就只是棕色"}],
    "end_title": {"t": [END_T0, DUR], "y": 112, "band": True},
    "end_lines": [
        {"text": "INSTINCT SERVICE  EP.08", "font": "ui_latin_file", "size": 58, "color": [201, 164, 90], "stroke": 3},
        {"text": "HE GLOWS UNDER UV", "font": "ui_latin_file", "size": 96, "color": [246, 240, 228], "stroke": 4, "gap": 10},
        {"text": "鴨嘴獸毛皮在紫外線下泛藍綠螢光", "font": "ui_cjk_file", "size": 60, "color": [255, 255, 255], "stroke": 4},
        {"text": "原因至今未明", "font": "ui_cjk_file", "size": 60, "color": [255, 255, 255], "stroke": 4},
    ],
    "badges": True,
    "clock": "21:36",
    "verify": {"keymoments": []},
}

# ------------------------------------------------------------------ layout (world metres; bar top z = 1.08, floor z = 0)
TOP = 1.08
FLOOR = 0.365                     # Patrick's root height with his feet on the floor (EP04)
BZ = 0.925                        # Mr. Bear standing (EP04)
PAT0 = {"pos": [-0.14, 0.64, 0.97], "yaw": 180}
BEAR0 = {"pos": [0.3, -0.74, 0.86], "yaw": 12}
SEAT_T = [0.47, -0.2, 1.6]        # the torch over the bar
CHEST = [-0.14, 0.62, 1.47]       # what it points at
# montage A: both walk towards the camera; B: Patrick serves, Mr. Bear lights him; C: towards table four; then the ending, side by side
A0, A1 = [0.7, -2.8], [0.7, -2.42]
PB, BB = [-0.02, -2.12], [0.92, -1.95]
PC0, PC1, BC0, BC1 = [-0.62, -2.2], [-0.84, -2.32], [0.12, -2.1], [-0.02, -2.16]
PE, BE = [0.14, -2.1], [-0.62, -2.28]


def aim(p, q):
    """euler (degrees) that turns local +Y from p towards q"""
    dx, dy, dz = (b - a for a, b in zip(p, q))
    return [round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 1), 0, round(math.degrees(math.atan2(-dx, dy)), 1)]


def torch(p, q, space="world"):
    return {"carry": "uvtorch", "pos": p, "rot": aim(p, q), "space": space}


def rel(root, yaw, p):
    """world xy(z) -> a character's root frame"""
    a = math.radians(-yaw)
    dx, dy = p[0] - root[0], p[1] - root[1]
    return [round(dx * math.cos(a) - dy * math.sin(a), 3), round(dx * math.sin(a) + dy * math.cos(a), 3), round(p[2] - BZ, 3)]


GUESTS = [  # party guests without lines; id, kind, outfit, hat, scale, extras, (x, y, yaw)
    ("g1", "rabbit", "#7a3550", "cone", 0.95, {"drink": "#d9c26a", "hat_color": "#e0a83c"}, (1.62, -2.62, 35)),
    ("g2", "fox", "#1f4f3a", "cone", 1.05, {"scarf": "#e8e2d6", "hat_color": "#c8453a"}, (-0.62, -2.98, -25)),
    ("g3", "deer", "#c9a45a", None, 1.12, {"drink": "#e0c46c"}, (1.3, -3.2, 12)),
    ("g4", "raccoon", "#3a3f5c", "cone", 1.0, {"drink": "#7a1020", "hat_color": "#4d5f9e"}, (0.28, -3.28, -4)),
    ("g5", "hedgehog", "#5a2a4a", None, 0.88, {"drink": "#d9c26a"}, (-2.35, -2.75, -60)),
]
FW, BW = -3.44, 1.72              # just in front of the front wall / of the back shelves
props = {
    "_doc": "EP08 additions layered over series/set_forest_bar.json by src/blender/main.py. An ordinary-night party (string lights in two halves, "
            "bunting, paper streamers; no holiday decor), Mr. Bear's UV torch with a faint beam, and the serving tray of EP04.",
    "extras": {
        "uv": {"prop": "uvtorch", "origin": [0, 0.17, 0], "dir": [0, 1, 0], "spot": 4.0},
        "patrick_look": {"fluor": "#00d9b4", "fluor_belly": "#12e8c4",
                         "uv": {"cone": [68, 48], "dist": 1.1, "wrap": 0.55, "gain": 1.15, "dark": "#06332e"}},
        "evening": {
            "skip_tables": [1, 2],
            "strings": [["a", [-3.2, 1.0, 2.6], [3.2, 1.0, 2.6], 0.34, 22], ["b", [-3.2, 1.35, 2.8], [3.2, 1.35, 2.8], 0.16, 22],
                        ["a", [-3.2, FW, 2.95], [3.2, FW, 2.95], 0.4, 24], ["b", [-3.2, FW + 0.3, 3.05], [3.2, FW + 0.3, 3.05], 0.62, 24],
                        ["b", [-3.1, -1.4, 3.1], [3.1, -3.3, 3.05], 0.4, 20]],
            "glows": [["a", [-0.9, 0.95, 2.4], 9], ["b", [0.8, 1.0, 2.4], 12], ["a", [-1.2, -3.0, 2.4], 9], ["b", [1.0, -3.0, 2.4], 12]],
            "bunting": [[-3.2, 3.2, FW - 0.02, 2.78, 1], [-3.2, 0.5, BW, 2.5, -1]],
            "streamers": [[x, FW + 0.05, 2.8, ln, i] for i, (x, ln) in enumerate(((-2.7, 1.0), (-1.75, 0.8), (1.02, 1.1), (1.25, 0.8), (2.1, 1.2), (2.75, 0.9)))]
            + [[x, BW - 0.05, 2.55, ln, i + 1] for i, (x, ln) in enumerate(((-2.1, 0.7), (-1.15, 0.55), (0.42, 0.8)))],
            "key_pos": [0.2, -1.35, 3.1], "key_rot": [-14, 0, 0], "key_energy": 95,
        },
        "guests": [dict(id=g, kind=k, outfit=o, hat=h, scale=s, pos=[p[0], p[1], 0.39 * s], yaw=p[2], **x) for g, k, o, h, s, x, p in GUESTS],
        "attach": {"badge_security": {"parent": "patrick.body", "pos": [-0.105, 0.222, 0.375], "rot": [-10, 0, -14]},
                   "uvtorch": {"parent": "bear.R", "pos": [0.0, 0.06, 0.055], "rot": [0, 0, 0]},
                   "uvbeam": {"parent": "prop:uvtorch", "pos": [0, 0, 0], "rot": [0, 0, 0]},
                   "serve_tray": {"parent": "patrick.L", "pos": [0.0, 0.03, 0.022], "rot": [0, 0, 0]}},
    },
    "props": {"glass": {"pos": [-1.3, 0.12, TOP], "yaw": 0}, "uvlamp": {"pos": [0, 0, -5], "yaw": 0},
              "uvtorch": {"pos": SEAT_T, "yaw": 0}, "uvbeam": {"pos": SEAT_T, "yaw": 0}, "serve_tray": {"pos": [0, 0, -5], "yaw": 0}},
    "grips": {"uvtorch": {"pos": [0.0, -0.06, -0.055], "rot": [0, 0, 0]}, "serve_tray": {"pos": [0.0, -0.03, -0.022], "rot": [0, 0, 0]}},
    "cameras": {
        "OPEN8": {"pos": [1.95, 0.12, 1.95], "look": [0.0, -0.04, 1.8], "lens": 24, "focus": [-0.1, 0.4, 1.5], "fstop": 5.6},
        "PAT_CU8": {"pos": [-0.36, -0.42, 1.66], "look": [-0.12, 0.62, 1.47], "lens": 33, "focus": "patrick_head", "fstop": 2.8},
        "TWO8": {"pos": [1.5, 0.08, 1.78], "look": [0.0, 0.23, 1.56], "lens": 25, "focus": "patrick_head", "fstop": 4.5},
        "PAT_FR8": {"pos": [-0.2, -0.62, 1.62], "look": [-0.13, 0.62, 1.42], "lens": 31, "focus": "patrick_head", "fstop": 3.2},
        "BIO8": {"pos": [-0.42, -0.72, 1.7], "look": [0.08, 0.6, 1.55], "lens": 30, "focus": "patrick_head", "fstop": 4.0},
        "BEAR_CU8": {"pos": [0.0, 0.5, 1.8], "look": [-0.04, -0.74, 2.06], "lens": 21, "focus": "bear_head", "fstop": 3.2},
        "PAT_MS8": {"pos": [-0.62, -0.95, 1.55], "look": [-0.12, 0.6, 1.62], "lens": 26, "focus": "patrick_head", "fstop": 4.5},
        "SCREEN8B": {"pos": [-0.73, 0.57, 1.42], "look": [-0.98, 0.1, 1.25], "lens": 45, "focus": "register_screen", "fstop": 2.8},
        "MONT8A": {"pos": [0.62, -0.62, 1.45], "look": [0.38, -2.4, 1.3], "lens": 22, "focus": "patrick_head", "fstop": 5.0},
        "MONT8B": {"pos": [-0.02, -0.95, 1.2], "look": [0.08, -2.15, 0.88], "lens": 25, "focus": "patrick_head", "fstop": 4.0},
        "MONT8C": {"pos": [-0.42, -0.5, 1.55], "look": [-0.41, -2.15, 1.3], "lens": 21, "focus": "bear_head", "fstop": 5.0},
        "PAT_FL8": {"pos": [0.3, -1.12, 1.14], "look": [0.08, -2.1, 0.8], "lens": 26, "focus": "patrick_head", "fstop": 3.5},
        "END8A": {"pos": [-0.1, -0.5, 1.45], "look": [-0.24, -2.2, 1.24], "lens": 23, "focus": "patrick_head", "fstop": 5.6},
        "END8B": {"pos": [-0.2, -0.42, 1.5], "look": [-0.24, -2.2, 1.57], "lens": 20, "focus": "patrick_head", "fstop": 5.6},
    },
}

# ------------------------------------------------------------------ shots (each held for about 2 s or longer, never more than 6 s)
FLOOR_T = round(M1E["M2"] + 0.06, 2)     # cut from the bar to the dining floor
END_CUT = round(ENDS["L12"] + 0.0, 2)
shots = [
    [0.0, "OPEN8", {"push": 0.06}],
    [2.3, "PAT_CU8", {"push": 0.05}],
    ["L03.start-0.12", "TWO8", {"push": 0.05}],
    ["L04.start-0.2", "PAT_FR8", {"push": 0.05}],
    ["L05.start-0.14", "BIO8", {"push": 0.05}],
    ["L06.start-1.3", "BEAR_CU8", {"push": 0.04}],
    ["L07.start-0.14", "PAT_CU8", {"push": 0.05, "offset": [0.05, 0.04, 0.0]}],
    ["M1.t0+0.16", "SCREEN", {"push": 0.06}],
    ["M1.t1-0.5", "PAT_MS8", {"push": 0.05}],
    ["M2.t0-0.06", "SCREEN8B", {"push": 0.06}],
    [FLOOR_T, "MONT8A", {"push": 0.05}],
    ["L10.start-0.06", "MONT8B", {"push": 0.05}],
    ["L11.start-0.12", "MONT8C", {"push": 0.05}],
    ["M3.t0-0.06", "SCREEN", {"push": 0.06}],
    ["M3.t1+0.06", "PAT_FL8", {"push": 0.05}],
    [END_CUT, "END8A", {"push": 0.04}],
    ["L14.start+0.3", "END8B", {"push": 0.03}],
]
shots_doc = {"_doc": "[start, camera preset (series/set_forest_bar.json + episodes/ep08_uv_glow/props.json), options]. Times may be line/manager anchors.",
             "shots": shots}

# ------------------------------------------------------------------ the UV switch: every change of the light in the film
OFF1, ON2, OFF3 = round(AT["L03"] + 0.3, 2), round(AT["L04"] + 0.42, 2), round(ENDS["L13"] + 0.04, 2)
UV = [[0, 1], [OFF1, 0, 0.034], [ON2, 1, 0.034], [OFF3, 0, 0.034]]

# ------------------------------------------------------------------ acting
CUT = 0.0


def key(L, tm, v, d=0.35):
    L.append([tm, v, d])


pat = {"root": [[0, PAT0],
                [FLOOR_T, {"pos": [*A0, FLOOR], "yaw": 6}, CUT], ["L10.start-0.07", {"pos": [*A1, FLOOR], "yaw": 6}, round(AT["L10"] - 0.07 - FLOOR_T, 2)],
                ["L10.start-0.06", {"pos": [*PB, FLOOR], "yaw": -4}, CUT],
                ["L11.start-0.12", {"pos": [*PC0, FLOOR], "yaw": 48}, CUT], ["M3.t0-0.1", {"pos": [*PC1, FLOOR], "yaw": 60}, 1.9],
                ["M3.t0", {"pos": [*PE, FLOOR], "yaw": 0}, CUT]],
       "channels": {}, "hands": {}, "blinks": [[1.55, 0.2], ["L03.start+1.4", 0.16], ["L07.end+0.05", 0.3], ["L08.end-0.1", 0.2], ["L12.start+1.2", 0.2],
                                              ["L14.end+0.5", 0.4]],
       "stride_period": 0.5}
C = pat["channels"]
C["stride"] = [[0, 0], [FLOOR_T, 0.8, CUT], ["L10.start-0.06", 0, CUT], ["L11.start-0.12", 0.7, CUT], ["M3.t0-0.3", 0.7], ["M3.t0", 0, CUT]]
C["lean"] = [[0, -5], [2.3, -2, CUT], ["L03.start", 3, 0.4], ["L05.start", 3], ["L07.start", 0, 0.4], ["L08.start", 5, 0.4], [FLOOR_T, 2, CUT], ["L10.start-0.06", 0, CUT],
             ["L10.start+0.5", 5, 0.4], ["M3.t0", 0, CUT]]
C["head"] = [[0, [-3, -34, 0]], [1.2, [1, -40, 3], 0.4], [2.3, [2, 6, 0], CUT], ["L02.start+0.7", [4, -10, 0], 0.3], ["L02.start+1.2", [4, 8, 0], 0.32], ["L02.end", [2, 2, 0], 0.35],
             ["L03.start-0.12", [2, -30, 0], CUT], [round(OFF1 + 0.3, 2), [-14, -8, 0], 0.3], ["L03.start+1.4", [2, -32, 0], 0.35],
             ["L04.start-0.2", [-6, 4, 0], CUT], [round(ON2 + 0.35, 2), [-14, -12, 0], 0.3], ["L04.end-0.3", [3, 2, 0], 0.35],
             ["L05.start-0.14", [2, 4, 0], CUT], ["L05.start+0.9", [-16, 22, 0], 0.4], ["L05.start+1.9", [2, 8, 2], 0.4], ["L05.end", [4, 4, 0], 0.4],
             ["L07.start-0.14", [3, 0, 0], CUT], ["L07.start+0.5", [0, -9, 5], 0.3], ["L07.end", [2, 6, -4], 0.35],
             ["M1.t1-0.5", [-2, 28, 0], CUT], ["L08.start+0.2", [4, 2, 0], 0.35], ["L08.start+0.9", [3, -22, 0], 0.35], ["L08.end+0.1", [2, 4, 0], 0.4],
             [FLOOR_T, [3, -8, 0], CUT], ["L09.start+0.9", [2, 26, 0], 0.4], ["L10.start-0.06", [4, 2, 0], CUT], ["L10.start+1.2", [6, -14, 0], 0.35], ["L10.end", [4, 2, 0], 0.35],
             ["L11.start-0.12", [2, -36, 0], CUT], ["L11.end", [4, -44, 0], 0.5],
             ["M3.t0", [3, 0, 0], CUT], ["L12.start+0.3", [4, -8, 0], 0.3], ["L12.start+1.3", [-14, 8, 0], 0.35], ["L12.end-0.2", [4, 0, 0], 0.3],
             ["L13.start", [8, 24, 0], 0.35], [round(OFF3 + 0.15, 2), [6, 20, 0], 0.3], ["L14.start+0.25", [6, 2, 0], 0.35], ["L14.end+0.4", [7, 3, 4], 0.6]]
C["look"] = [[0, [0.35, 0.2]], [2.3, [0.3, 0.1], CUT], ["L03.start-0.12", [0.3, 0.1], CUT], [round(OFF1 + 0.3, 2), [0, -0.6], 0.25], ["L03.start+1.4", [0.3, 0.1], 0.3],
             ["L04.start-0.2", [0, -0.4], CUT], ["L04.end-0.3", [0, 0.1], 0.3], ["L05.start+0.9", [-0.2, -0.7], 0.3], ["L05.start+1.9", [0, 0.1], 0.3],
             ["M1.t1-0.5", [-0.5, -0.2], CUT], ["L08.start+0.2", [0, 0.1], 0.3], [FLOOR_T, [0, 0.1], CUT], ["L13.start", [-0.5, 0.5], 0.3], ["L14.start+0.25", [0, 0.12], 0.3]]
C["lid"] = [[0, 0.02], [1.6, 0.35, 0.4], [2.3, 0.5, CUT], ["L02.end", 0.42, 0.3], ["L03.start-0.12", 0.4, CUT], [round(OFF1 + 0.2, 2), 0.1, 0.2], ["L04.start-0.2", 0.12, CUT],
            ["L05.start", 0.18, 0.3], ["L07.start-0.14", 0.25, CUT], ["M1.t1-0.5", 0.1, CUT], ["L10.start-0.06", 0.32, CUT], ["L11.start-0.12", 0.2, CUT], ["M3.t0", 0.25, CUT],
            ["L14.start+0.2", 0.34, 0.3]]
C["squeeze"] = [[0, 0], [2.3, 0.35, CUT], ["L02.end", 0.2, 0.3], ["L03.start-0.12", 0.0, CUT]]
C["brow"] = [[0, 0.95], [1.6, 0.6, 0.4], [2.3, 0.1, CUT], ["L03.start-0.12", 0.3, CUT], ["L04.start", 0.5, 0.3], ["L07.start+0.4", 0.9, 0.25], ["M1.t1-0.5", 0.9, CUT],
             ["L08.end", 0.5, 0.3], [FLOOR_T, 0.3, CUT], ["L10.start+0.3", 0.6, 0.3], ["L12.start", 0.5, 0.3], ["L14.start", 0.4, 0.4]]
C["worry"] = [[0, 0.6], [2.3, 0.75, CUT], ["L03.start", 0.4, 0.4], ["M1.t1-0.5", 0.9, CUT], [FLOOR_T, 0.6, CUT], ["L10.start", 0.8, 0.3], ["M3.t0", 0.55, CUT], ["L14.start", 0.65, 0.4]]
C["smile"] = [[0, 0.0], ["L04.start", 0.12, 0.3], ["M1.t0", 0.0, 0.3]]
C["mouth_open"] = [[0, 0.32], [0.9, 0.0, 0.3]]
C["bowtie_tilt"] = [[0, 11]]
C["swallow"] = [[0, 0]]
C["sway"] = [[0, 0]]
C["tail_wag"] = [[0, 0]]
RR, RL = {"world": [-0.42, 0.32, 1.118], "rot": [0, 0, 186]}, {"world": [0.14, 0.33, 1.118], "rot": [0, 0, 174]}
UPR, UPL = {"body": [0.3, 0.27, 0.36]}, {"body": [-0.31, 0.27, 0.36]}
TRAY = {"carry": "serve_tray", "pos": [-0.31, 0.2, 0.6], "rot": [0, 0, 0], "space": "self"}
TRAY2 = {"carry": "serve_tray", "pos": [-0.3, 0.27, 0.52], "rot": [0, 0, 0], "space": "self"}
SIDE_R, SIDE_L = {"body": [0.25, 0.12, 0.08]}, {"body": [-0.25, 0.12, 0.08]}
pat["hands"]["R"] = [[0, UPR], [2.0, UPR], [2.3, {"body": [0.24, 0.32, 0.5]}, CUT], ["L02.end", {"body": [0.26, 0.31, 0.44]}, 0.4], ["L03.start-0.12", UPR, CUT],
                     [round(OFF1 + 0.35, 2), {"body": [0.2, 0.36, 0.33]}, 0.3], ["L03.end", RR, 0.4], ["L05.start+0.4", RR], ["L05.start+0.85", {"body": [0.2, 0.36, 0.33]}, 0.4],
                     ["L05.start+1.7", {"body": [0.2, 0.36, 0.33]}], ["L05.start+2.2", {"body": [0.33, 0.3, 0.38]}, 0.4], ["L05.end", RR, 0.4],
                     ["L07.start+0.1", RR], ["L07.start+0.45", {"body": [0.36, 0.27, 0.36]}, 0.3], ["L07.end+0.2", RR, 0.4], ["L08.start+0.4", RR],
                     ["L08.start+0.85", {"body": [0.24, 0.42, 0.42]}, 0.35], ["L08.end+0.1", {"body": [0.24, 0.4, 0.4]}],
                     [FLOOR_T, SIDE_R, CUT], ["L10.start+0.3", SIDE_R], ["L10.start+0.7", {"body": [0.12, 0.29, 0.4]}, 0.35], ["L10.end", SIDE_R, 0.4], ["M3.t0", SIDE_R, CUT],
                     ["L12.start+0.9", SIDE_R], ["L12.start+1.35", {"body": [0.2, 0.33, 0.33]}, 0.35], ["L12.end", SIDE_R, 0.35]]
pat["hands"]["L"] = [[0, UPL], [2.0, UPL], [2.3, {"body": [-0.24, 0.32, 0.48]}, CUT], ["L02.end", {"body": [-0.27, 0.31, 0.42]}, 0.4], ["L03.start-0.12", RL, CUT], ["L07.start+0.1", RL],
                     ["L07.start+0.45", {"body": [-0.36, 0.27, 0.36]}, 0.3], ["L07.end+0.2", RL, 0.4], [FLOOR_T, TRAY, CUT], ["L10.start-0.06", TRAY2, CUT], ["L11.start-0.12", TRAY, CUT],
                     ["M3.t0", SIDE_L, CUT]]

# ---- Mr. Bear: the torch rides in his right paw in every shot; aim() keeps the beam on Patrick
def lit(root, yaw, tpos, patxy, z):
    """a torch pose in Mr. Bear's own frame that points at Patrick"""
    p = rel(root, yaw, tpos)
    return torch(p, rel(root, yaw, [*patxy, z]), "self")


HOLD0 = torch(SEAT_T, CHEST)
LOW0 = torch([0.5, -0.24, 1.5], [0.2, 0.5, 1.1])                    # sinks a little while it is switched off
A_T = lit([0.0, 0.0], 0, [0.36, 0.62, 1.34], [0.74, 0.02], 1.0)      # same relative pose while they walk
B_YAW = 88
B_T = lit(BB, B_YAW, [0.52, -1.62, 1.38], PB, 0.95)
C_T = lit(BC0, 92, [-0.24, -1.72, 1.42], [PC0[0] - 0.12, PC0[1]], 0.95)
E_T = lit(BE, -8, [-0.3, -1.7, 1.32], PE, 0.95)
E_LOW = lit(BE, -8, [-0.3, -1.72, 1.22], [0.0, -1.0], 0.75)
bear = {"root": [[0, BEAR0],
                 [FLOOR_T, {"pos": [A0[0] - 0.74, A0[1] - 0.02, BZ], "yaw": 0}, CUT],
                 ["L10.start-0.07", {"pos": [A1[0] - 0.74, A1[1] - 0.02, BZ], "yaw": 0}, round(AT["L10"] - 0.07 - FLOOR_T, 2)],
                 ["L10.start-0.06", {"pos": [*BB, BZ], "yaw": B_YAW}, CUT],
                 ["L11.start-0.12", {"pos": [*BC0, BZ], "yaw": 72}, CUT], ["M3.t0-0.1", {"pos": [*BC1, BZ], "yaw": 80}, 1.9],
                 ["M3.t0", {"pos": [*BE, BZ], "yaw": -8}, CUT]],
        "channels": {}, "hands": {}, "taps": [], "blinks": [[2.0, 0.4], ["L06.end+0.1", 0.45], ["L09.end+0.1", 0.4], ["L14.end+0.9", 0.5]], "stride_period": 1.0}
B = bear["channels"]
B["stand"] = [[0, 0], [FLOOR_T, 1, CUT]]
B["stride"] = [[0, 0], [FLOOR_T, 0.8, CUT], ["L10.start-0.06", 0, CUT], ["L11.start-0.12", 0.6, CUT], ["M3.t0", 0, CUT]]
B["head"] = [[0, [-16, 18, 0]], ["L01.start+0.3", [-13, 20, 4], 0.3], ["L01.end+0.3", [-16, 18, 0], 0.4], ["L03.start", [-14, 20, 0], 0.4], [round(OFF1 + 0.5, 2), [-20, 22, 0], 0.4],
             ["L06.start-0.4", [-14, 16, 0], 0.4], ["L06.start+0.1", [-9, 13, 6], 0.25], ["L07.start", [-14, 18, 0], 0.4],
             [FLOOR_T, [-14, -24, 0], CUT], ["L09.start+0.4", [-6, -6, 0], 0.4], ["L09.end+0.1", [-10, -14, 0], 0.4], ["L10.start-0.06", [-24, 8, 0], CUT],
             ["L11.start-0.12", [-10, -26, 0], CUT], ["L11.start+0.9", [-12, 6, 0], 0.5], ["L11.end", [-10, -18, 0], 0.4],
             ["M3.t0", [-22, -30, 0], CUT], ["L13.start+0.3", [-20, -32, 0], 0.3], [round(OFF3 + 0.4, 2), [-26, -30, 0], 0.4], ["L14.start+0.9", [-6, 2, 0], 0.5], ["L14.end+0.5", [-4, 4, 0], 0.4]]
B["look"] = [[0, [0, 0.0]], [FLOOR_T, [0.2, 0], CUT], ["M3.t0", [0.2, -0.2], CUT], ["L14.start+0.9", [0, 0.05], 0.4]]
B["lid"] = [[0, 0.0], [1.7, 0.15, 0.4], ["L06.start", 0.25, 0.3], [FLOOR_T, 0.42, CUT], ["M3.t0", 0.35, CUT]]
B["brow"] = [[0, 1.0], [1.7, 0.7, 0.4], ["L06.start", 0.95, 0.25], ["L07.start", 0.4, 0.4], [FLOOR_T, 0.4, CUT], ["L11.start", 0.2, 0.3], ["M3.t0", 0.35, CUT]]
B["frown"] = [[0, 0.0], ["L06.start", 0.1, 0.3], ["L11.start", 0.5, 0.3], ["M3.t0", 0.1, CUT]]
B["lean"] = [[0, 7], ["L03.start", 5, 0.4], [FLOOR_T, 0, CUT]]
B["mouth_open"] = [[0, 0.5], [0.28, 0.0, 0.2]]
FL = {"world": [0.0, -0.3, 1.14], "rot": [0, 0, 8]}
STAND_L = {"body": [-0.52, 0.14, 0.1]}
bear["hands"]["R"] = [[0, HOLD0], [round(OFF1 + 0.1, 2), HOLD0], [round(OFF1 + 0.5, 2), LOW0, 0.35], ["L04.start-0.2", torch([0.5, -0.28, 1.5], CHEST), CUT], [round(ON2 - 0.02, 2), HOLD0, 0.3],
                      [FLOOR_T, A_T, CUT], ["L10.start-0.06", B_T, CUT], ["L11.start-0.12", C_T, CUT], ["M3.t0", E_T, CUT], [round(OFF3 + 0.08, 2), E_T], [round(OFF3 + 0.55, 2), E_LOW, 0.45]]
bear["hands"]["L"] = [[0, FL], [FLOOR_T, STAND_L, CUT]]

guests = {}
for g, k_, o_, h_, s_, x_, p_ in GUESTS:
    z = 0.39 * s_
    guests[g] = {"root": [[0, {"pos": [p_[0], p_[1], z], "yaw": p_[2]}]],
                 "channels": {"head": [[0, [-4, 0, 0]]], "lean": [[0, 0]], "drink": [[0, 1.0 if "drink" in x_ else 0.0]]},
                 "jostle": [[0, 0.5], [FLOOR_T, 0.8, CUT], ["M3.t0", 0.35, CUT]]}
# heads follow the moving light
for g, a, b, c, d in (("g1", 20, 45, 45, 25), ("g2", -40, -20, 20, -15), ("g3", 15, 40, 40, 20), ("g4", -15, 8, 25, 0), ("g5", -10, -10, -5, -10)):
    guests[g]["channels"]["head"] += [[FLOOR_T, [-10, a, 0], CUT], ["L10.start-0.06", [-10, b, 0], CUT], ["L11.start-0.12", [-8, c, 0], CUT], ["M3.t0", [-8, d, 0], CUT],
                                      [round(OFF3 + 0.5, 2), [0, d * 0.5, 0], 0.4]]
guests["g1"]["root"] += [["L10.start-0.06", {"pos": [0.62, -2.95, 0.39 * 0.95], "yaw": 8}, CUT], ["L11.start-0.12", {"pos": [1.1, -2.9, 0.39 * 0.95], "yaw": 35}, CUT],
                         ["M3.t0", {"pos": [1.0, -2.85, 0.39 * 0.95], "yaw": 25}, CUT]]
guests["g4"]["root"] += [["L10.start-0.06", {"pos": [-0.66, -2.75, 0.39], "yaw": -30}, CUT], ["L11.start-0.12", {"pos": [-0.3, -3.2, 0.39], "yaw": 20}, CUT],
                         ["M3.t0", {"pos": [0.42, -3.2, 0.39], "yaw": 5}, CUT]]


def tm(x):
    if isinstance(x, (int, float)):
        return float(x)
    m = re.match(r"^([A-Z]\d+)\.(start|end|t0|t1)\s*(?:([+-])\s*([\d.]+))?$", x)
    base = {"start": AT, "t0": AT, "end": ENDS, "t1": M1E}[m.group(2)][m.group(1)]
    return base + float(m.group(4) or 0) * (-1 if m.group(3) == "-" else 1)


for D_ct in (C, B, pat["hands"], bear["hands"]):
    for k in D_ct:
        D_ct[k].sort(key=lambda q: tm(q[0]))

# the room is a dim party all evening, so the torch reads clearly; only the string lights change (half of them go off with the manager's order)
HALF = round(M1E["M1"] - 0.12, 2)   # seen happening behind Patrick
DIMS = {"key_warm": 0.42, "fill_front": 0.5, "pendant0": 0.55, "pendant1": 0.55, "pendant2": 0.55, "window_front_light": 0.6, "window_back_light": 0.8}
lights = {k: [[0, v]] for k, v in DIMS.items()}
lights["party_a"] = [[0, 1.0]]
lights["party_b"] = [[0, 1.0], [HALF, 0.0, 0.04]]

acting = {"_doc": "Performance for EP08. Same vocabulary as EP01-EP07 (see src/blender/perform.py). 'uv' is the torch switch; Patrick's fur only "
                  "fluoresces inside its beam while it is on.",
          "patrick": pat, "bear": bear, "guests": guests, "props": {}, "paths": {}, "ripples": [],
          "props_pose": {
              "menu": [[0, {"pos": [-1.85, 0.05, 1.089], "rot": [0, 0, 12], "close": 1.0}]], "fridge_door": [[0, 0]], "dimmer": [[0, 0]],
              "screen": [[0, "idle"]] + [[f"{m['id']}.t0", m["screen"], 0.0] for m in MANAGER],
              "buzz": [[f"{m['id']}.t0", 0.55] for m in MANAGER],
              "visible": {"serve_tray": [[0, 0, 0], [FLOOR_T, 1, 0], ["M3.t0", 0, 0]]},
          },
          "lights": lights, "uv": UV}

sound = {
    "_doc": "Sound design for EP08. Same mixer as EP04-EP07 (auto-ducking under every line); the lounge chords get a soft party pulse. "
            "cues: [t, sfx, gain dB, pan].",
    "music": {"db": -25.5, "key": "F", "bpm": 104, "bells": False, "party": True},
    "auto_duck": {"music_db": -8.0, "ambience_db": -4.0},
    "ambience": {"room_db": -46.0, "murmur_db": -41.0, "clink_db": -40.0, "fridge_hum_db": -52.0, "fridge_open_boost_db": 0.0},
    "shimmer": [1e9, 1e9],
    "duck": [[round(OFF3, 2), DUR, -3.0, -2.0]],
    "silences": [],
    "cues": [
        *[[x, "uv_click", -23, 0.15] for x in (OFF1, ON2, OFF3)],
        [HALF, "lights_half", -25, 0.3],
        *[[f"{m['id']}.t0", "buzz", -24, -0.35] for m in MANAGER],
        *[[f"{m['id']}.t0+0.12", "notify", -27, -0.35] for m in MANAGER],
        *[[round(FLOOR_T + 0.1 + 0.25 * i, 2), "step", -35, -0.1] for i in range(7)],
        *[[round(AT["L11"] + 0.05 + 0.25 * i, 2), "step", -36, -0.2] for i in range(7)],
        [round(FLOOR_T + 0.45, 2), "bottle_rattle", -36, 0.1], ["L11.start+0.7", "bottle_rattle", -37, -0.2],
        [round(OFF3 + 0.3, 2), "jacket_rustle", -38, -0.2],
    ],
}
script["verify"]["keymoments"] = sorted({0.0, 0.5, 1.5, round(OFF1 - 0.1, 2), round(OFF1 + 0.2, 2), round(ON2 - 0.1, 2), round(ON2 + 0.2, 2), round(OFF3 - 0.1, 2), round(OFF3 + 0.2, 2),
                                         round(END_T0 + 1.2, 1), round(DUR - 0.2, 1)} | {round(AT[k] + 0.7, 1) for k in AT})

SHOT_NOTE = [
    "跨吧台廣角：開場大字；黑熊先生用 UV 手電筒照派崔克，派崔克全身泛藍綠光，兩人都愣住；背景是派對燈串與彩帶",
    "派崔克特寫（UV 開）：Please stop pointing that.",
    "側面：黑熊先生手上的手電筒「喀」一聲關掉，派崔克立刻變回棕色",
    "派崔克正面：先是棕色，說到 Only under UV light 時手電筒打開，毛皮瞬間變藍綠；嘴喙與腳掌不發光",
    "派崔克（UV 開）＋右上方 2D 線稿：紫外線進入毛皮，放出藍綠色可見光",
    "黑熊先生特寫：Why?（線稿仍在右上方）",
    "派崔克特寫（UV 開）攤手：Nobody knows.",
    "收銀機螢幕震動：YOU ARE THE PARTY LIGHTING",
    "派崔克中景：身後的燈串熄掉一半；I need the UV lamp.",
    "收銀機螢幕近景：THE LAMP STAYS. YOU MOVE.",
    "用餐區：派崔克端著托盤走在客人之間，黑熊先生拿手電筒跟著照；Very festive.",
    "派崔克近景：I am staff, not decor.",
    "黑熊先生照著派崔克往四號桌走：Table four needs more light.",
    "收銀機螢幕：EMERGENCY EXIT SIGN.",
    "派崔克近景（UV 開）：Without UV, I am just brown.",
    "兩人並肩：Lights out. 手電筒關掉，派崔克恢復棕色",
    "兩人並肩，派崔克看鏡頭：Still no raise.；片尾標題",
]


def script_md():
    who = {"bear": "黑熊先生", "patrick": "派崔克"}
    scr = {s["id"]: s for s in script["screens"]}
    nl = lambda z: z.replace("\\N", "")  # noqa: E731
    ev = [(ln["at"], f"- **{ln['at']:.2f}** {who[ln['who']]}：{ln['en']}　／　{nl(ln['zh'])}") for ln in lines]
    for m in MANAGER:
        en = scr[m["screen"]]["en"].replace("\n", " ")
        ev.append((m["t"][0], f"- **{m['t'][0]:.2f}** 收銀機螢幕（經理，至 {m['t'][1]:.2f}）：{en}　／　{nl(m['zh'])}"))
    h = script["hook"]
    ev.append((-1, f"- **0.00** 開場大字（至 {h['t'][1]:.1f}）：{' '.join(h['en'])}　／　{h['zh']}"))
    ev.append((0.01, "- **0.00** UV 手電筒：開（派崔克已泛藍綠光）"))
    ev += [(x, f"- **{x:.2f}** UV 手電筒：{'開，毛皮變藍綠' if on else '關，毛皮恢復棕色'}") for x, on in ((OFF1, 0), (ON2, 1), (OFF3, 0))]
    ev.append((HALF, f"- **{HALF:.2f}** 派對燈串熄滅一半"))
    o = script["overlays"][0]
    ev.append((o["t"][0], f"- **{o['t'][0]:.2f}** 2D 線稿（至 {o['t'][1]:.2f}）：BIOFLUORESCENCE，「{o['l1']}」「{o['l2']}」"))
    et = script["end_title"]
    ev.append((et["t"][0], f"- **{et['t'][0]:.2f}** 片尾標題（至 {et['t'][1]:.1f}）：" + " / ".join(x["text"] for x in script["end_lines"])))
    ev.sort(key=lambda e: e[0])
    out = ["# EP.08《他在紫外線下會發光｜He Glows Under UV》劇本", "",
           f"長度 {DUR:g} 秒（1080×1920、30 fps、{int(round(DUR * 30))} 幀）。時間單位為秒，是台詞開始的時間。"
           "經理只以吧台收銀機螢幕上的文字出現，沒有聲音也沒有臉。", ""]
    for b in script["beats"]:
        out += [f"## {b['id']}｜{b['name']}（{b['t'][0]:.2f}–{b['t'][1]:.2f}）", ""]
        out += [e[1] for e in ev if b["t"][0] <= max(e[0], 0) < b["t"][1]]
        out.append("")
    st = [tm(sh[0]) for sh in shots] + [DUR]
    out += ["## 鏡頭表", "", "| # | 開始 | 結束 | 長度 | 鏡頭 | 畫面 |", "|---|---|---|---|---|---|"]
    for i, sh in enumerate(shots):
        out.append(f"| {i + 1} | {st[i]:.2f} | {st[i + 1]:.2f} | {st[i + 1] - st[i]:.2f} | {sh[1]} | {SHOT_NOTE[i]} |")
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
