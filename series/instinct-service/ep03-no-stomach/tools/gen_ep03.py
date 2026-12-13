"""Writes episodes/ep03_no_stomach/{script,props,shots,acting,sound}.json. Run from the episode folder root."""
import json
import sys

ED = "episodes/ep03_no_stomach/"


def dump(name, d):
    with open(ED + name, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ script
LINES = [
    ("L01", "B1", "bear", 0.8, "Taste it first.", "你先試吃。", None),
    ("L02", "B1", "patrick", 2.75, "Me?", "我？", None),
    ("L03", "B1", "bear", 4.0, "The chef says this dish requires courage.", "主廚說，這道菜需要勇氣。", None),
    ("L04", "B1", "patrick", 7.15, "Then I am the wrong choice.", "那你選錯人了。", None),
    ("L05", "B2", "patrick", 10.0, "Sir. I do not have a proper stomach.", "先生，我沒有真正的胃。", 0.45),
    ("L06", "B2", "bear", 13.95, "And?", "然後呢？", None),
    ("L07", "B2", "patrick", 14.85, "I am not built for tasting.", "我天生不適合試吃。", None),
    ("L08", "B3", "patrick", 20.45, "That is not how it works.", "事情不是這樣運作的。", None),
    ("L09", "B4", "bear", 25.55, "Congratulations on the promotion.", "恭喜升職。", None),
    ("L10", "B4", "patrick", 28.7, "I am just the bartender.", "我只是調酒師。", None),
    ("L11", "B5", "patrick", 33.0, "Dish one. Acceptable.", "第一道。可以接受。", 0.4),
    ("L12", "B5", "patrick", 37.7, "Dish two. Still acceptable.", "第二道。還能接受。", 0.4),
    ("L13", "B5", "patrick", 43.6, "Dish three. I regret everything.", "第三道。我後悔一切。", 0.5),
    ("L14", "B6", "patrick", 51.2, "I have no stomach. But I do have limits.", "我沒有胃。但我有極限。", 0.5),
]
DUR = 57.5
lines = []
for i, b, w, t, en, zh, sp in LINES:
    d = dict(id=i, beat=b, who=w, at=t, en=en, zh=zh)
    if sp:
        d["sentence_pause"] = sp
    lines.append(d)

# taste starts (spoon pick-up) and the cuts that swap the dish in front of Patrick
T1, T2, T3 = 30.95, 35.85, 40.95
CUT2, CUT3, CUT_END = 35.75, 40.85, 49.6
S_SPOT = [-0.17, 0.25, 1.08]          # where Patrick tastes
SPOON_REST = [-0.385, 0.15, 1.08]     # spoon lies here (yaw 180: handle toward Patrick)
BOWL0 = [0.3, -0.1, 1.08]             # soup in front of Mr. Bear
BOWL1 = [0.06, 0.05, 1.08]            # where Mr. Bear slides it
TRAY0, TRAY1 = [2.0, 0.05, 1.08], [0.78, 0.05, 1.08]
STACK = [0.15, 0.235, 1.08]

script = {
    "episode": 3,
    "title": {"en": "The Taster With No Stomach", "zh": "沒有胃的試吃員"},
    "duration_s": DUR,
    "trait": {
        "subject": "platypus",
        "facts": ["Platypuses have no true stomach: the oesophagus leads almost directly into the intestine, and the genes for gastric "
                  "digestion were lost (Ordoñez et al. 2008, Loss of genes implicated in gastric function during platypus evolution, Genome Biology 9:R81, doi:10.1186/gb-2008-9-5-r81; Australian Museum, "
                  "https://australian.museum/learn/animals/mammals/platypus/)."],
        "rules": [
            "No stomach does not mean no fullness or no limit: the manager's logic is wrong and Patrick says so.",
            "Patrick tastes a spoonful per dish; his belly never changes size.",
            "The diagram is a viewer-facing 2D line drawing: no organs are shown in the scene.",
            "Only two speaking characters; the manager is text on the register screen only.",
            "No other trivia this episode (no electroreception, no spur, no fluorescence).",
        ],
    },
    "beats": [{"id": "B1", "t": [0, 9.7], "name": "Taste it first"}, {"id": "B2", "t": [9.7, 17.4], "name": "Biology"},
              {"id": "B3", "t": [17.4, 23.0], "name": "Management logic"}, {"id": "B4", "t": [23.0, 31.2], "name": "Promotion"},
              {"id": "B5", "t": [31.2, 47.5], "name": "Tasting"}, {"id": "B6", "t": [47.5, DUR], "name": "Limits"}],
    "lines": lines,
    "screens": [
        {"id": "idle", "kind": "idle", "en": "BAR · SEAT 2\nORDER OPEN", "item": "1 ×  Chef's soup", "zh": ""},
        {"id": "full", "kind": "message", "en": "NO STOMACH?\nTHEN YOU CANNOT GET FULL.", "zh": "沒有胃？那你就不會飽。"},
        {"id": "taster", "kind": "message", "en": "EFFECTIVE TODAY:\nYOU ARE OUR FULL-TIME TASTER.", "zh": "即日起：你是我們的專職試吃員。"},
        {"id": "menu", "kind": "message", "en": "EXCELLENT WORK.\nTOMORROW, YOU TASTE THE NEW MENU.", "zh": "做得很好。明天試吃新菜單。"},
    ],
    "cards": [{"id": "C1", "t": [53.0, 56.2], "en": "Platypuses have no true stomach.",
               "zh": "鴨嘴獸沒有真正的胃：食道直接通往腸道。"}],
    "overlays": [{"id": "gut", "kind": "gut_diagram", "t": [10.6, 17.2], "box": [590, 330, 450, 860],
                  "zh": "食物直接進入腸道"}],
    "end_title": {"t": [56.3, DUR]},
    "clock": "22:14",
    "verify": {"keymoments": [1.2, 3.0, 5.5, 8.0, 11.5, 14.1, 16.0, 19.0, 21.5, 23.8, 25.0, 26.8, 29.5, 31.9, 32.5, 34.5,
                              36.8, 38.5, 41.8, 42.6, 44.0, 46.0, 48.0, 50.2, 52.5, 55.0, 57.2]},
}

# ------------------------------------------------------------------ props
dishes = [{"name": "dessert", "kind": "dessert"}, {"name": "sauce", "kind": "sauce"},
          {"name": "d2", "kind": "dome", "food": "orange"}, {"name": "d3", "kind": "cube", "food": "pale"},
          {"name": "d4", "kind": "roll", "food": "purple"}, {"name": "d5", "kind": "dome", "food": "olive"},
          {"name": "d6", "kind": "cube", "food": "cake"}, {"name": "d7", "kind": "dome", "food": "cream"}]
tray_x = [-0.38, -0.27, -0.16, -0.05, 0.06, 0.17, 0.28, 0.39]
attach = {d["name"]: {"parent": "prop:tray", "pos": [x, 0.0, 0.02], "rot": [0, 0, 0]} for d, x in zip(dishes, tray_x)}
props = {
    "_doc": "EP03 additions layered over series/set_forest_bar.json by src/blender/main.py. World metres, Z up, bar top z = 1.08. "
            "Mr. Bear's soup starts in front of him and is slid to mid-bar; Patrick pulls it to his tasting spot "
            f"{S_SPOT[:2]}. The tasting tray slides in along the bar from +X and stops beside Mr. Bear's right hand; its dishes ride on it "
            "(attach) until a cut moves one to the tasting spot. The plate stack grows on Patrick's left.",
    "extras": {
        "tasting": {"bowl": {}, "spoon": {}, "tray": {"size": [0.95, 0.19], "dishes": dishes},
                    "stack": {"n": 16, "r": 0.068, "pos": STACK, "pitch": 0.0135}},
        "attach": attach,
    },
    "props": {"glass": {"pos": [-1.3, 0.12, 1.08], "yaw": 0},
              "bowl": {"pos": BOWL0, "yaw": 0}, "spoon": {"pos": SPOON_REST, "yaw": 180}},
    "grips": {
        "bowl": {"pos": [0.0, -0.105, 0.03], "rot": [0, 0, 0]},          # pushed from the customer side
        "bowl@pull": {"pos": [0.0, 0.105, 0.03], "rot": [0, 0, 180]},    # pulled from the bartender side
        "spoon": {"pos": [0.0, -0.125, 0.016], "rot": [0, 0, 0]},
    },
    "cameras": {
        "OPEN3": {"pos": [2.0, -0.6, 1.75], "look": [0.0, 0.25, 1.3], "lens": 26, "focus": [0.1, 0.1, 1.35], "fstop": 5.6},
        "BIO": {"pos": [-0.95, -0.75, 1.62], "look": [0.14, 0.48, 1.42], "lens": 30, "focus": "patrick_head", "fstop": 3.2},
        "TASTE": {"pos": [0.05, -0.2, 1.5], "look": [-0.22, 0.45, 1.42], "lens": 34, "focus": "patrick_head", "fstop": 3.2},
        "TASTE2": {"pos": [0.12, -0.12, 1.6], "look": [-0.2, 0.5, 1.45], "lens": 32, "focus": "patrick_head", "fstop": 3.2},
        "TASTE3": {"pos": [-0.25, -0.45, 1.58], "look": [-0.2, 0.5, 1.5], "lens": 42, "focus": "patrick_head", "fstop": 2.8},
        "END3": {"pos": [-0.62, -0.85, 1.62], "look": [-0.05, 0.45, 1.4], "lens": 32, "focus": "patrick_head", "fstop": 4.0},
    },
}

# ------------------------------------------------------------------ shots
shots = [
    [0.0, "OPEN3", {"push": 0.05}],
    ["L02.start-0.35", "PAT_MS", {"push": 0.03}],
    ["L03.start-0.3", "BEAR_CU", {"push": 0.04}],
    ["L04.start-0.3", "PAT_CU", {"push": 0.03}],
    [9.7, "BIO", {"push": 0.03}],
    ["L06.start-0.3", "BEAR_CU", {"push": 0.03}],
    ["L07.start-0.25", "BIO", {"push": 0.02}],
    [17.4, "SCREEN", {"push": 0.05}],
    ["L08.start-0.45", "PAT_CU", {"push": 0.03}],
    [23.0, "SCREEN", {"push": 0.05}],
    [24.6, "OPEN3", {"push": 0.03}],
    ["L10.start-0.3", "PAT_MS", {"push": 0.03}],
    [T1 - 0.15, "TASTE", {"push": 0.04}],
    [CUT2, "TASTE2", {"push": 0.04}],
    [CUT3, "TASTE3", {"push": 0.05}],
    [47.4, "SCREEN", {"push": 0.04}],
    [CUT_END, "END3", {"push": 0.04}],
]
shots_doc = {"_doc": "[start, camera preset (series/set_forest_bar.json + episodes/ep03_no_stomach/props.json), options]. Same grammar as EP01/EP02. "
                     "Dish swaps happen exactly on the cuts into TASTE2, TASTE3 and END3.", "shots": shots}

# ------------------------------------------------------------------ acting
pat = {"root": [[0, {"pos": [-0.22, 0.64, 0.97], "yaw": 192}], [24.9, {"pos": [-0.2, 0.7, 0.97], "yaw": 194}, 0.35],
                [27.2, {"pos": [-0.2, 0.7, 0.97], "yaw": 194}], [28.0, {"pos": [-0.22, 0.64, 0.97], "yaw": 192}, 0.6]],
       "channels": {}, "hands": {"L": [[0, "rest"]], "R": [[0, "rest"]]}, "blinks": []}
C = pat["channels"]
C["head"] = [[0, [8, 0, 0]],
             [1.0, [-14, 6, 0], 0.5], [2.3, [8, 0, 0], 0.5],              # looks at the soup, back at the bear
             ["L02.start+0.05", [12, 0, 0], 0.2], ["L02.end+0.3", [8, 0, 0], 0.4],
             ["L04.start+0.1", [6, 0, 3], 0.4],
             ["L05.start+0.05", [6, -9, 0], 0.15], ["L05.start+0.25", [6, 9, 0], 0.18], ["L05.start+0.45", [6, -7, 0], 0.18],
             ["L05.start+0.65", [6, 0, 0], 0.18],                      # small head shake on "Sir."
             ["L05.start+1.2", [-6, 0, 0], 0.4], ["L05.end+0.1", [8, 0, 0], 0.4],
             ["L07.start+0.1", [5, 0, -3], 0.4], [17.6, [8, 0, 0], 0.4],
             [18.0, [-4, -24, 0], 0.5], [20.2, [-4, -24, 0]], ["L08.start", [6, 0, 0], 0.4],
             [24.0, [-4, -24, 0], 0.5], [24.7, [-6, -24, 0]], [25.05, [-8, -40, 0], 0.4],   # sees the tray arrive
             [26.0, [-18, -20, 0], 0.5], [26.9, [8, 0, 0], 0.5],                        # the dishes, then the bear
             [28.9, [-14, 6, 0], 0.5], [30.5, [-10, 4, 0], 0.5]]
C["look"] = [[0, [0, 0.1]], [1.0, [0.2, -0.6], 0.3], [2.3, [0, 0.1], 0.3], [18.0, [-0.6, -0.2], 0.3], ["L08.start", [0, 0.1], 0.3],
             [24.0, [-0.6, -0.2], 0.3], [25.05, [-0.7, -0.1], 0.25], [26.0, [-0.2, -0.6], 0.3], [26.9, [0, 0.1], 0.3],
             [28.9, [0.2, -0.6], 0.3]]
C["lean"] = [[0, 0], [28.75, 0], [29.2, 20, 0.45], [29.95, 20], [30.65, 4, 0.6]]
C["worry"] = [[0, 0.15], [1.2, 0.5, 0.3], ["L04.start", 0.35], [10.0, 0.55, 0.3], [14.2, 0.4], [18.2, 0.7, 0.4], [21.0, 0.55],
              [25.1, 0.75, 0.3], [27.0, 0.85, 0.4], [29.5, 0.6]]
C["brow"] = [[0, 0], [1.2, 0.6, 0.15], [2.4, 0.4, 0.4], ["L02.end+0.4", 0.1, 0.4], [18.2, 0.5, 0.3], [20.0, 0.2, 0.5],
             [25.1, 0.7, 0.2], [26.5, 0.3, 0.6]]
C["smile"] = [[0, 0.1], ["L04.start", 0.25, 0.3], ["L04.end", 0.05, 0.4]]
C["lid"] = [[0, 0.12], [27.0, 0.3, 0.6]]
C["swallow"] = [[0, 0]]
C["mouth_open"] = [[0, 0]]
C["bowtie_tilt"] = [[0, 11]]
pat["blinks"] = [[2.4, 0.18], [17.5, 0.2], [26.95, 0.3]]
PL, PR = pat["hands"]["L"], pat["hands"]["R"]
# biology: the left paw points at the belly while explaining
PL += [["L05.start+1.1", {"bone": "body", "off": [-0.05, 0.3, 0.27]}, 0.45], ["L05.end+0.2", {"bone": "body", "off": [-0.05, 0.3, 0.27]}],
       ["L05.end+0.6", "rest", 0.45],
       ["L07.start+0.15", {"bone": "body", "off": [-0.04, 0.29, 0.31]}, 0.4], ["L07.end+0.2", {"bone": "body", "off": [-0.04, 0.29, 0.31]}],
       ["L07.end+0.6", "rest", 0.45]]
# L10: pulls the soup over to his side
PL += [[29.55, "prop:bowl@pull", 0.4], [29.6, "prop:bowl@pull"], [29.78, {"carry": "bowl", "pos": [BOWL1[0], BOWL1[1], 1.08], "rot": [0, 0, 0]}, 0.1],
       [30.55, {"carry": "bowl", "pos": S_SPOT, "rot": [0, 0, 0]}, 0.75], [30.62, "prop:bowl@pull", 0.05], [31.1, "rest", 0.45]]
props_ev = {"bowl": [[26.1, "grab", "bear.L", {"snap": 0.2}], [27.4, "release", {"place": {"pos": BOWL1, "yaw": 0}, "dur": 0.1}],
                     [29.6, "grab", "patrick.L", {"snap": 0.12, "grip": "bowl@pull"}], [30.6, "release", {"place": {"pos": S_SPOT, "yaw": 0}, "dur": 0.1}]],
            "spoon": []}


def taste(T0, mouth_hold, freeze=0.0, head_tilt=-6):
    """Pick up the spoon, dip it in the dish on the tasting spot, bring it to the bill, swallow, put it back."""
    t = T0
    dip = {"carry": "spoon", "pos": [S_SPOT[0] + 0.03, S_SPOT[1] - 0.02, 1.122], "rot": [-18, 0, 180]}
    lift = {"carry": "spoon", "pos": [S_SPOT[0] + 0.03, S_SPOT[1] + 0.02, 1.2], "rot": [-25, 0, 180]}
    bill = {"carry": "spoon", "space": "head", "pos": [0.0, 0.355, -0.09], "rot": [0, 0, 70]}
    hover = {"carry": "spoon", "pos": [SPOON_REST[0], SPOON_REST[1], 1.1], "rot": [0, 0, 180]}
    PR.extend([[t + 0.45, "prop:spoon", 0.45], [t + 0.95, dip, 0.45], [t + 1.25, dip], [t + 1.55, lift, 0.3],
               [t + 2.05, bill, 0.5], [t + 2.35 + mouth_hold + freeze, bill],
               [t + 3.35 + mouth_hold + freeze * 1.4, hover, 0.9 + freeze * 0.6], [t + 3.75 + mouth_hold + freeze * 1.4, "rest", 0.4]])
    props_ev["spoon"].extend([[t + 0.45, "grab", "patrick.R", {"snap": 0.15}],
                              [t + 3.4 + mouth_hold + freeze * 1.4, "release", {"place": {"pos": SPOON_REST, "yaw": 180}, "dur": 0.12}]])
    C["head"].extend([[t + 0.4, [-22, 8, 0], 0.4], [t + 1.6, [-10, 2, 0], 0.4], [t + 2.05, [head_tilt, 0, 0], 0.45]])
    C["look"].extend([[t + 0.4, [0.3, -0.7], 0.3], [t + 1.6, [0.1, -0.5], 0.3], [t + 2.05, [0.0, -0.3], 0.3]])
    C["mouth_open"].extend([[t + 2.0, 0.55, 0.25], [t + 2.3, 0.0, 0.18]])
    C["swallow"].extend([[t + 2.5 + mouth_hold, 1, 0.12], [t + 2.75 + mouth_hold, 0, 0.15]])
    C["lean"].extend([[t + 0.5, 6, 0.4], [t + 1.6, 3, 0.4]])
    return t + 3.35 + mouth_hold + freeze * 1.4


e1 = taste(T1, 0.15)
C["head"].extend([["L11.start+0.1", [6, 0, 0], 0.4], ["L11.start+1.0", [4, 0, 0], 0.3], ["L11.start+1.25", [8, 0, 0], 0.25]])  # nod
C["look"].extend([["L11.start", [0, 0.0], 0.3]])
C["lean"].extend([[e1 + 0.5, 0, 0.5]])
e2 = taste(T2, 0.65, head_tilt=-4)
C["head"].extend([["L12.start+0.1", [6, 0, 0], 0.5], ["L12.start+1.3", [5, 0, 0], 0.2], ["L12.start+1.5", [7, 0, 0], 0.2]])  # smaller nod
C["look"].extend([["L12.start", [0, 0.0], 0.3]])
C["lean"].extend([[e2 + 0.5, 0, 0.5]])
C["worry"].extend([[T2, 0.55], ["L12.start+1.4", 0.7, 0.4]])
e3 = taste(T3, 0.2, freeze=1.3, head_tilt=-6)
# dish three: freezes with the spoon in the bill, eyes wide, then puts it down and stares into the distance
C["lid"].extend([[T3 + 2.6, 0.0, 0.15], [T3 + 4.1, 0.0], [T3 + 4.6, 0.28, 0.6]])
C["brow"].extend([[T3 + 2.6, 0.9, 0.15], [T3 + 4.0, 0.9], [T3 + 4.8, 0.45, 0.6]])
C["worry"].extend([[T3 + 2.6, 0.95, 0.2], [T3 + 5.0, 0.8]])
C["head"].extend([[T3 + 4.4, [2, 16, 0], 0.9], ["L13.start+0.2", [4, 14, 0]], ["L13.end", [4, 12, 0]], [47.6, [-4, -24, 0], 0.5]])
C["look"].extend([[T3 + 4.4, [0.55, 0.15], 0.6], ["L13.end", [0.5, 0.1]], [47.6, [-0.6, -0.2], 0.3]])
C["swallow"].extend([[T3 + 3.9, 1, 0.15], [T3 + 4.15, 0, 0.2]])
C["lean"].extend([[e3 + 0.5, 0, 0.5]])
pat["blinks"] += [[T1 + 2.7, 0.18], [T2 + 2.9, 0.35], [T3 + 5.3, 0.4]]
# ending: reads the screen, looks down at his (unchanged) belly, then up into the lens
C["head"].extend([[CUT_END + 0.1, [-4, -18, 0]], [CUT_END + 0.4, [-30, 0, 0], 0.7], [CUT_END + 1.5, [-30, 0, 0]],
                  [CUT_END + 1.9, [2, 0, 0], 0.7], ["L14.start+0.2", [4, 0, 0], 0.4], ["L14.end+0.1", [3, 0, 2], 0.6]])
C["look"].extend([[CUT_END + 0.1, [-0.4, -0.2]], [CUT_END + 0.4, [0, -0.9], 0.4], [CUT_END + 1.9, [0.0, 0.05], 0.5]])
C["lid"].extend([[CUT_END, 0.3], [CUT_END + 2.0, 0.38, 0.5]])
C["worry"].extend([[CUT_END, 0.6], ["L14.start+2.0", 0.45, 0.5]])
C["brow"].extend([[CUT_END, 0.2], ["L14.start+2.3", 0.45, 0.3], ["L14.end+0.3", 0.25, 0.5]])
pat["blinks"] += [[CUT_END + 2.6, 0.5]]   # the one tired, slow blink

bear = {"channels": {}, "hands": {"L": [[0, "rest"]], "R": [[0, "rest"]]}, "taps": [], "blinks": [[6.9, 0.5], [14.6, 0.5], [28.4, 0.5]]}
B = bear["channels"]
B["head"] = [[0, [-14, -6, 0]], [0.6, [-26, 6, 0], 0.5], [1.6, [-14, -6, 0], 0.5],    # looks down at the soup, then at Patrick
             ["L03.start+0.3", [-13, -6, 3], 0.4], ["L03.end+0.3", [-14, -6, 0], 0.4], ["L06.start", [-12, -6, 0], 0.15],
             [24.9, [-10, -26, 0], 0.5], [25.8, [-14, -6, 0], 0.5], [25.9, [-24, 0, 0], 0.5], [27.6, [-14, -6, 0], 0.5],
             [38.0, [-14, -6, 0]], [CUT_END, [-30, 10, 0]]]
B["look"] = [[0, [0, 0]], [0.6, [0.1, -0.6], 0.3], [1.6, [0, 0], 0.3], [24.9, [-0.3, -0.3], 0.3], [25.8, [0, 0], 0.3],
             [25.9, [0, -0.6], 0.3], [27.6, [0, 0], 0.3]]
B["lid"] = [[0, 0.38]]
B["brow"] = [[0, 0], ["L03.start+0.2", 0.4, 0.3], ["L03.end+0.3", 0, 0.5], ["L06.start", 0.55, 0.15], ["L06.end+0.4", 0.1, 0.5],
             ["L09.start+0.3", 0.35, 0.3], ["L09.end+0.3", 0.0, 0.4]]
B["frown"] = [[0, 0.3], ["L06.start", 0.6, 0.2], ["L06.end+0.5", 0.35, 0.5]]
B["lean"] = [[0, 0], [25.55, 0], [26.05, 20, 0.5], [27.45, 20], [28.1, 0, 0.6]]
BR, BL = bear["hands"]["R"], bear["hands"]["L"]
# "Taste it first." - the right paw indicates the soup
BR += [[0.9, {"world": [0.44, -0.2, 1.2]}, 0.45], [2.1, {"world": [0.44, -0.2, 1.2]}], [2.7, "rest", 0.5]]
# slides the bowl across the bar during "Congratulations on the promotion."
BL += [[26.1, "prop:bowl", 0.45], [27.35, {"carry": "bowl", "pos": BOWL1, "rot": [0, 0, 0]}, 1.2], [28.0, "rest", 0.55]]
# ending: Mr. Bear eats the soup's companion course peacefully in the background - a calm hand on the bar is enough
acting = {"_doc": "Performance for EP03. Same vocabulary as EP01/EP02 (see src/blender/perform.py). New here: 'mouth_open' "
                  "(tasting), carries in the head frame (spoon at the bill), named grips ('bowl@pull'), props_pose.move / visible / stack.",
          "patrick": pat, "bear": bear, "props": props_ev, "paths": {}, "ripples": [],
          "props_pose": {
              "menu": [[0, {"pos": [0.44, -0.1, 1.089], "rot": [0, 0, 12], "close": 1.0}]], "fridge_door": [[0, 0]], "dimmer": [[0, 0]],
              "screen": [[0, "idle"], [17.45, "full", 0.0], [22.95, "taster", 0.0], [47.35, "menu", 0.0]],
              "move": {"tray": [[0, {"pos": TRAY0, "yaw": 0}], [25.7, {"pos": TRAY1, "yaw": 0}, 1.2]]},
              "visible": {"tray": [[0, 0, 0], [23.0, 1, 0]], "bowl": [[0, 1, 0], [CUT2, 0, 0]],
                          "dessert": [[0, 0, 0], [23.0, 1, 0], [CUT3, 0, 0]], "sauce": [[0, 0, 0], [23.0, 1, 0], [CUT_END, 0, 0]],
                          **{f"d{i}": [[0, 0, 0], [23.0, 1, 0], [CUT_END, 0, 0]] for i in range(2, 8)}},
              "stack": [[0, 0, 0], [CUT2, 1, 0], [CUT3, 2, 0], [CUT_END, 14, 0]],
          },
          "lights": {}, "uv": [[0, 0]]}
props_ev["dessert"] = [[CUT2, "release", {"place": {"pos": S_SPOT, "yaw": 0}, "dur": 0.001}]]
props_ev["sauce"] = [[CUT3, "release", {"place": {"pos": [S_SPOT[0], S_SPOT[1] + 0.01, 1.08], "yaw": 0}, "dur": 0.001}]]

sound = {
    "_doc": "Sound design for EP03. Same mixer as EP01/EP02. cues: [t, sfx, gain dB, pan]. The manager's first message is read in "
            "silence; the third tasting freezes the music.",
    "music": {"db": -29.0, "key": "F", "bpm": 72},
    "ambience": {"room_db": -46.0, "murmur_db": -48.0, "clink_db": -44.0, "fridge_hum_db": -47.0, "fridge_open_boost_db": 0.0},
    "shimmer": [1e9, 1e9],
    "duck": [[18.0, 20.2, -60.0, -12.0], [T3 + 2.3, T3 + 4.6, -60.0, -8.0], [DUR - 4.0, DUR, -8.0, -3.0]],
    "silences": [[18.5, 20.1]],
    "cues": [
        [0.95, "jacket_rustle", -34, 0.15],
        [17.45, "notify", -22, -0.35], [22.95, "notify", -22, -0.35], [47.35, "notify", -24, -0.35],
        [24.5, "tray_slide", -27, 0.35], [25.95, "tray_stop", -27, 0.25],
        [24.95, "step", -31, -0.1],
        [26.15, "plate_lift", -30, 0.05], [26.25, "plate_slide", -28, 0.05], [27.45, "plate_set", -26, 0.0],
        [29.65, "plate_lift", -30, -0.05], [29.75, "plate_slide", -29, -0.05], [30.65, "plate_set", -26, -0.05],
        *[c for T0, mh, fz in ((T1, 0.15, 0), (T2, 0.65, 0), (T3, 0.2, 1.3)) for c in (
            [T0 + 0.5, "spoon_pick", -29, -0.1], [T0 + 1.15, "spoon_dip", -31, -0.08],
            [T0 + 2.6 + mh, "swallow", -33, -0.05],
            [T0 + 3.45 + mh + fz * 1.4, "spoon_set", -27, -0.1])],
        [CUT_END + 0.2, "plate_settle", -33, 0.1],
        ["L14.end+0.35", "plate_clink", -24, 0.08],
    ],
}

if __name__ == "__main__":
    dump("script.json", script)
    dump("props.json", props)
    dump("shots.json", shots_doc)
    dump("acting.json", acting)
    dump("sound.json", sound)
    print("written")
