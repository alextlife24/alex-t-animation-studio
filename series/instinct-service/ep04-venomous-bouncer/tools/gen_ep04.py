"""Writes episodes/ep04_venomous_bouncer/{script,props,shots,acting,sound}.json. Run from the episode folder root.

EP04 is cut for retention (EP03 lost 85.7 % of viewers in the first 3 s): the hook title and a full frame of party,
Mr. Bear and Patrick are on screen at frame 0, the first line starts at 0.25 s, lines follow each other with
0.25-0.3 s gaps (manager screen messages and gag sound effects fill the rest), and no shot is longer than ~5 s.
"""
import json

ED = "episodes/ep04_venomous_bouncer/"


def dump(name, d):
    with open(ED + name, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ script
# (id, beat, who, start, en, zh) - starts are placed on the real Kokoro durations (see build/<ep>/voice_manifest.json)
LINES = [
    ("L01", "B1", "bear", 0.25, "Someone cut the line.", "有人插隊。"),
    ("L02", "B1", "patrick", 2.15, "I just work here.", "我只是員工。"),
    ("L03", "B2", "patrick", 5.80, "What about them?", "腳踝怎麼了？"),
    ("L04", "B3", "patrick", 7.55, "Male platypuses have venomous spurs.", "雄性鴨嘴獸的腳踝有毒刺。"),
    ("L05", "B3", "patrick", 10.92, "On our ankles.", "就在腳踝上。"),
    ("L06", "B3", "bear", 12.67, "How festive.", "真應景。"),
    ("L07", "B4", "patrick", 16.18, "I am a waiter.", "我是服務生。"),
    ("L08", "B5", "patrick", 19.60, "Please wait here.", "請在這裡等。"),
    ("L09", "B5", "patrick", 21.50, "Easy.", "別緊張。"),
    ("L10", "B5", "patrick", 22.70, "No pushing.", "不要推擠。"),
    ("L11", "B5", "patrick", 24.32, "Line up.", "排好隊。"),
    ("L12", "B5", "patrick", 25.65, "Thank you.", "謝謝合作。"),
    ("L13", "B6", "bear", 27.00, "Such a polite line.", "隊伍好有禮貌。"),
    ("L14", "B6", "bear", 28.84, "Excellent security.", "保全做得很好。"),
    ("L15", "B6", "patrick", 30.84, "I did nothing.", "我什麼都沒做。"),
    ("L16", "B7", "patrick", 34.45, "I came to serve dinner.", "我來端菜的。"),
    ("L17", "B7", "patrick", 36.67, "Now I guard the door.", "現在我在守門。"),
]
DUR = 42.0
# manager: tablet text only (never a voice); subtitled in gold with a "經理：" prefix while the message is fresh
MANAGER = [
    {"id": "M1", "t": [4.15, 5.55], "screen": "ankles", "zh": "經理：派崔克。你的腳踝。"},
    {"id": "M2", "t": [14.20, 15.90], "screen": "security", "zh": "經理：完美。今晚你負責保全。"},
    {"id": "M3", "t": [17.98, 19.30], "screen": "both", "zh": "經理：現在兩個都是。"},
    {"id": "M4", "t": [32.45, 34.15], "screen": "fear", "zh": "經理：正是如此。\\N恐懼很有效率。"},
]
lines = [dict(id=i, beat=b, who=w, at=t, en=en, zh=zh) for i, b, w, t, en, zh in LINES]

script = {
    "episode": 4,
    "title": {"en": "The Venomous Bouncer", "zh": "腳踝有毒，錄取了"},
    "duration_s": DUR,
    "trait": {
        "subject": "platypus",
        "facts": ["Male platypuses have a spur on the inside of each hind ankle, connected to a venom gland; venom output "
                  "peaks in the breeding season and is mainly used in competition between males. To people it causes "
                  "severe pain but is generally not fatal (Australian Platypus Conservancy, Platypus venom and spurs, "
                  "https://platypus.asn.au/platypus-venom-and-spurs/)."],
        "rules": [
            "The spur is never used: nobody is stung, threatened or touched by it. The joke is that fear alone works.",
            "The spur is shown as a viewer-facing 2D line diagram; on the model it is a tiny keratin spur at each hind ankle.",
            "The only slapstick is the oversized sunglasses that keep sliding down Patrick's bill.",
            "Only two speaking characters; the manager is text on the host-stand tablet only (no voice, no face).",
        ],
    },
    "beats": [{"id": "B1", "t": [0, 4.1], "name": "Cold open: party at the door"},
              {"id": "B2", "t": [4.1, 7.4], "name": "The manager notices"},
              {"id": "B3", "t": [7.4, 14.1], "name": "Biology"},
              {"id": "B4", "t": [14.1, 19.4], "name": "Promotion"},
              {"id": "B5", "t": [19.4, 26.95], "name": "Door montage"},
              {"id": "B6", "t": [26.95, 34.3], "name": "Reversal"},
              {"id": "B7", "t": [34.3, DUR], "name": "Ending"}],
    "lines": lines,
    "manager": [{"id": m["id"], "t": m["t"], "zh": m["zh"]} for m in MANAGER],
    "screens": [
        {"id": "idle", "kind": "idle", "en": "HOLIDAY PARTY\nWAITLIST: 9 PARTIES", "item": "Door security: NONE", "zh": ""},
        {"id": "ankles", "kind": "message", "en": "PATRICK.\nYOUR ANKLES.", "zh": "派崔克。你的腳踝。"},
        {"id": "security", "kind": "message", "en": "PERFECT.\nYOU ARE SECURITY TONIGHT.", "zh": "完美。今晚你負責保全。"},
        {"id": "both", "kind": "message", "en": "NOW YOU ARE BOTH.", "zh": "現在兩個都是。"},
        {"id": "fear", "kind": "message", "en": "EXACTLY.\nFEAR IS EFFICIENT.", "zh": "正是如此。恐懼很有效率。"},
    ],
    "cards": [],
    "hook": {"t": [0.0, 2.6], "y": 130, "en": ["VENOMOUS ANKLES.", "NOW HIRING."], "zh": "腳踝有毒，錄取了"},
    "overlays": [{"id": "spur", "kind": "spur_diagram", "t": [7.3, 12.45], "box": [548, 430, 500, 640],
                  "title": "雄性鴨嘴獸的後腳踝", "l1": "每隻後腳踝各一根毒刺", "l2": "連接毒腺；繁殖季毒液最多",
                  "l3": "對人：劇痛，但通常不致命"}],
    "end_title": {"t": [38.9, DUR], "y": 330},
    "end_lines": [
        {"text": "INSTINCT SERVICE  EP.04", "font": "ui_latin_file", "size": 58, "color": [201, 164, 90], "stroke": 3},
        {"text": "THE VENOMOUS BOUNCER", "font": "ui_latin_file", "size": 92, "color": [246, 240, 228], "stroke": 4, "gap": 10},
        {"text": "雄性鴨嘴獸的後腳踝有毒刺", "font": "ui_cjk_file", "size": 66, "color": [255, 255, 255], "stroke": 4},
    ],
    "party": True,
    "clock": "21:58",
    "verify": {"keymoments": [0.0, 0.5, 1.5, 3.0, 4.8, 6.6, 8.5, 11.5, 13.3, 15.0, 17.0, 18.6, 20.5, 21.7, 23.5, 24.4,
                              26.0, 28.75, 30.0, 31.5, 33.3, 35.2, 38.0, 40.0, 41.8]},
}

# ------------------------------------------------------------------ layout (world metres; front wall y = -3.6)
Z0 = 0.365            # Patrick's root height when he stands on the floor (feet at z = 0)
BZ = 0.925            # Mr. Bear standing
P = [1.5, -2.05, Z0]  # Patrick's post beside the host stand
DOOR = [1.95, 2.85, 2.3]
GUESTS = [  # id, kind, outfit, hat, scale, extras, opening spot (x, y, yaw), queue spot
    ("g1", "rabbit", "#7a1f2a", "santa", 0.95, {"drink": "#d9c26a"}, (1.75, -2.95, 10), (2.25, -3.05, 15)),
    ("g2", "fox", "#1f4f3a", "cone", 1.05, {"scarf": "#e8e2d6"}, (3.05, -2.95, 40), (2.35, -4.8, 5)),
    ("g3", "raccoon", "#3a3f5c", "santa", 1.0, {"drink": "#7a1020"}, (2.2, -3.25, 0), (2.3, -3.45, 10)),
    ("g4", "deer", "#c9a45a", None, 1.12, {"drink": "#e0c46c"}, (2.75, -3.2, 20), (2.15, -2.65, 20)),
    ("g5", "hedgehog", "#5a2a4a", "cone", 0.85, {"hat_color": "#c0392b"}, (1.65, -3.45, 0), (0.2, -2.7, 60)),
    ("g6", "rabbit", "#2d4a73", "cone", 1.0, {"hat_color": "#3da35d", "scarf": "#b3202a"}, (2.45, -3.75, 0), (2.4, -3.9, 8)),
    ("g7", "fox", "#6b2d5c", "santa", 0.95, {}, (2.3, -4.15, 0), (2.4, -4.35, 5)),
    ("g8", "raccoon", "#2f6b3a", None, 1.1, {"drink": "#d9c26a"}, (1.95, -2.75, 30), (-0.3, -2.2, -40)),
]
BEAR_OPEN = [2.55, -2.45, BZ]
BEAR_Q = [2.82, -2.4, BZ]
BEAR_PAT = [2.08, -1.84, BZ]

props = {
    "_doc": "EP04 additions layered over series/set_forest_bar.json by src/blender/main.py. The entrance is cut into the "
            "front wall right of the window; the door swings outward into the snow. The host stand carries the register "
            "tablet (the manager's only voice). Patrick's kit rides on him: tray (right paw), PLEASE WAIT paddle (left "
            "paw, from the montage), sunglasses (head frame, with a keyed slide), name badge (body).",
    "extras": {
        "entrance": {"wall_y": -3.6, "door": DOOR, "skip_tables": [1], "tree": [1.1, -3.2], "host_stand": [0.75, -2.45, -15],
                     "key_pos": [1.9, -1.6, 3.05], "key_rot": [-22, 0, 0], "key_energy": 190},
        "guests": [dict(id=g, kind=k, outfit=o, hat=h, scale=s, pos=[op[0], op[1], 0.39 * s], yaw=op[2], **x)
                   for g, k, o, h, s, x, op, q in GUESTS],
        "patrick_look": {"spurs": True},
        "attach": {
            "serve_tray": {"parent": "patrick.L", "pos": [0.0, 0.03, 0.022], "rot": [0, 0, 0]},
            "sign": {"parent": "patrick.R", "pos": [0.0, 0.02, -0.06], "rot": [0, 0, 0]},
            "shades": {"parent": "patrick.head", "pos": [0, 0, 0], "rot": [0, 0, 0]},
            "badge": {"parent": "patrick.body", "pos": [-0.1, 0.198, 0.36], "rot": [-10, 0, -14]},
            "badge_security": {"parent": "patrick.body", "pos": [-0.1, 0.198, 0.35], "rot": [-10, 0, -14]},
        },
    },
    "props": {"register": {"pos": [0.75, -2.45, 1.08], "yaw": -15}},
    "grips": {
        "serve_tray": {"pos": [0.0, -0.03, -0.022], "rot": [0, 0, 0]},
        "sign": {"pos": [0.0, -0.02, 0.06], "rot": [0, 0, 0]},
    },
    "cameras": {
        "OPEN4": {"pos": [1.45, 0.3, 2.1], "look": [2.05, -2.55, 1.4], "lens": 20, "focus": [1.9, -2.2, 1.0], "fstop": 5.6},
        "PAT_MS4": {"pos": [2.3, -1.15, 1.25], "look": [1.45, -2.1, 1.05], "lens": 30, "focus": "patrick_head", "fstop": 3.2},
        "TAB": {"pos": [0.9, -1.85, 1.5], "look": [0.75, -2.45, 1.27], "lens": 40, "focus": "register_screen", "fstop": 2.8},
        "ANKLE": {"pos": [1.91, -1.03, 0.3], "look": [1.2, -1.93, 0.55], "lens": 20, "focus": [1.5, -2.05, 0.4], "fstop": 4.0},
        "PAT_LOW": {"pos": [0.95, -1.05, 0.78], "look": [1.38, -2.1, 0.88], "lens": 24, "focus": "patrick_head", "fstop": 3.2},
        "BEAR_CU4": {"pos": [1.75, -1.6, 1.72], "look": [2.55, -2.45, 2.0], "lens": 34, "focus": "bear_head", "fstop": 2.8},
        "PAT_CU4": {"pos": [1.3, -1.1, 1.12], "look": [1.5, -2.05, 1.0], "lens": 32, "focus": "patrick_head", "fstop": 2.8},
        "MONT1": {"pos": [1.25, -0.95, 1.05], "look": [1.62, -2.1, 0.88], "lens": 26, "focus": "patrick_head", "fstop": 3.5},
        "MONT2": {"pos": [0.7, -1.1, 1.35], "look": [2.2, -3.0, 0.75], "lens": 22, "focus": [1.9, -2.6, 0.8], "fstop": 5.6},
        "MONT3": {"pos": [1.6, -1.0, 0.85], "look": [1.5, -2.05, 1.0], "lens": 24, "focus": "patrick_head", "fstop": 2.8},
        "REV": {"pos": [0.75, -0.55, 1.65], "look": [1.95, -1.95, 1.25], "lens": 22, "focus": [1.9, -1.9, 1.3], "fstop": 5.0},
        "TAG": {"pos": [1.45, -0.85, 1.0], "look": [1.48, -2.05, 0.88], "lens": 24, "focus": "patrick_head", "fstop": 3.2},
        "END4": {"pos": [1.75, -0.35, 1.25], "look": [1.62, -2.6, 1.0], "lens": 26, "focus": "patrick_head", "fstop": 4.5},
        "END5": {"pos": [1.85, -0.1, 1.55], "look": [1.7, -2.7, 1.05], "lens": 24, "focus": "patrick_head", "fstop": 5.0},
    },
}

# ------------------------------------------------------------------ shots
shots = [
    [0.0, "OPEN4", {"push": 0.06}],
    [2.05, "PAT_MS4", {"push": 0.05}],
    [4.10, "TAB", {"push": 0.06}],
    [5.65, "ANKLE", {"push": 0.06}],
    [10.75, "PAT_LOW", {"push": 0.05}],
    [12.55, "BEAR_CU4", {"push": 0.05}],
    [14.10, "TAB", {"push": 0.06}],
    [16.05, "PAT_CU4", {"push": 0.05}],
    [17.90, "TAB", {"push": 0.07}],
    [19.40, "MONT1", {"push": 0.06}],
    [22.30, "MONT2", {"push": 0.05}],
    [25.35, "MONT3", {"push": 0.05}],
    [27.60, "REV", {"push": 0.05}],
    [30.70, "PAT_CU4", {"push": 0.05}],
    [32.35, "TAB", {"push": 0.06}],
    [34.30, "TAG", {"push": 0.05}],
    [36.50, "END4", {"push": 0.05}],
    [39.40, "END5", {"push": 0.04}],
]
shots_doc = {"_doc": "[start, camera preset (series/set_forest_bar.json + episodes/ep04_venomous_bouncer/props.json), options]. "
                     "Same grammar as EP01-EP03. Longest shot 5.1 s (the biology shot under the diagram).", "shots": shots}

# ------------------------------------------------------------------ acting
TRAY = {"carry": "serve_tray", "pos": [-0.31, 0.2, 0.6], "rot": [0, 0, 0], "space": "self"}
SIGN = {"carry": "sign", "pos": [0.3, 0.18, 0.55], "rot": [0, 0, 0], "space": "self"}
SIGN_UP = {"carry": "sign", "pos": [0.3, 0.2, 0.66], "rot": [0, 0, 6], "space": "self"}
pat = {"root": [[0, {"pos": [0.95, -1.85, Z0], "yaw": -90}], [1.95, {"pos": P, "yaw": -62}, 1.95],
                [5.9, {"pos": P, "yaw": -62}], [6.35, {"pos": P, "yaw": 15}, 0.45],
                [19.4, {"pos": P, "yaw": 15}, 0.0]],
       "channels": {}, "hands": {}, "blinks": [], "stride_period": 0.5}
C = pat["channels"]
C["stride"] = [[0, 1.0], [1.65, 1.0], [2.0, 0.0, 0.35]]
C["head"] = [[0, [2, -5, 0]], [0.8, [6, -30, 0], 0.4], ["L02.start", [10, -28, 0], 0.3], ["L02.end", [8, -25, 0], 0.3],
             [4.45, [0, 60, 0], 0.3], ["M1.t1", [0, 30, 0], 0.3],
             [6.3, [-36, 8, 0], 0.5], [8.9, [-30, 0, 0], 0.5], [9.6, [2, -6, 0], 0.4],                 # looks at his ankles
             [11.2, [-26, 0, 0], 0.35], [11.9, [4, -6, 0], 0.4],
             [12.95, [10, -55, 0], 0.35], [14.5, [0, 60, 0], 0.3], [16.3, [6, -6, 0], 0.35],
             [18.3, [0, 60, 0], 0.3],
             [19.4, [4, -10, 0], 0.0], [20.1, [-6, -10, 0], 0.25], [20.6, [4, -10, 0], 0.3],
             [21.95, [24, -10, 0], 0.12], [22.2, [4, -10, 0], 0.2],                                # head jerk: shades back up
             [22.65, [2, -45, 0], 0.3], [24.0, [-4, -40, 0], 0.4],
             [25.35, [-4, 0, 0], 0.0], [25.95, [-12, 0, 0], 0.25], [26.35, [-2, 0, 0], 0.3],
             [27.05, [24, 0, 0], 0.12], [27.3, [2, 0, 0], 0.2],
             [28.2, [12, -55, 0], 0.4],
             [28.8, [-10, -45, 0], 0.1], [29.0, [6, -45, 0], 0.15], [29.3, [-10, -45, 0], 0.1], [29.5, [6, -45, 0], 0.15],
             [30.7, [-4, -2, 0], 0.0], [32.2, [24, -2, 0], 0.12], [32.35, [0, 55, 0], 0.0],
             [34.3, [4, -5, 0], 0.0], [34.6, [2, -2, 0], 0.3], [36.5, [6, -8, 0], 0.0], [37.6, [12, -8, 0], 0.5],
             [39.4, [6, -5, 0], 0.0], [40.55, [24, -5, 0], 0.12], [40.8, [6, -5, 0], 0.2]]
C["look"] = [[0, [0.3, 0.1]], [0.8, [0.5, 0.0], 0.3], [4.45, [-0.6, -0.1], 0.25], [6.3, [0.1, -0.8], 0.3], [9.6, [0, 0.1], 0.3],
             [11.2, [0, -0.7], 0.3], [11.9, [0, 0.1], 0.3], [12.95, [0.5, 0.2], 0.3], [14.5, [-0.6, -0.1], 0.25],
             [16.3, [0, 0.1], 0.3], [18.3, [-0.6, -0.1], 0.25], [19.4, [0.2, 0.05], 0.0], [22.65, [0.5, 0.0], 0.3],
             [25.35, [0, 0.1], 0.0], [28.2, [0.5, 0.35], 0.3], [30.7, [0, 0.1], 0.0], [32.35, [-0.6, -0.1], 0.0],
             [34.3, [0, 0.1], 0.0]]
C["lift_R"] = [[0, 0], [6.7, 30, 0.45], [10.2, 30], [10.6, 0, 0.35], [11.25, 24, 0.35], [12.15, 24], [12.5, 0, 0.3]]
C["worry"] = [[0, 0.35], [1.0, 0.55, 0.3], [4.45, 0.7, 0.3], [6.3, 0.5, 0.4], [14.5, 0.8, 0.3], [16.3, 0.85, 0.3],
              [18.3, 0.9, 0.3], [19.4, 0.4, 0.0], [28.75, 0.7, 0.2], [30.7, 0.45, 0.0], [32.35, 0.8, 0.0], [34.3, 0.5, 0.0]]
C["brow"] = [[0, 0.1], [0.9, 0.5, 0.2], [2.2, 0.3, 0.3], [4.45, 0.7, 0.2], [6.0, 0.3, 0.4], [14.5, 0.8, 0.2], [16.0, 0.4, 0.4],
             [18.3, 0.9, 0.2], [19.4, 0.2, 0.0], [28.75, 0.8, 0.15], [30.0, 0.3, 0.5], [32.35, 0.7, 0.0], [34.3, 0.2, 0.0]]
C["smile"] = [[0, 0.1], ["L12.start", 0.35, 0.3], ["L12.end", 0.1, 0.4], ["L17.start", 0.2, 0.4]]
C["lid"] = [[0, 0.12], [30.7, 0.35, 0.0], [32.35, 0.12, 0.0], [36.5, 0.22, 0.0]]
C["bowtie_tilt"] = [[0, 11]]
C["mouth_open"] = [[0, 0]]
C["swallow"] = [[0, 0]]
C["lean"] = [[0, 4], [2.0, 0, 0.4], [28.75, -6, 0.1], [29.0, 0, 0.15], [29.3, -6, 0.1], [29.5, 0, 0.15]]
pat["blinks"] = [[3.95, 0.16], [9.4, 0.16], [15.9, 0.25], [24.2, 0.16], [33.9, 0.35], [38.7, 0.2]]
pat["hands"]["L"] = [[0, TRAY]]
pat["hands"]["R"] = [[0, "home"], [19.4, SIGN, 0.0], [19.75, SIGN_UP, 0.3], [21.2, SIGN, 0.35],
                     ["L10.start+0.1", SIGN_UP, 0.25], ["L10.end", SIGN, 0.3]]

BEAR_REST = {"R": {"body": [0.52, 0.14, 0.1]}, "L": {"body": [-0.52, 0.14, 0.1]}}
BEAR_TUCK = {"R": {"body": [0.34, 0.3, 0.42]}, "L": {"body": [-0.34, 0.3, 0.42]}}
bear = {"root": [[0, {"pos": BEAR_OPEN, "yaw": 68}],
                 [19.4, {"pos": BEAR_Q, "yaw": 35}, 0.0],
                 [27.75, {"pos": BEAR_Q, "yaw": 5}, 0.2], [28.3, {"pos": [2.78, -1.92, BZ], "yaw": 15}, 0.55],
                 [28.62, {"pos": BEAR_PAT, "yaw": 85}, 0.32], [28.8, {"pos": BEAR_PAT, "yaw": 100}, 0.18],
                 [30.75, {"pos": BEAR_PAT, "yaw": 100}], [31.0, {"pos": BEAR_PAT, "yaw": -20}, 0.25],
                 [32.3, {"pos": [2.95, -0.8, BZ], "yaw": -20}, 1.3]],
        "channels": {}, "hands": {}, "taps": [], "blinks": [[3.6, 0.5], [13.9, 0.5], [30.2, 0.5]], "stride_period": 1.0}
B = bear["channels"]
B["stand"] = [[0, 1]]
B["stride"] = [[0, 0], [27.6, 0, 0], [27.8, 1, 0.2], [28.6, 1], [28.75, 0, 0.15], [31.0, 0, 0], [31.15, 1, 0.15]]
B["head"] = [[0, [-14, 8, 0]], ["L01.start", [-22, 4, 4], 0.3], ["L01.end", [-20, 2, 0], 0.4], [2.3, [-24, 0, 0], 0.4],
             [12.55, [-32, 0, 0], 0.0], ["L06.start+0.4", [-20, 0, 3], 0.4],                         # eyes on the ankles, then up
             [19.4, [-6, 10, 0], 0.0], [23.0, [-14, 20, 0], 0.5],
             [27.6, [-4, 0, 0], 0.0], [28.4, [-6, 12, 0], 0.3], [28.65, [-28, 0, 0], 0.3], ["L14.end", [-22, 0, 0], 0.4]]
B["look"] = [[0, [0.2, -0.3]], [12.55, [0, -0.7], 0.0], ["L06.start+0.4", [0, -0.4], 0.3], [19.4, [0, -0.2], 0.0],
             [28.65, [0, -0.6], 0.3]]
B["lid"] = [[0, 0.4], [12.55, 0.45, 0.0]]
B["brow"] = [[0, 0.2], ["L01.start", 0.55, 0.2], ["L01.end+0.4", 0.25, 0.4], ["L06.start", 0.0, 0.2], ["L14.start", 0.3, 0.3]]
B["frown"] = [[0, 0.5], ["L01.start", 0.8, 0.2], ["L01.end+0.4", 0.55, 0.4], ["L06.start", 0.35, 0.3], [19.4, 0.3, 0.0],
              [27.6, 0.1, 0.0]]
B["lean"] = [[0, -6], [19.4, 0, 0.0], [28.65, 10, 0.3], [30.6, 0, 0.4]]
B["sway"] = [[0, -3], [1.0, 3, 0.5], [2.0, -3, 0.5], [3.0, 2, 0.5], [4.1, 0, 0.4]]              # squeezed by the crowd
BR, BL = bear.setdefault("hands", {}).setdefault("R", []), bear["hands"].setdefault("L", [])
BR += [[0, BEAR_TUCK["R"]], [19.4, BEAR_REST["R"], 0.0],
       [28.5, {"other": "patrick", "bone": "head", "off": [0.0, -0.02, 0.27]}, 0.3],
       [28.72, {"other": "patrick", "bone": "head", "off": [0.0, -0.02, 0.19]}, 0.12],
       [28.97, {"other": "patrick", "bone": "head", "off": [0.0, -0.02, 0.27]}, 0.15],
       [29.22, {"other": "patrick", "bone": "head", "off": [0.0, -0.02, 0.19]}, 0.12],
       [29.47, {"other": "patrick", "bone": "head", "off": [0.0, -0.02, 0.27]}, 0.15],
       [30.1, BEAR_REST["R"], 0.45]]
BL += [[0, BEAR_TUCK["L"]], [19.4, BEAR_REST["L"], 0.0]]

guests = {}
for g, k, o, h, s, x, op, q in GUESTS:
    zg = 0.39 * s
    G = {"root": [[0, {"pos": [op[0], op[1], zg], "yaw": op[2]}], [19.4, {"pos": [q[0], q[1], zg], "yaw": q[2]}, 0.0]],
         "channels": {"head": [[0, [-4, 0, 0]]], "lean": [[0, 0]], "drink": [[0, 1.0 if "drink" in x else 0.0]]},
         "jostle": [[0, 1.0], [4.1, 0.35, 0.5], [19.4, 0.0, 0.0]]}
    guests[g] = G
# opening: the jam turns to look at the bear when he complains
for g in ("g1", "g3", "g4", "g2"):
    guests[g]["channels"]["head"] += [["L01.start+0.2", [-6, 18 if g in ("g1", "g3") else -18, 0], 0.3]]
# montage: the two at the front look down at Patrick's ankles, then take a step back
guests["g4"]["channels"]["head"] += [[19.4, [-6, 12, 0], 0.0], [22.9, [-32, 18, 0], 0.35], [24.6, [-10, 12, 0], 0.4]]
guests["g4"]["channels"]["lean"] += [[24.0, 9, 0.3], [25.2, 4, 0.5]]
guests["g4"]["root"] += [[23.7, {"pos": [2.05, -2.55, 0.39 * 1.12], "yaw": 18}], [24.05, {"pos": [2.12, -2.72, 0.39 * 1.12], "yaw": 18}, 0.35]]
guests["g4"]["channels"]["stride"] = [[0, 0], [23.7, 0.6, 0.05], [24.1, 0, 0.1]]
guests["g1"]["channels"]["head"] += [[19.4, [-4, 8, 0], 0.0], [23.1, [-28, 12, 0], 0.35], [24.7, [-8, 8, 0], 0.4]]
guests["g1"]["root"] += [[24.0, {"pos": [2.1, -2.95, 0.39 * 0.95], "yaw": 12}], [24.35, {"pos": [2.16, -3.08, 0.39 * 0.95], "yaw": 12}, 0.35]]
guests["g1"]["channels"]["stride"] = [[0, 0], [24.0, 0.6, 0.05], [24.4, 0, 0.1]]
guests["g3"]["channels"]["head"] += [[19.4, [-4, 4, 0], 0.0], [23.4, [-20, 8, 0], 0.4], [24.9, [-6, 4, 0], 0.4]]
# reversal: the queue watches Mr. Bear walk straight past it
for g, yy in (("g4", -40), ("g1", -30), ("g3", -25), ("g6", -20)):
    guests[g]["channels"]["head"] += [[27.6, [0, 0, 0], 0.0], [28.2, [2, yy, 0], 0.4], [29.0, [-6, yy - 20, 0], 0.4]]

acting = {"_doc": "Performance for EP04. Same vocabulary as EP01-EP03 (see src/blender/perform.py). New here: guests, "
                  "stride/stride_period (walks), bear 'stand', 'lift_R' (heel back to show the ankle), hand targets in "
                  "another character's bone (the pat), props_pose.attach_anim (sunglasses slide) and props_pose.buzz.",
          "patrick": pat, "bear": bear, "guests": guests, "props": {}, "paths": {}, "ripples": [],
          "props_pose": {
              "menu": [[0, {"pos": [0.44, -0.1, 1.089], "rot": [0, 0, 12], "close": 1.0}]], "fridge_door": [[0, 0]], "dimmer": [[0, 0]],
              "screen": [[0, "idle"], ["M1.t0", "ankles", 0.0], ["M2.t0", "security", 0.0], ["M3.t0", "both", 0.0],
                         ["M4.t0", "fear", 0.0]],
              "buzz": [["M1.t0", 0.55], ["M2.t0", 0.55], ["M3.t0", 0.55], ["M4.t0", 0.55]],
              "move": {"door_leaf": [[0, {"pos": [DOOR[1] - 0.01, -3.6, 0.0], "yaw": 80}]]},
              "visible": {"sign": [[0, 0, 0], [19.4, 1, 0]], "shades": [[0, 0, 0], [19.4, 1, 0]],
                          "badge": [[0, 1, 0], [34.3, 0, 0]], "badge_security": [[0, 0, 0], [34.3, 1, 0]]},
              "attach_anim": {"shades": []},
          },
          "lights": {}, "uv": [[0, 0]]}
UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
DOWN = {"pos": [0, 0.07, -0.048], "rot": [-12, 0, 0]}
acting["props_pose"]["attach_anim"]["shades"] = [
    [0, UP], [21.6, DOWN, 0.3], [21.95, DOWN], [22.07, UP, 0.12],
    [25.05, DOWN, 0.3], [27.05, DOWN], [27.17, UP, 0.12],
    [28.95, DOWN, 0.2], [32.2, DOWN], [32.32, UP, 0.12],
    [39.25, DOWN, 0.3], [40.55, DOWN], [40.67, UP, 0.12], [41.55, DOWN, 0.3]]

SLIDES = [21.3, 24.75, 28.75, 38.95, 41.25]
UPS = [21.95, 27.05, 32.2, 40.55]
sound = {
    "_doc": "Sound design for EP04. Same mixer as EP01-EP03 plus a holiday-party bed (brighter murmur, sleigh bells in the "
            "lounge trio) and automatic ducking of music/ambience under every spoken line. cues: [t, sfx, gain dB, pan].",
    "music": {"db": -27.0, "key": "F", "bpm": 92, "bells": True},
    "auto_duck": {"music_db": -7.0, "ambience_db": -4.0},
    "ambience": {"room_db": -46.0, "murmur_db": -39.0, "clink_db": -40.0, "fridge_hum_db": -62.0, "fridge_open_boost_db": 0.0},
    "shimmer": [1e9, 1e9],
    "duck": [[DUR - 3.0, DUR, -4.0, -2.0]],
    "silences": [],
    "cues": [
        [0.0, "jacket_rustle", -30, 0.25], [0.3, "step", -36, -0.2], [0.55, "bottle_rattle", -31, -0.2], [0.8, "step", -36, -0.15],
        [1.3, "step", -36, -0.1], [1.35, "bottle_rattle", -32, -0.1], [1.0, "jacket_rustle", -32, 0.3], [2.0, "jacket_rustle", -33, 0.2],
        *[[m["t"][0], "buzz", -24, -0.3] for m in MANAGER],
        *[[m["t"][0] + 0.12, "notify", -27, -0.3] for m in MANAGER],
        [6.55, "towel", -34, 0.0],
        [19.5, "towel", -31, -0.2],
        *[[t, "shades_slide", -26, 0.0] for t in SLIDES],
        *[[t, "shades_up", -26, 0.0] for t in UPS],
        [23.7, "step", -32, 0.2], [24.0, "step", -33, 0.15], [24.35, "step", -33, 0.1], [23.85, "jacket_rustle", -34, 0.2],
        [27.75, "bear_step", -27, 0.25], [28.25, "bear_step", -27, 0.15], [28.62, "bear_step", -28, 0.1],
        [28.72, "pat", -24, 0.05], [29.22, "pat", -24, 0.05],
        [31.15, "bear_step", -31, 0.3], [31.65, "bear_step", -32, 0.35],
        [34.35, "bottle_rattle", -32, -0.1],
        [39.6, "glass_set", -30, -0.1],
    ],
}

def script_md():
    """Human-readable script (episodes/ep04_venomous_bouncer/script.md), written from the same data."""
    who = {"bear": "黑熊先生", "patrick": "派崔克"}
    scr = {s["id"]: s for s in script["screens"]}
    ev = []
    for ln in lines:
        ev.append((ln["at"], f"- **{ln['at']:.2f}** {who[ln['who']]}：{ln['en']}　／　{ln['zh']}", ln["beat"]))
    for m in MANAGER:
        en = scr[m["screen"]]["en"].replace("\n", " / ")
        ev.append((m["t"][0], f"- **{m['t'][0]:.2f}** 平板螢幕（經理，至 {m['t'][1]:.2f}）：{en}　／　{m['zh'].replace(chr(92) + 'N', '')}", None))
    h = script["hook"]
    ev.append((-1, f"- **0.00** 開場大字（至 {h['t'][1]:.1f}）：{' '.join(h['en'])}　／　{h['zh']}", "B1"))
    o = script["overlays"][0]
    ev.append((o["t"][0], f"- **{o['t'][0]:.2f}** 2D 線稿（至 {o['t'][1]:.2f}）：後腳踝毒刺與毒腺示意，標註「{o['l1']}」「{o['l2']}」「{o['l3']}」", None))
    et = script["end_title"]
    ev.append((et["t"][0], f"- **{et['t'][0]:.2f}** 片尾標題（至 {et['t'][1]:.1f}）：" + " / ".join(x["text"] for x in script["end_lines"]), None))
    ev.sort(key=lambda e: e[0])
    out = [f"# EP.04《腳踝有毒，錄取了｜The Venomous Bouncer》劇本", "",
           f"長度 {DUR:g} 秒（1080×1920、30 fps、{int(DUR * 30)} 幀）。時間單位為秒，是台詞開始的時間。"
           "經理只以帶位台平板上的文字出現，沒有聲音也沒有臉。", ""]
    for b in script["beats"]:
        out += [f"## {b['id']}｜{b['name']}（{b['t'][0]:g}–{b['t'][1]:g}）", ""]
        out += [e[1] for e in ev if b["t"][0] <= max(e[0], 0) < b["t"][1]]
        out.append("")
    out += ["## 鏡頭表", "", "| 開始 | 鏡頭 | 長度 |", "|---|---|---|"]
    for i, sh in enumerate(shots):
        end = shots[i + 1][0] if i + 1 < len(shots) else DUR
        out.append(f"| {sh[0]:.2f} | {sh[1]} | {end - sh[0]:.2f} s |")
    with open(ED + "script.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    script_md()
    dump("script.json", script)
    dump("props.json", props)
    dump("shots.json", shots_doc)
    dump("acting.json", acting)
    dump("sound.json", sound)
    print("written")
