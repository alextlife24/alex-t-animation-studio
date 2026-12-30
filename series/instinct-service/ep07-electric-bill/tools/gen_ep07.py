"""Writes episodes/ep07_electric_bill/{script,props,shots,acting,sound}.json and script.md. Run from the episode root.

EP07 keeps the EP04-EP06 retention cut: the hook title, Patrick with his eyes shut and his bill in the bar sink, the escaping
shrimp and Mr. Bear are all on screen at frame 0, the first line starts at 0.3 s, and every line / manager message follows the
previous one after a fixed gap (start times are computed here from the real Kokoro durations in build/<ep>/voice_manifest.json).
"""
import json
import os

EP = "ep07_electric_bill"
ED = f"episodes/{EP}/"


def dump(name, d):
    with open(ED + name, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ script
# (id, beat, who, en, zh, extra line options for src/tts.py) in spoken order; manager messages are ("M", id, screen, seconds on screen, zh)
SEQ = [
    ("L01", "B1", "bear", "The shrimp escaped.", "蝦子逃走了。", None),
    ("L02", "B1", "patrick", "I know.", "我知道。", None),
    ("M", "M1", "eyes", 2.2, "經理：派崔克。\\N睜開眼睛。"),
    ("L03", "B2", "patrick", "They close underwater.", "在水裡會自己閉上。", {"pitch_adjust": 0.9}),
    ("L04", "B2", "bear", "Then how—", "那你怎麼——", None),
    ("L05", "B3", "patrick", "My bill feels tiny electric fields.", "我的嘴喙能感覺微弱電場。", None),
    ("L06", "B3", "patrick", "From living prey.", "來自活的獵物。", None),
    ("L07", "B3", "patrick", "Even in the dark.", "就算一片漆黑。", None),
    ("L08", "B3", "bear", "Like a metal detector.", "像金屬探測器。", None),
    ("M", "M2", "lost", 2.55, "經理：太好了。\\N失物招領部。"),
    ("L09", "B4", "patrick", "That is not how this works.", "不是這樣運作的。", None),
    ("L10", "B5", "bear", "Found it. Now find my spoon.", "找到了。那幫我找湯匙。", {"sentence_pause": 0.3}),
    ("L11", "B5", "patrick", "It has no heartbeat.", "它沒有心跳。", None),
    ("M", "M3", "notlost", 2.4, "經理：那湯匙不是遺失。"),
    ("M", "M4", "retired", 2.05, "經理：它退休了。"),
    ("L12", "B6", "patrick", "Unlike me.", "不像我。", None),
    ("L13", "B7", "patrick", "I am not Wi-Fi.", "我不是 Wi-Fi。", None),
    ("L14", "B7", "patrick", "Still no raise.", "還是沒加薪。", None),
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
        i, b, w, en, zh, opt = e
        lines.append(dict(id=i, beat=b, who=w, at=round(t, 2), en=en, zh=zh, **(opt or {})))
        t += DURS.get(i, 1.8) + GAP
LAST_END = t - GAP
END_T0 = round(LAST_END + 0.15, 2)
DUR = round(END_T0 + 2.5, 1)
AT = {ln["id"]: ln["at"] for ln in lines}
AT.update({m["id"]: m["t"][0] for m in MANAGER})
ENDS = {ln["id"]: ln["at"] + DURS.get(ln["id"], 1.8) for ln in lines}

script = {
    "episode": 7,
    "title": {"en": "His Bill Finds Dinner in the Dark", "zh": "他的嘴喙能在黑暗中找到晚餐"},
    "duration_s": DUR,
    "trait": {
        "subject": "platypus",
        "facts": [
            "Underwater the platypus closes its eyes, ears and nostrils; the bill carries electroreceptors and pressure receptors "
            "(Australian Museum, https://australian.museum/learn/animals/mammals/platypus/).",
            "About 40 000 electroreceptors sit in rows along the soft bill; a shrimp's muscle contraction makes an electrical pulse the bill picks up; "
            "the platypus sweeps its bill from side to side; mechanoreceptors sense touch and pressure (University of Western Australia SPICE fact sheet, "
            "https://www.uwa.edu.au/study/-/media/faculties/science/docs/platypus-electroreception.pdf).",
            "It hunts like this in murky or dark water (McGill Office for Science and Society, https://www.mcgill.ca/oss/node/6938).",
            "American Museum of Natural History, https://www.amnh.org/explore/news-blogs/platypus-electroreception-hunting (given in the brief)."],
        "rules": [
            "The joke is the manager's logic (senses electricity = metal detector / lost and found / Wi-Fi), not wrong biology; Patrick denies each one.",
            "Electroreception is a sense: the bill never emits, charges, shocks or glows.",
            "It finds the live shrimp by the weak field of its muscles; it never finds the spoon.",
            "Eyes are closed whenever the bill is in the water, and he never speaks while it is.",
            "Patrick still wears the SECURITY badge from EP04.",
            "Only two speaking characters; the manager is text on the register screen only (no voice, no face).",
        ],
    },
    "beats": [{"id": "B1", "t": [0, AT["M1"] - 0.1], "name": "Cold open: the shrimp escaped"},
              {"id": "B2", "t": [AT["M1"] - 0.1, AT["L05"] - 0.1], "name": "Open your eyes"},
              {"id": "B3", "t": [AT["L05"] - 0.1, AT["M2"] - 0.1], "name": "Biology"},
              {"id": "B4", "t": [AT["M2"] - 0.1, AT["L10"] - 0.1], "name": "Lost and found"},
              {"id": "B5", "t": [AT["L10"] - 0.1, AT["M3"] - 0.1], "name": "Catch, and a new request"},
              {"id": "B6", "t": [AT["M3"] - 0.1, AT["L13"] - 0.1], "name": "The spoon retires"},
              {"id": "B7", "t": [AT["L13"] - 0.1, DUR], "name": "Ending"}],
    "lines": lines,
    "manager": [{"id": m["id"], "t": m["t"], "zh": m["zh"]} for m in MANAGER],
    "screens": [
        {"id": "idle", "kind": "idle", "en": "BAR · SEAT 2\nVERY FRESH", "item": "1 ×  Shrimp (escaped)", "zh": ""},
        {"id": "eyes", "kind": "message", "en": "PATRICK.\nOPEN YOUR EYES.", "zh": "派崔克。睜開眼睛。"},
        {"id": "lost", "kind": "message", "en": "PERFECT. LOST AND\nFOUND DEPARTMENT.", "zh": "太好了。失物招領部。"},
        {"id": "notlost", "kind": "message", "en": "THEN THE SPOON\nIS NOT LOST.", "zh": "那湯匙不是遺失。"},
        {"id": "retired", "kind": "message", "en": "IT IS RETIRED.", "zh": "它退休了。"},
    ],
    "cards": [],
    "hook": {"t": [0.0, 2.7], "y": 130, "en": ["HIS BILL FINDS", "DINNER IN THE DARK."], "zh": "他的嘴喙能在黑暗中找到晚餐"},
    "overlays": [{"id": "bill", "kind": "bill_diagram", "t": [round(AT["L05"] + 0.45, 2), round(AT["L07"] - 0.32, 2)],
                  "box": [548, 290, 500, 640], "title": "鴨嘴獸的嘴喙", "rec": "電感受器・約四萬個", "prey": "活蝦",
                  "l1": "活蝦肌肉收縮，產生微弱電場", "l2": "嘴喙左右掃動，找出方向", "l3": "只會接收，不會放電"}],
    "end_title": {"t": [END_T0, DUR], "y": 220, "band": True},
    "end_lines": [
        {"text": "INSTINCT SERVICE  EP.07", "font": "ui_latin_file", "size": 58, "color": [201, 164, 90], "stroke": 3},
        {"text": "HIS BILL FINDS DINNER IN THE DARK", "font": "ui_latin_file", "size": 84, "color": [246, 240, 228], "stroke": 4, "gap": 10},
        {"text": "鴨嘴獸閉眼潛水", "font": "ui_cjk_file", "size": 64, "color": [255, 255, 255], "stroke": 4},
        {"text": "用嘴喙感應獵物的微弱電場", "font": "ui_cjk_file", "size": 64, "color": [255, 255, 255], "stroke": 4},
    ],
    "badges": True,
    "clock": "22:13",
    "verify": {"keymoments": []},
}

# ------------------------------------------------------------------ layout (world metres; bar top z = 1.08, Patrick behind at y 0.64)
TOP = 1.08
CX, CY = -0.12, 0.08             # centre of the bar sink
SINK = {"pos": [CX, CY, TOP], "size": [0.56, 0.34, 0.185], "water": 0.155, "ring": 0.075, "ripple_pool": 12, "drops": 64, "shrimp": 2.4}
WZ = TOP + SINK["water"]          # water surface
SWIM = WZ - 0.045
PLATE0 = [0.29, 0.06, TOP]        # empty shrimp plate beside the sink
PLATE1 = [0.35, -0.11, TOP]       # pushed over to Mr. Bear
ON = [0.0, -0.012, 0.043]         # shrimp on the plate, in the plate's frame
PAT0 = {"pos": [-0.14, 0.64, 0.97], "yaw": 180}
PAT_PUT = {"pos": [-0.03, 0.62, 0.97], "yaw": 184}
PAT_PUSH = {"pos": [0.06, 0.62, 0.97], "yaw": 188}
PAT_END = {"pos": [-0.02, 0.62, 0.97], "yaw": 215}
SPOON_POCKET = {"parent": "bear.body", "pos": [-0.2, 0.385, 0.68], "rot": [58, 0, 14]}

props = {
    "_doc": "EP07 additions layered over series/set_forest_bar.json by src/blender/main.py. The holiday decor is gone (EP01-EP03 night bar). New: a "
            "porcelain bar sink with tap and water, one live shrimp, its plate, and Mr. Bear's spoon, which sits in his breast pocket all along.",
    "extras": {
        "sink": SINK,
        "attach": {"badge_security": {"parent": "patrick.body", "pos": [-0.105, 0.222, 0.375], "rot": [-10, 0, -14]}, "spoon": SPOON_POCKET},
    },
    "props": {"glass": {"pos": [-1.3, 0.12, TOP], "yaw": 0}, "uvlamp": {"pos": [-1.62, 0.16, TOP], "yaw": -40},
              "shrimp_plate": {"pos": PLATE0, "yaw": 0}, "shrimp": {"pos": [CX, CY, SWIM], "yaw": 0}, "spoon": {"pos": [0, 0, -5], "yaw": 0}},
    "grips": {
        "shrimp": {"pos": [0.0, 0.0, 0.012], "rot": [0, 0, 0]},
        "shrimp@bill": {"pos": [-0.345, 0.0, 0.066], "rot": [0, 0, -90]},       # inverse of the shrimp's place across the bill tip
        "shrimp_plate": {"pos": [-0.03, 0.105, 0.03], "rot": [0, 0, 180]},      # Patrick's left paw, his side of the plate
        "spoon": {"pos": [0.0, -0.315, 0.012], "rot": [0, 0, 0]},                # Mr. Bear's right paw on the handle
    },
    "cameras": {
        "OPEN7": {"pos": [1.3, -0.12, 1.92], "look": [-0.05, 0.02, 1.5], "lens": 24, "focus": [-0.1, 0.1, 1.35], "fstop": 5.6},
        "PAT_CU7": {"pos": [-0.3, -0.42, 1.68], "look": [-0.1, 0.62, 1.47], "lens": 34, "focus": "patrick_head", "fstop": 2.6},
        "BEAR_CU7": {"pos": [0.0, 0.42, 1.76], "look": [0.32, -0.74, 1.8], "lens": 30, "focus": "bear_head", "fstop": 2.8},
        "SCAN7": {"pos": [-0.6, -0.95, 1.78], "look": [0.1, 0.3, 1.56], "lens": 27, "focus": "patrick_head", "fstop": 4.0},
        "WATER7": {"pos": [-0.42, -0.5, 1.72], "look": [-0.04, 0.06, 1.42], "lens": 23, "focus": [-0.14, -0.03, 1.25], "fstop": 4.5},
        "DARK7": {"pos": [-0.62, -0.62, 1.6], "look": [-0.12, 0.3, 1.42], "lens": 30, "focus": "patrick_head", "fstop": 3.2},
        "PAT_MS7": {"pos": [-0.5, -1.05, 1.66], "look": [-0.13, 0.5, 1.38], "lens": 32, "focus": "patrick_head", "fstop": 3.2},
        "CATCH7": {"pos": [1.2, 0.02, 1.8], "look": [-0.02, 0.05, 1.37], "lens": 25, "focus": "patrick_head", "fstop": 5.0},
        "PAT_FR7": {"pos": [-0.22, -0.45, 1.62], "look": [-0.06, 0.62, 1.47], "lens": 29, "focus": "patrick_head", "fstop": 2.8},
        "SCREEN7B": {"pos": [-0.73, 0.57, 1.42], "look": [-0.98, 0.1, 1.25], "lens": 45, "focus": "register_screen", "fstop": 2.8},
        "PAT_ECU7": {"pos": [-0.2, -0.28, 1.64], "look": [0.03, 0.62, 1.46], "lens": 31, "focus": "patrick_head", "fstop": 2.6},
        "PUSH7": {"pos": [-0.62, -0.78, 1.84], "look": [0.2, 0.18, 1.4], "lens": 26, "focus": "patrick_head", "fstop": 4.0},
        "END7": {"pos": [1.75, 0.05, 1.8], "look": [0.0, -0.01, 1.7], "lens": 23, "focus": "patrick_head", "fstop": 5.6},
    },
}

# ------------------------------------------------------------------ shots
# every shot is held for at least 2 s; in the quick exchanges the next voice starts a little before the cut to its speaker
shots = [
    [0.0, "OPEN7", {"push": 0.06}],
    ["M1.t0-0.1", "SCREEN", {"push": 0.06}],
    ["M1.t1+0.06", "PAT_CU7", {"push": 0.04}],
    ["L04.start-0.18", "BEAR_CU7", {"push": 0.04}],
    ["L05.start+0.63", "SCAN7", {"push": 0.05}],
    ["L06.start-0.42", "WATER7", {"push": 0.06}],
    ["L07.start-0.3", "DARK7", {"push": 0.05}],
    ["L08.start", "BEAR_CU7", {"push": 0.05}],
    ["M2.t0-0.06", "SCREEN", {"push": 0.06}],
    ["M2.t1+0.08", "PAT_MS7", {"push": 0.05}],
    ["L09.end-0.2", "CATCH7", {"push": 0.05}],
    ["L11.start-0.2", "PAT_FR7", {"push": 0.04}],
    ["M3.t0-0.06", "SCREEN", {"push": 0.06}],
    ["M4.t0-0.1", "SCREEN7B", {"push": 0.05}],
    ["M4.t1+0.06", "PAT_ECU7", {"push": 0.04}],
    ["L13.start+0.42", "PUSH7", {"push": 0.04}],
    ["L14.start+0.3", "END7", {"push": 0.03}],
]
shots_doc = {"_doc": "[start, camera preset (series/set_forest_bar.json + episodes/ep07_electric_bill/props.json), options]. "
                     "Times may be line/manager anchors. Same grammar as EP01-EP06.", "shots": shots}

# ------------------------------------------------------------------ acting
# body states: (lean, reach, head pitch). DIVE puts the bill tip ~12 cm under the surface with the closed eyes just above the rim;
# HOVER holds the tip a finger above the water so he can speak; UP is his normal stance
DIVE, HOVER, UP = (32, 0.10, -24), (26, 0.04, -14), (3, 0.0, 0)
pat = {"root": [[0, PAT0], ["L09.end+1.2", PAT0], ["L09.end+1.9", PAT_PUT, 0.6], ["L12.end+0.3", PAT_PUT], ["L12.end+0.85", PAT_PUSH, 0.5], ["L13.end-0.1", PAT_PUSH], ["L14.start+0.2", PAT_END, 0.35]],
       "channels": {}, "hands": {"L": [], "R": []}, "blinks": []}
C = pat["channels"]
for k in ("lean", "reach", "head", "lid", "squeeze", "sway"):
    C[k] = []


def body(tm, state, dur, yaw=0.0, roll=0.0):
    ln_, rc, hp = state
    C["lean"].append([tm, ln_, dur])
    C["reach"].append([tm, rc, dur])
    C["head"].append([tm, [hp, yaw, roll], dur])


def eyes(tm, shut, dur=0.18, lid=0.12):
    C["lid"].append([tm, 1.0 if shut else lid, dur])
    C["squeeze"].append([tm, 1.0 if shut else 0.0, dur])


def sweep(t0, t1, state, amp=13, per=0.62, sway=4, sign=1):
    """side-to-side scan of the bill while the body holds `state`"""
    tt, s = t0, sign
    while tt < t1 - 0.05:
        C["head"].append([round(tt, 2), [state[2], amp * s, 0], round(per * 0.98, 2)])
        C["sway"].append([round(tt, 2), sway * -s, round(per * 0.98, 2)])
        tt += per
        s = -s
    return round(tt - per, 2)


# --- cold open: already scanning at frame 0
body(0, DIVE, 0.0, 6)
eyes(0, True, 0.0)
sweep(0.35, ENDS["L01"] - 0.1, DIVE)
body(round(AT["L02"] - 0.02, 2), HOVER, 0.32, 8)
C["sway"].append([round(AT["L02"], 2), 0, 0.3])
body(round(ENDS["L02"] + 0.15, 2), HOVER, 0.3, 4)
# --- M1 (off screen): straightens up, eyes still shut; they open as he explains
body("M1.t0+1.4", UP, 0.7, 14)
C["head"].append(["L03.start", [2, 10, 0], 0.3])
eyes("L03.start+0.55", True, 0.1)
eyes("L03.start+0.95", False, 0.3, 0.2)
C["head"].append(["L03.end", [5, 14, 2], 0.4])
# --- biology: eyes shut again, the bill sweeps low over the water while he talks
eyes("L05.start+0.25", True, 0.25)
body("L05.start+0.55", HOVER, 0.6)
sweep(AT["L05"] + 1.1, AT["L07"] + 0.1, HOVER, 15, 0.66, 4)
C["head"].append(["L07.start+0.5", [HOVER[2] + 4, 8, 0], 0.4])
C["sway"].append(["L07.start+0.5", 0, 0.4])
body("L07.end+0.35", DIVE, 0.4)
sweep(ENDS["L07"] + 0.95, AT["M2"] + 1.4, DIVE)
# --- M2 (off screen): surfaces, eyes open, to deny it
body("M2.t0+2.2", UP, 0.6, 0)
C["sway"].append(["M2.t0+2.2", 0, 0.4])
eyes("M2.t0+2.45", False, 0.25, 0.22)
C["head"] += [["L09.start", [4, 6, 0], 0.3], ["L09.start+0.7", [3, -9, 0], 0.32], ["L09.start+1.25", [4, 9, 0], 0.36], ["L09.start+1.75", [5, 2, 0], 0.3]]
# --- the catch: one plunge, straight to it
NIP = round(ENDS["L09"] + 0.2, 2)
eyes(round(NIP - 0.28, 2), True, 0.14)
body(round(NIP, 2), DIVE, 0.36, 0)
body(round(NIP + 0.1, 2), DIVE, 0.1, 0)
UP_T = round(NIP + 0.52, 2)
body(UP_T, (8, 0.0, 2), 0.42, 0)
eyes(round(UP_T + 0.12, 2), False, 0.2, 0.25)
C["head"] += [[round(UP_T + 0.4, 2), [2, 18, 0], 0.3], [round(UP_T + 1.1, 2), [-10, 26, 0], 0.4], ["L10.end-0.2", [-4, 20, 0], 0.35], ["L11.start", [4, 8, 0], 0.3],
              ["L11.end", [5, 4, 3], 0.4], ["M3.t0+0.2", [-4, -30, 0], 0.4], ["M4.t0+1.6", [-4, -30, 0]], ["M4.t0+2.0", [4, 6, 0], 0.35],
              ["L12.start+0.2", [7, 4, 0], 0.4], ["L12.end+0.8", [-8, 8, 0], 0.35], ["L13.start+0.9", [2, 10, 0], 0.3], ["L13.end", [4, 6, 0], 0.3],
              ["L14.start+0.2", [4, 44, 0], 0.35], ["L14.end+0.3", [5, 46, 2], 0.5]]
C["lean"] += [["L10.end+0.1", 3, 0.3], ["L12.end+0.4", 3], ["L12.end+0.85", 26, 0.42], ["L13.end-0.05", 26], ["L13.end+0.35", 4, 0.38]]
C["lean"] += [[round(UP_T + 0.75, 2), 8], [round(UP_T + 1.3, 2), 24, 0.5], [round(UP_T + 1.65, 2), 24], [round(UP_T + 2.0, 2), 6, 0.35]]
C["look"] = [[0, [0, 0]], ["L03.start+0.9", [0.2, 0.1], 0.3], ["M2.t0+2.4", [0, 0.1], 0.2], [round(UP_T + 0.4, 2), [0.3, -0.4], 0.3], ["L11.start", [0.2, 0.1], 0.3],
             ["M3.t0+0.2", [-0.5, -0.2], 0.25], ["M4.t0+2.0", [0, 0.05], 0.3], ["L12.end+0.7", [0.2, -0.6], 0.3], ["L13.start+0.8", [0, 0.1], 0.3],
             ["L14.start+0.2", [0.35, 0.05], 0.3]]
C["mouth_open"] = [[0, 0], [round(NIP - 0.06, 2), 0.95, 0.16], [round(NIP + 0.06, 2), 0.42, 0.08], [round(UP_T + 0.62, 2), 0.42], [round(UP_T + 0.72, 2), 0.7, 0.1],
                   [round(UP_T + 0.95, 2), 0.0, 0.18]]
C["worry"] = [[0, 0.2], ["M1.t0", 0.3], ["L03.start", 0.35, 0.3], ["M2.t0+2.2", 0.7, 0.3], ["L10.start", 0.2, 0.3], ["L10.end", 0.6, 0.3], ["M3.t0+0.2", 0.5, 0.3],
              ["L12.start", 0.85, 0.3], ["L13.start", 0.45, 0.4], ["L14.start", 0.6, 0.4]]
C["brow"] = [[0, 0.1], ["L03.start+0.9", 0.6, 0.25], ["L05.start", 0.2, 0.3], ["M2.t0+2.3", 0.8, 0.2], [NIP, 0.1, 0.2], ["L10.end", 0.7, 0.2], ["L11.end", 0.4, 0.3],
             ["L12.start", 0.5, 0.3], ["L13.start", 0.5, 0.3]]
C["smile"] = [[0, 0.15], ["M2.t0", 0.0, 0.3], [round(UP_T + 0.4, 2), 0.35, 0.3], ["L10.end-0.4", 0.05, 0.3], ["L13.start", 0.1, 0.3]]
C["bowtie_tilt"] = [[0, 11]]
C["swallow"] = [[0, 0]]
C["lid"] += [["L11.start", 0.2, 0.2], ["L12.start", 0.38, 0.3], ["L13.start", 0.22, 0.3], ["L14.start+0.2", 0.26, 0.3]]
C["tail_wag"] = [[0, 0]]
# paws: flat on the bar behind the sink while he leans over it
RR, RL = {"world": [-0.48, 0.32, 1.118], "rot": [0, 0, 186]}, {"world": [0.23, 0.33, 1.118], "rot": [0, 0, 174]}
PR, PL = pat["hands"]["R"], pat["hands"]["L"]
PR += [[0, RR]]
PL += [[0, RL]]
PR += [["L09.start+0.05", RR], ["L09.start+0.35", {"body": [0.28, 0.3, 0.4]}, 0.3], ["L09.end-0.45", {"body": [0.28, 0.3, 0.4]}], ["L09.end-0.1", RR, 0.3]]
PL += [["L09.start+0.05", RL], ["L09.start+0.35", {"body": [-0.28, 0.3, 0.4]}, 0.3], ["L09.end-0.45", {"body": [-0.28, 0.3, 0.4]}], ["L09.end-0.1", RL, 0.3]]
# he takes the shrimp out of his bill and puts it on the plate
TAKE = round(UP_T + 0.62, 2)
PUT = round(TAKE + 0.85, 2)
SH1 = [PLATE0[0] + ON[0], PLATE0[1] + ON[1], PLATE0[2] + ON[2]]
PL += [[round(UP_T + 0.15, 2), RL], [TAKE, "prop:shrimp", 0.42], [round(TAKE + 0.08, 2), "prop:shrimp"],
       [PUT, {"carry": "shrimp", "pos": SH1, "rot": [0, 0, 40]}, 0.7], [round(PUT + 0.1, 2), "prop:shrimp"], [round(PUT + 0.55, 2), RL, 0.4]]
# he slides the plate over
PUSH = round(ENDS["L12"] + 0.8, 2)
PL += [[round(PUSH - 0.4, 2), RL], [PUSH, "prop:shrimp_plate", 0.36], [round(PUSH + 0.35, 2), "prop:shrimp_plate"],
       [round(PUSH + 1.02, 2), {"carry": "shrimp_plate", "pos": PLATE1, "rot": [0, 0, 0]}, 0.65], [round(PUSH + 1.12, 2), "prop:shrimp_plate"],
       [round(PUSH + 1.55, 2), {"body": [-0.25, 0.27, 0.185]}, 0.4]]
PR += [["L13.end-0.1", RR], ["L14.start+0.2", {"world": [-0.03, 0.335, 1.118], "rot": [0, 0, 262]}, 0.35]]

# --- the shrimp: leaps in the cold open, swims, is caught, rides on the plate, and escapes again under the end title
OX, OY = CX + 0.16, CY + 0.02    # the swim keys below were laid out around (-0.16, -0.02)
A_, B_, C_, D_ = [[x + OX, y + OY, WZ - 0.02] for x, y in ((-0.12, -0.11), (0.03, -0.1), (-0.34, -0.1), (0.0, 0.06))]
E_ = [OX, OY - 0.05, WZ - 0.02]
BT = [-0.14, 0.02]               # where the bill tip meets the water at the catch
ESC = round(END_T0 + 0.75, 2)
P1S = [PLATE1[0] + ON[0], PLATE1[1] + ON[1], PLATE1[2] + ON[2]]
HOPS = [[-0.24, 0.62, A_, B_, 0.24, -100, 1], [1.12, 0.56, B_, C_, 0.2, 90, 1], [2.55, 0.52, C_, D_, 0.18, -110, 1],
        [ESC, 0.6, P1S, E_, 0.26, 80, 2]]
sw = lambda x, y, yaw, z=SWIM: {"pos": [x + OX, y + OY, z], "yaw": yaw, "rot": [0, 0, 0]}  # noqa: E731
SHR = [[0, sw(0.03, -0.1, -60)], [0.38, sw(0.03, -0.1, -60), 0.0], [1.12, sw(0.02, -0.1, 60), 0.5], [1.68, sw(-0.34, -0.1, 60), 0.0], [2.5, sw(-0.33, -0.1, -60), 0.5],
       [3.07, sw(0.0, 0.06, -100), 0.0], ["L05.start+0.5", sw(0.02, -0.06, 60), 1.0], ["L06.start-0.1", sw(0.0, -0.1, 80), 0.6], ["L06.start+0.55", sw(-0.14, -0.12, 95), 0.4],
       ["L06.start+1.0", sw(-0.13, -0.11, 60), 0.4], ["L06.start+1.45", sw(-0.26, -0.09, 80), 0.35], ["L08.start", sw(-0.3, 0.0, -20), 1.0],
       [round(NIP - 0.5, 2), {"pos": [BT[0], BT[1] - 0.03, SWIM], "yaw": -80, "rot": [0, 0, 0]}, 1.0], [round(NIP + 0.02, 2), {"pos": [BT[0], BT[1], 1.14], "yaw": -90, "rot": [0, 0, 0]}, 0.4],
       [round(ESC + 0.6, 2), sw(0.0, -0.05, 80), 0.0], [DUR, sw(-0.2, -0.05, 90), 1.0]]
SPL = [[-0.26, A_[:2], 1.0], [0.36, B_[:2], 1.0], [1.12, B_[:2], 0.8], [1.67, C_[:2], 0.9], [2.55, C_[:2], 0.7], [3.05, D_[:2], 0.8],
       [round(NIP - 0.1, 2), BT, 1.1], [round(NIP + 0.22, 2), BT, 0.8], [round(ESC + 0.58, 2), E_[:2], 1.3]]
wig = []
for i in range(9):      # wriggles across the bill
    wig.append([round(NIP + 0.25 + i * 0.09, 2), {"pos": [0, 0, 0], "rot": [0, 0, 16 * (-1) ** i]}, 0.08])
wig.append([round(TAKE + 0.1, 2), {"pos": [0, 0, 0], "rot": [0, 0, 0]}, 0.1])
FLICKS = [round(PUT + 0.7, 2), round(AT["L11"] + 0.8, 2), round(PUSH + 1.7, 2), round(ESC - 0.35, 2)]
for f_ in FLICKS:
    wig += [[f_, {"pos": [0, 0, 0], "rot": [0, 0, 0]}, 0.05], [round(f_ + 0.07, 2), {"pos": [0, 0, 0.022], "rot": [24, 0, 22]}, 0.07],
            [round(f_ + 0.16, 2), {"pos": [0, 0, 0], "rot": [0, 0, 0]}, 0.08], [round(f_ + 0.23, 2), {"pos": [0, 0, 0.014], "rot": [-14, 0, -18]}, 0.07],
            [round(f_ + 0.32, 2), {"pos": [0, 0, 0], "rot": [0, 0, 0]}, 0.08]]
props_ev = {
    "shrimp": [[NIP, "grab", "patrick.head", {"grip": "shrimp@bill", "snap": 0.05}], [TAKE, "grab", "patrick.L", {"snap": 0.1}],
               [round(PUT + 0.05, 2), "grab", "prop:shrimp_plate", {}], [ESC, "release", {"place": {"pos": P1S, "yaw": 40}, "dur": 0.02}]],
    "shrimp_plate": [[round(PUSH + 0.03, 2), "grab", "patrick.L", {"snap": 0.05}], [round(PUSH + 1.08, 2), "release", {"place": {"pos": PLATE1, "yaw": 0}, "dur": 0.06}]],
}

bear = {"channels": {}, "hands": {"L": [], "R": []}, "taps": [], "blinks": [[3.4, 0.5], ["L04.end+0.2", 0.4], ["L08.end+0.05", 0.4], ["M3.t0", 0.5]]}
B = bear["channels"]
B["head"] = [[0, [-26, 22, 0]], [0.45, [-24, 8, 0], 0.4], [1.1, [-24, 6, 0], 0.4], [1.7, [-26, 26, 0], 0.4], ["L02.end", [-20, 20, 0], 0.5], ["M1.t0+0.3", [-14, 30, 0], 0.4],
             ["L03.start", [-12, 16, 0], 0.4], ["L04.start-0.1", [-8, 14, 4], 0.3], ["L05.start+0.3", [-14, 16, 0], 0.4], ["L06.start", [-20, 18, 0], 0.4],
             ["L08.start", [-10, 12, 3], 0.4], ["L08.end", [-6, 12, 0], 0.4], ["L09.start", [-12, 18, 0], 0.4], [NIP, [-22, 20, 0], 0.3], [UP_T, [-8, 18, 0], 0.35],
             ["L10.start+1.3", [-14, 12, 0], 0.4], ["L11.start", [-10, 16, 0], 0.4], ["L13.start", [-18, 4, 0], 0.4], ["L14.start", [-22, 2, 0], 0.4],
             [round(END_T0 + 0.1, 2), [-12, 14, 0], 0.4], [round(ESC + 0.05, 2), [-20, 2, 0], 0.25], [round(ESC + 0.6, 2), [-22, 20, 0], 0.4]]
B["look"] = [[0, [0, -0.4]], ["M1.t0", [0, 0], 0.3], [NIP, [0, -0.3], 0.2], ["L11.start", [0, 0], 0.3]]
B["lid"] = [[0, 0.12], ["M1.t0", 0.3, 0.4], ["L08.start", 0.4, 0.3], [NIP, 0.12, 0.2], ["L10.end", 0.35, 0.4], [ESC, 0.05, 0.15]]
B["brow"] = [[0, 0.8], ["M1.t0", 0.3, 0.4], ["L04.start", 0.7, 0.2], ["L05.start", 0.3, 0.4], ["L08.start", 0.55, 0.2], [NIP, 0.8, 0.2], ["L10.end", 0.3, 0.4], [ESC, 0.95, 0.15]]
B["frown"] = [[0, 0.5], ["M1.t0", 0.3, 0.3], ["L08.start", 0.1, 0.3], [ESC, 0.4, 0.2]]
B["lean"] = [[0, 18], ["M1.t0+0.5", 5, 0.5], [round(NIP - 0.2, 2), 5], [NIP, 12, 0.4], ["L11.start", 5, 0.5], ["L13.end", 8, 0.5]]
B["mouth_open"] = [[0, 0]]
FL, FR = {"world": [0.12, -0.34, 1.14], "rot": [0, 0, 8]}, {"world": [0.62, -0.28, 1.14], "rot": [0, 0, 14]}
BL, BR = bear["hands"]["L"], bear["hands"]["R"]
BL += [[0, FL]]
# he has had the spoon in his breast pocket the whole time
SP_T = round(AT["L13"] + 1.35, 2)
SP_UP = {"carry": "spoon", "pos": [0.3, -0.12, 1.8], "rot": [80, 0, 75]}
BR += [[0, FR], [round(SP_T - 0.6, 2), FR], [SP_T, "prop:spoon", 0.55], [round(SP_T + 0.1, 2), "prop:spoon"], [round(SP_T + 0.95, 2), SP_UP, 0.75]]
props_ev["spoon"] = [[round(SP_T + 0.03, 2), "grab", "bear.R", {"snap": 0.1}]]
pat["blinks"] = [["L09.start+1.0", 0.18], ["L11.start+0.9", 0.25], ["L12.end-0.2", 0.35], ["L14.end+0.6", 0.45]]


def order(d):
    """keys were added per beat; anchors resolve in timeline.py, so sort on the resolved time here"""
    import re as _re

    def tm(x):
        if isinstance(x, (int, float)):
            return float(x)
        g = _re.match(r"^([A-Z]\d+)\.(start|end|t0|t1)\s*(?:([+-])\s*([\d.]+))?$", x)
        base = {"start": AT, "t0": AT, "end": ENDS, "t1": {m["id"]: m["t"][1] for m in MANAGER}}[g.group(2)][g.group(1)]
        return base + float(g.group(4) or 0) * (-1 if g.group(3) == "-" else 1)
    for k in d:
        d[k].sort(key=lambda q: tm(q[0]))


for D_ct in (C, B, pat["hands"], bear["hands"]):
    order(D_ct)

DIM = {k: [[0, 1.0], ["L07.start+0.1", 1.0], ["L07.start+0.45", v, 0.3], ["L08.start-0.01", v], ["L08.start", 1.0, 0.0]] for k, v in
       (("pendant0", 0.06), ("pendant1", 0.06), ("pendant2", 0.06), ("pendant_glow0", 0.1), ("pendant_glow2", 0.1), ("key_warm", 0.12),
        ("shelf_led_light0", 0.15), ("shelf_led_light1", 0.15), ("shelf_led_light2", 0.15), ("fill_front", 0.15), ("window_front_light", 0.35))}

acting = {"_doc": "Performance for EP07. Same vocabulary as EP01-EP06 (see src/blender/perform.py). New here: 'hop' (the shrimp's leaps) and "
                  "'splash' (drops from the bar sink).",
          "patrick": pat, "bear": bear, "guests": {}, "props": props_ev, "paths": {},
          "ripples": [[0.0, round(AT["L02"] - 0.2, 2), "bill", 0.34, 0.9], [0.38, 1.0, B_[:2], 0.25, 1.0], [1.68, 2.3, C_[:2], 0.25, 1.0],
                      ["L05.start+1.2", "L07.start", "prop:shrimp", 0.42, 0.8], ["L07.end+0.3", "M2.t0+1.6", "bill", 0.4, 0.8],
                      [round(NIP - 0.05, 2), round(NIP + 1.0, 2), "bill", 0.22, 1.0], [round(ESC + 0.6, 2), DUR, E_[:2], 0.3, 1.0]],
          "props_pose": {
              "menu": [[0, {"pos": [-1.85, 0.05, 1.089], "rot": [0, 0, 12], "close": 1.0}]], "fridge_door": [[0, 0]], "dimmer": [[0, 0]],
              "screen": [[0, "idle"]] + [[f"{m['id']}.t0", m["screen"], 0.0] for m in MANAGER],
              "buzz": [[f"{m['id']}.t0", 0.55] for m in MANAGER],
              "move": {"shrimp": SHR, "shrimp_plate": [[0, {"pos": PLATE0, "yaw": 0}]]},
              "hop": {"shrimp": HOPS},
              "splash": SPL,
              "attach_anim": {"shrimp": [[0, {"pos": [0, 0, 0], "rot": [0, 0, 0]}]] + sorted(wig, key=lambda q: q[0])},
          },
          "lights": DIM, "uv": [[0, 0]]}

sound = {
    "_doc": "Sound design for EP07. Same mixer as EP04-EP06 without the sleigh bells (auto-ducking under every line), plus water. "
            "cues: [t, sfx, gain dB, pan].",
    "music": {"db": -27.0, "key": "F", "bpm": 72, "bells": False},
    "auto_duck": {"music_db": -7.0, "ambience_db": -4.0},
    "ambience": {"room_db": -46.0, "murmur_db": -44.0, "clink_db": -42.0, "fridge_hum_db": -50.0, "fridge_open_boost_db": 0.0},
    "shimmer": [1e9, 1e9],
    "duck": [[DUR - 2.6, DUR, -3.0, -2.0]],
    "silences": [],
    "bubbles": [[0.1, round(AT["L02"] - 0.3, 2), 0.35, -30], [round(ENDS["L07"] + 0.4, 2), round(AT["M2"] + 1.4, 2), 0.4, -32]],
    "cues": [
        *[[max(0.0, s[0]), "splash", -23 if s[0] < 0.2 else -25, round(s[1][0] * 0.6, 2)] for s in SPL],
        [round(AT["L02"] - 0.3, 2), "water_out", -29, -0.1], ["L03.start-0.15", "drip", -34, -0.1], ["L03.end+0.05", "drip", -35, -0.1],
        ["L05.start+0.9", "drip", -36, 0.0], ["L06.start+0.55", "drip", -33, 0.0], ["L06.start+1.45", "drip", -33, 0.0],
        ["L07.start+0.12", "dimmer_click", -36, 0.1], [round(ENDS["L07"] + 0.3, 2), "water_in", -29, -0.1], ["M2.t0+2.0", "water_out", -31, -0.1],
        [round(NIP + 0.42, 2), "water_out", -28, -0.05],
        *[[f"{m['id']}.t0", "buzz", -24, -0.35] for m in MANAGER],
        *[[f"{m['id']}.t0+0.12", "notify", -27, -0.35] for m in MANAGER],
        [PUT, "plate_set", -29, 0.1], *[[f_, "flick", -30, 0.12] for f_ in FLICKS],
        [round(PUSH + 0.4, 2), "plate_slide", -29, 0.1], [round(PUSH + 1.05, 2), "plate_set", -29, 0.15],
        [round(SP_T + 0.05, 2), "spoon_pick", -28, 0.2], [round(SP_T + 0.2, 2), "jacket_rustle", -36, 0.2],
    ],
}

KEY = sorted({0.0, 0.5, 1.5} | {round(AT[k] + 0.6, 1) for k in AT} | {NIP, UP_T, PUT, round(END_T0 + 1.0, 1), round(DUR - 0.2, 1)})
script["verify"]["keymoments"] = KEY


SHOT_NOTE = [
    "跨吧台廣角：開場大字；派崔克閉眼把嘴喙伸進水槽掃動，蝦子躍出水面，黑熊先生盯著水槽",
    "收銀機螢幕：OPEN YOUR EYES.",
    "派崔克特寫：說到一半才睜開眼睛",
    "黑熊先生特寫：Then how—（胸前口袋插著湯匙）",
    "派崔克閉眼、嘴喙貼近水面左右掃動＋右上方 2D 線稿",
    "水槽近景＋線稿：蝦子在水裡游動",
    "燈光變暗：Even in the dark.",
    "黑熊先生特寫：Like a metal detector.",
    "收銀機螢幕：LOST AND FOUND DEPARTMENT.",
    "派崔克中景：否認，SECURITY 名牌",
    "雙人側面：一次就用嘴喙夾起蝦子，放回盤子；黑熊先生要他找湯匙",
    "派崔克：It has no heartbeat.",
    "收銀機螢幕：THE SPOON IS NOT LOST.",
    "收銀機螢幕近景：IT IS RETIRED.",
    "派崔克特寫：Unlike me.",
    "派崔克把蝦盤推給黑熊先生：I am not Wi-Fi.",
    "雙人：派崔克看鏡頭；黑熊先生從口袋拿出湯匙，蝦子又跳回水槽；片尾標題",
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
    ev.append((o["t"][0], f"- **{o['t'][0]:.2f}** 2D 線稿（至 {o['t'][1]:.2f}）：嘴喙剖面與活蝦，標註 ELECTRORECEPTORS／LIVE PREY，"
                          f"「{o['l1']}」「{o['l2']}」「{o['l3']}」"))
    et = script["end_title"]
    ev.append((et["t"][0], f"- **{et['t'][0]:.2f}** 片尾標題（至 {et['t'][1]:.1f}）：" + " / ".join(x["text"] for x in script["end_lines"])))
    ev.sort(key=lambda e: e[0])
    out = ["# EP.07《他的嘴喙能在黑暗中找到晚餐｜His Bill Finds Dinner in the Dark》劇本", "",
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
