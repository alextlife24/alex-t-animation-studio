"""Evaluate the master timeline at a given frame: characters, hands, props, lights, UV fluorescence, camera.

Acting vocabulary (episodes/<ep>/acting.json, times already resolved by timeline.py):
  channel keys   [t, value, dur=0.35]  hold the previous value, then ease to `value`, arriving at t
  hand keys      [t, target, dur=0.4]  same easing, target is one of:
                   "rest" | "home" | "<anchor>" | "prop:<name>" | "fridge_handle" | "menu_L" | "menu_R"
                   {"bone": name, "off": [x,y,z]}           offset in one of this character's bones
                   {"body": [x,y,z]}                         offset in the character root frame
                   {"carry": prop, "pos": [..], "rot": [..], "space": "world"|"self"}
                                                             put the HELD prop at that pose
  prop events    [t, "grab", "patrick.R"|"patrick.L"|"bear.R"|"fridge_door"] / [t, "release", {"z": 1.08}]
                 grab options: {"snap": s} settles the prop into its grip over s seconds, {"grip": "bowl@pull"} picks the grip
  EP03 additions (all optional, default off):
    "prop:<name>@<grip>"       hand target using the named grip "<name>@<grip>" instead of the prop's default grip
    {"carry": .., "space": "head"}  carry pose given in the character's head frame (e.g. a spoon at the bill)
    channel "mouth_open"       opens the bill on top of the audio-driven mouth (tasting)
    props_pose.move   {prop: [[t, {"pos", "yaw", "rot"?}, dur]]}  keyed pose for a free prop (slides, swaps on cuts)
    props_pose.visible {prop: [[t, 0|1, 0]]}                     hides a prop (scaled to zero) while < 0.5
    props_pose.stack  [[t, n, 0]]                                 how many plates of the stack pool are shown
  EP04 additions (all optional, default off):
    {"other": "patrick", "bone": "head", "off": [..]}  hand target in ANOTHER character's bone (a pat on the head)
    channel "stride" (0..1) + per-character "stride_period" (s)  leg swing for a walk, with a small bob
    channel "stand" (bear)        standing / walking legs instead of the seated ones
    props_pose.attach_anim {prop: [[t, {"pos": [..], "rot": [..]}, dur]]}  extra keyed offset of an ATTACHED prop
                                  in its parent's frame (sunglasses sliding down the bill)
    props_pose.buzz  [[t, dur]]   the register/tablet vibrates (new manager message)
    guests {id: {"root": [[t, {"pos", "yaw"}, dur]], "channels": {...}, "jostle": [[t, a, dur]]}}  party crowd
  EP05 additions (all optional, default off):
    channel "pouch" (patrick, 0..1)  cheek pouches bulge (food stored in them)
    props_pose.crank  [[t, revolutions, dur]]  the hand grinder's crank (turns clockwise seen from above)
    props_pose.grounds [[t, 0..1, dur]]        flow of grounds falling from the spout into the catch cup
    props_pose.pile   [[t, 0..1, dur]]         how full the catch cup is
    hand target "prop:grinder_crank" (grip "grinder_crank")  the paw on the crank knob, following it round
  EP06 additions (all optional, default off):
    channel "tail_lift" (patrick, degrees)  hinges the tail up (+) or down (-); "tail_wag" swings it sideways
  EP07 additions (all optional, default off):
    props_pose.hop    {prop: [[t, dur, [x,y,z] from, [x,y,z] to, height, yaw, flips]]}  ballistic jump of a free prop (the shrimp)
    props_pose.splash [[t, [x, y], strength]]    drops thrown up from the sink's water surface (t may be negative: already flying at 0)
  EP08 additions (all optional, default off):
    extras "uv" {"prop", "origin", "dir", "spot"}  which prop carries the UV light (default: the desk lamp of EP01)
    lights "party_a" / "party_b"                   the two halves of the string lights (bulbs and their glow)
"""
import math
import random

from mathutils import Euler, Matrix, Quaternion, Vector

from characters import Ry, Rz, Tr, frame_from


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, e):
    if isinstance(a, dict):
        return {k: lerp(a[k], b[k], e) for k in a}
    if isinstance(a, (list, tuple)):
        return [x + (y - x) * e for x, y in zip(a, b)]
    return a + (b - a) * e


def channel(keys, t, default):
    if not keys:
        return default
    v = keys[0][1]
    for k in keys:
        kt, kv = k[0], k[1]
        d = k[2] if len(k) > 2 else 0.35
        if t >= kt:
            v = kv
        elif t > kt - d:
            v = lerp(v, kv, ease((t - (kt - d)) / d))
            break
        else:
            break
    return v


def blend_M(M0, M1, e):
    q0, q1 = M0.to_quaternion(), M1.to_quaternion()
    if q0.dot(q1) < 0:
        q1 = -q1
    M = q0.slerp(q1, e).to_matrix().to_4x4()
    M.translation = M0.translation.lerp(M1.translation, e)
    return M


def eul(rot):
    return Euler([math.radians(a) for a in rot], "XYZ")


def place(pos, yaw, rot=None):
    M = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    return M @ eul(rot).to_matrix().to_4x4() if rot else M


def pose_M(k):
    """{"pos", "yaw", "rot"?} -> matrix"""
    return place(k["pos"], k.get("yaw", 0.0), k.get("rot"))


class Blinks:
    def __init__(self, scripted, seed, lo, hi, dur):
        r = random.Random(seed)
        self.ev = [(t, d) for t, d in scripted]
        t = r.uniform(0.6, 2.0)
        while t < 95:
            if all(abs(t - s) > 0.9 for s, _ in scripted):
                self.ev.append((t, dur))
            t += r.uniform(lo, hi)

    def __call__(self, t):
        v = 0.0
        for s, d in self.ev:
            if s <= t <= s + d:
                x = (t - s) / d
                v = max(v, ease(x / 0.35) if x < 0.35 else 1.0 if x < 0.45 else 1 - ease((x - 0.45) / 0.55))
        return v


class Performance:
    def __init__(self, tl, setcfg, S, pat, bear, guests=None):
        self.tl, self.cfg, self.S = tl, setcfg, S
        self.guests = guests or {}
        self.fps = tl["fps"]
        self.rigs = {"patrick": pat, "bear": bear}
        A = tl["acting"]
        self.A = A
        self.blink = {
            "patrick": Blinks([(k[0], k[1]) for k in A["patrick"].get("blinks", [])], 3, 2.2, 4.6, 0.16),
            "bear": Blinks([(k[0], k[1]) for k in A["bear"].get("blinks", [])], 9, 4.0, 7.5, 0.3),
        }
        self.mouth = tl["mouth"]
        self.B = {"patrick": {}, "bear": {}}
        self.handM = {}
        # props: world matrices + attachment state
        P = setcfg["props"]
        fr = setcfg["fridge"]
        self.fridge_M = S["fridge_M"]
        self.fdim = S["fridge_dim"]
        self.door_angle = 0.0
        self.propM = {name: pose_M(P[name]) for name in ("glass", "uvlamp")}
        self.propM["bottle"] = self.door_M(0.0) @ Matrix.Translation(fr["bottle_in_door"])
        self.paths = A.get("paths", {})
        for name in S["props"]:
            if name in self.propM or name in ("fridge_door", "dimmer_knob", "menu_L", "menu_R", "register"):
                continue
            if name in self.paths:
                self.propM[name] = pose_M(channel(self.paths[name], 0.0, None))
            elif name in P:
                self.propM[name] = pose_M(P[name])
        self.init_attach = dict(setcfg.get("extras", {}).get("attach", {}))
        self.attach = {}  # prop -> (parent key, offset)
        self.settle = {}  # prop -> (t0, M_from, M_to)
        self.events = sorted([(e[0], name, e[1], e[2] if len(e) > 2 else None, e[3] if len(e) > 3 else {})
                              for name, evs in A.get("props", {}).items() for e in evs], key=lambda x: x[0])
        self.snap = {}  # prop -> (t0, dur, offset_from): grab that settles the prop into its grip
        self.ev_i = 0
        self.grips = {k: (Matrix.Translation(v["pos"]) @ eul(v["rot"]).to_matrix().to_4x4()) for k, v in setcfg["grips"].items()}
        self.from_path = {}  # prop -> (t0, M_from, dur): blend back onto its swim path after a release
        PP = A.get("props_pose", {})
        self.moves = PP.get("move", {})
        self.visible = PP.get("visible", {})
        self.stack_keys = PP.get("stack", [])
        self.att_anim = PP.get("attach_anim", {})
        self.buzz = PP.get("buzz", [])
        self.targets = {"patrick": {}, "bear": {}}
        for name in self.moves:
            self.propM[name] = pose_M(channel(self.moves[name], 0.0, None))
        # ripples on the tank water: [t0, t1, emitter, interval, strength]
        self.rip_ev = []
        for r in A.get("ripples", []):
            t, iv = r[0], r[3]
            while t < r[1] - 1e-6:
                self.rip_ev.append([t, r[2], r[4] if len(r) > 4 else 1.0, None])
                t += iv
        self.rip_ev.sort(key=lambda e: e[0])

    # ------------------------------------------------------------ helpers
    def crank_M(self, t):
        """EP05: world matrix of the grinder crank (origin on the spindle top)."""
        G = self.S["grinder"]
        rev = channel(self.A["props_pose"].get("crank", []), t, 0.0)
        return self.propM["grinder"] @ Tr(G["axis"][0], G["axis"][1], G["H"]) @ Rz(-360.0 * rev)

    def door_M(self, ang):
        w, d = self.fdim["w"], self.fdim["d"]
        return self.fridge_M @ Tr(w / 2, -d / 2, 0) @ Rz(ang)

    def menu_Ms(self, t):
        k = channel(self.A["props_pose"]["menu"], t, None)
        M = Matrix.Translation(k["pos"]) @ eul(k["rot"]).to_matrix().to_4x4()
        MR = M @ Ry(-178 * k["close"])
        return M, MR

    def root_M(self, who, t):
        base = self.cfg["characters"][who]
        r = channel(self.A[who].get("root", []), t, {"pos": base["pos"], "yaw": base["yaw"]})
        return place(r["pos"], r["yaw"])

    def target(self, who, side, tg, t, rootM):
        """-> (position Vector, Quaternion | None)"""
        B = self.B[who]
        if isinstance(tg, str):
            if tg == "rest":
                return Vector(self.cfg["anchors"][f"{'pat' if who == 'patrick' else 'bear'}_rest_{side}"]), None
            if tg == "home":
                return rootM @ Vector(self.cfg["home"][who][side]), None
            if tg.startswith("prop:"):
                name = tg[5:]
                grip = self.grips[name]  # "bowl" or a named grip such as "bowl@pull"
                name = name.split("@")[0]
                M = (self.crank_M(t) if name == "grinder_crank" else self.propM[name]) @ grip
                return M.translation.copy(), M.to_quaternion()
            if tg == "fridge_handle":
                w, h = self.fdim["w"], self.fdim["h"]
                M = self.door_M(self.door_angle) @ Tr(-w + 0.05, -0.095, h / 2)
                return M.translation.copy(), M.to_quaternion()
            if tg == "dimmer":
                M = self.dimmer_M @ self.grips["dimmer"]
                return M.translation.copy(), M.to_quaternion()
            if tg in ("menu_L", "menu_R"):
                M, MR = self.menu_Ms(t)
                p = (M @ Vector((-0.235, -0.02, 0.0))) if tg == "menu_L" else (MR @ Vector((0.235, -0.02, 0.0)))
                return p, None
            return Vector(self.cfg["anchors"][tg]), None
        if "other" in tg:
            M = self.B[tg["other"]][tg["bone"]]
            return M @ Vector(tg.get("off", (0, 0, 0))), (None if "rot" not in tg else (M.to_quaternion() @ eul(tg["rot"]).to_quaternion()))
        if "bone" in tg:
            M = B.get(tg["bone"])
            if M is None:
                return rootM @ Vector(self.cfg["home"][who][side]), None
            return M @ Vector(tg.get("off", (0, 0, 0))), None
        if "world" in tg:
            return Vector(tg["world"]), (eul(tg["rot"]).to_quaternion() if "rot" in tg else None)
        if "body" in tg:
            return rootM @ Vector(tg["body"]), (None if "rot" not in tg else (rootM.to_quaternion() @ eul(tg["rot"]).to_quaternion()))
        if "other" in tg:
            M = self.B[tg["other"]][tg["bone"]]
            return M @ Vector(tg.get("off", (0, 0, 0))), (None if "rot" not in tg else (M.to_quaternion() @ eul(tg["rot"]).to_quaternion()))
        if "carry" in tg:
            name = tg["carry"]
            Mp = Matrix.Translation(tg["pos"]) @ eul(tg.get("rot", (0, 0, 0))).to_matrix().to_4x4()
            if tg.get("space") == "self":
                Mp = rootM @ Mp
            elif tg.get("space") == "head":
                Mp = self.B[who].get("head", rootM) @ Mp
            att = self.attach.get(name)
            off = att[1] if att else self.grips[name].inverted()
            Hm = Mp @ off.inverted()
            return Hm.translation.copy(), Hm.to_quaternion()
        raise ValueError(tg)

    def auto_q(self, who, side, pos, rootM):
        B = self.B[who]
        S = B.get(f"upper_{side}")
        sp = S.translation if S is not None else rootM.translation
        up = rootM.to_3x3().col[2]
        return frame_from(pos, pos - sp, up).to_quaternion()

    def hand(self, who, side, t, rootM):
        keys = self.A[who].get("hands", {}).get(side, [[0.0, "rest"]])
        cur = None
        for i, k in enumerate(keys):
            kt, tg = k[0], k[1]
            d = k[2] if len(k) > 2 else 0.4
            if t >= kt:
                cur = (tg, None)
            elif t > kt - d:
                cur = (cur[0] if cur else tg, (tg, ease((t - (kt - d)) / d)))
                break
            else:
                break
        if cur is None:
            cur = (keys[0][1], None)
        p0, q0 = self.target(who, side, cur[0], t, rootM)
        self.targets[who][side] = p0
        q0 = q0 or self.auto_q(who, side, p0, rootM)
        if cur[1] is None:
            return p0, q0
        p1, q1 = self.target(who, side, cur[1][0], t, rootM)
        self.targets[who][side] = p0.lerp(p1, cur[1][1])
        q1 = q1 or self.auto_q(who, side, p1, rootM)
        e = cur[1][1]
        if q0.dot(q1) < 0:
            q1 = -q1
        return p0.lerp(p1, e), q0.slerp(q1, e)

    def chans(self, who, t):
        C = self.A[who].get("channels", {})
        ch = {k: channel(v, t, 0.0) for k, v in C.items()}
        f = min(int(round(t * self.fps)), len(self.mouth[who]) - 1)
        m = self.mouth[who][f]
        ch["mouth"] = max(m, ch.pop("mouth_open", 0.0))
        base_lid = ch.get("lid", 0.12 if who == "patrick" else 0.35)
        ch["lid"] = base_lid + (1 - base_lid) * self.blink[who](t)
        ch["breath"] = math.sin(2 * math.pi * t / (3.6 if who == "patrick" else 4.8))
        hp, hy, hr = ch.get("head", [0, 0, 0])
        # speech adds a small, restrained head motion driven by the actual audio
        mm = sum(self.mouth[who][max(0, f - k)] for k in range(6)) / 6
        ch["head"] = (hp + (2.2 if who == "patrick" else 1.4) * mm, hy, hr)
        ch["tail"] = 3 * math.sin(2 * math.pi * t / 5.3) + ch.pop("tail_wag", 0.0)
        if ch.get("stride", 0.0) > 1e-4:
            per = self.A[who].get("stride_period", 0.55 if who == "patrick" else 1.1)
            ph = 2 * math.pi * t / per
            ch["stride_ph"] = ph
            bob = ch["stride"] * abs(math.sin(ph)) * (0.018 if who == "patrick" else 0.025)
            ch["dip"] = ch.get("dip", 0.0) + bob
            ch["bob"] = bob
            ch["sway"] = ch.get("sway", 0.0) + ch["stride"] * (5 if who == "patrick" else 3) * math.sin(ph)
        if who == "bear":
            tap = 0.0
            for ev in self.A["bear"].get("taps", []):
                t0, n, iv = ev[0], ev[1], ev[2]
                if t0 <= t <= t0 + n * iv:
                    x = ((t - t0) / iv) % 1.0
                    tap = math.sin(math.pi * x) ** 2
            ch["tap_R"] = tap
        return ch

    # ------------------------------------------------------------ main
    def evaluate(self, f):
        t = f / self.fps
        A = self.A
        out = {}
        # door & dimmer first (targets depend on them)
        self.door_angle = channel(A["props_pose"].get("fridge_door", []), t, 0.0)
        dial = channel(A["props_pose"].get("dimmer", []), t, 0.0)
        self.dimmer_M = self.S["dimmer_M"]
        out[self.S["props"]["fridge_door"]] = self.door_M(self.door_angle)
        out[self.S["props"]["dimmer_knob"]] = self.dimmer_M @ Rz(-dial)
        menuM, menuR = self.menu_Ms(t)
        out[self.S["props"]["menu_L"]] = menuM
        out[self.S["props"]["menu_R"]] = menuR
        for name in self.paths:
            if name not in self.attach and name not in self.from_path:
                self.propM[name] = self.path_M(name, t)
        for name, keys in self.moves.items():
            # a keyed move drives the prop whenever it is free and no later release is settling it
            last = max([k[0] for k in keys if k[0] <= t + 1e-6] or [-1.0])
            if name in self.attach or (name in self.settle and self.settle[name][0] > last):
                continue
            self.settle.pop(name, None)
            self.propM[name] = pose_M(channel(keys, t, None))

        for name, hops in A["props_pose"].get("hop", {}).items():
            for t0, d, p0, p1, hh, yaw, flips in hops:
                if name not in self.attach and t0 <= t <= t0 + d:
                    x = (t - t0) / d
                    p = Vector(p0).lerp(Vector(p1), x) + Vector((0, 0, 4 * hh * x * (1 - x)))
                    self.settle.pop(name, None)
                    self.propM[name] = place(p, yaw, [360 * flips * x + 35 * math.cos(math.pi * x), 18 * math.sin(40 * (t - t0)), 0])

        for who in ("patrick", "bear"):
            rootM = self.root_M(who, t)
            ch = self.chans(who, t)
            hands = {s: self.hand(who, s, t, rootM) for s in "LR"}
            parts, B = self.rigs[who].pose(rootM, ch, hands)
            self.B[who] = B
            for ob, M in parts:
                out[ob] = M
        for gid, rig in self.guests.items():
            G = A.get("guests", {}).get(gid, {})
            r = channel(G.get("root", []), t, None)
            gch = {k: channel(v, t, 0.0) for k, v in G.get("channels", {}).items()}
            ph = (sum(map(ord, gid)) % 13) * 0.61
            jo = channel(G.get("jostle", []), t, 0.0)
            gch["sway"] = gch.get("sway", 0.0) + 2.0 * math.sin(2 * math.pi * t / 4.1 + ph) + jo * 7 * math.sin(2 * math.pi * 1.35 * t + ph)
            gch["bob"] = gch.get("bob", 0.0) + jo * 0.02 * abs(math.sin(2 * math.pi * 1.1 * t + ph))
            hp, hy, hr = gch.get("head", [0, 0, 0])
            gch["head"] = (hp, hy + 4 * math.sin(2 * math.pi * t / 5.7 + ph) * (1 - min(1, abs(hp) / 15)), hr)
            if gch.get("stride", 0.0) > 1e-4:
                gch["stride_ph"] = 2 * math.pi * t / G.get("stride_period", 0.7)
                gch["bob"] += gch["stride"] * 0.02 * abs(math.sin(gch["stride_ph"]))
            gpos = r["pos"] if r else rig.home["pos"]
            gyaw = r["yaw"] if r else rig.home["yaw"]
            parts, GB = rig.pose(place(gpos, gyaw), gch)
            for ob, M in parts:
                out[ob] = M
        for name, a in list(self.init_attach.items()):  # props that start in a pocket, on a hook, ...
            off = Matrix.Translation(a["pos"]) @ eul(a.get("rot", (0, 0, 0))).to_matrix().to_4x4()
            self.attach[name] = (a["parent"], off)
            self.propM[name] = self.parent_M(a["parent"]) @ off
            del self.init_attach[name]

        # prop events at this frame
        while self.ev_i < len(self.events) and self.events[self.ev_i][0] <= t + 1e-6:
            _, name, kind, arg, opt = self.events[self.ev_i]
            if kind == "grab":
                P = self.parent_M(arg)
                self.attach[name] = (arg, P.inverted() @ self.propM[name])
                if opt.get("snap"):
                    self.snap[name] = (t, opt["snap"], self.attach[name][1])
                    self.attach[name] = (arg, self.grips[opt.get("grip", name)].inverted())
                self.settle.pop(name, None)
                self.from_path.pop(name, None)
            elif kind == "release" and arg and "path" in arg:
                self.attach.pop(name, None)
                self.from_path[name] = (t, self.propM[name].copy(), arg["path"])
            elif kind == "release" and arg and "place" in arg:
                self.attach.pop(name, None)
                self.settle[name] = (t, self.propM[name].copy(), pose_M(arg["place"]), max(1e-4, arg.get("dur", 0.12)))
            elif kind == "release":
                self.attach.pop(name, None)
                M0 = self.propM[name].copy()
                loc = M0.translation.copy()
                if arg and "z" in arg:
                    loc.z = arg["z"]
                fwd = M0.to_3x3() @ Vector((0, 1, 0))
                yaw = math.degrees(math.atan2(-fwd.x, fwd.y))
                self.settle[name] = (t, M0, place(loc, yaw), 0.12)
            self.ev_i += 1
        for name in self.propM:
            if name in self.attach:
                key, off = self.attach[name]
                if name in self.snap:
                    t0, sd, off0 = self.snap[name]
                    off = blend_M(off0, off, ease((t - t0) / sd))
                self.propM[name] = self.parent_M(key) @ off
                if name in self.att_anim:
                    k = channel(self.att_anim[name], t, None)
                    self.propM[name] = self.propM[name] @ Matrix.Translation(k["pos"]) @ eul(k.get("rot", (0, 0, 0))).to_matrix().to_4x4()
            elif name in self.settle:
                t0, M0, M1, sd = self.settle[name]
                self.propM[name] = blend_M(M0, M1, ease((t - t0) / sd))
            elif name in self.from_path:
                t0, M0, sd = self.from_path[name]
                e = ease((t - t0) / sd)
                self.propM[name] = blend_M(M0, self.path_M(name, t), e)
                if e >= 1:
                    del self.from_path[name]
            M = self.propM[name]
            if name in self.visible and channel(self.visible[name], t, 1.0) < 0.5:
                M = M @ Matrix.Diagonal((0, 0, 0, 1))
            out[self.S["props"][name]] = M
        if self.S.get("stack"):
            st = self.cfg["extras"]["tasting"]["stack"]
            n = channel(self.stack_keys, t, 0)
            for i, ob in enumerate(self.S["stack"]):
                # a hand-made stack: each plate slightly off-centre and turned
                jx, jy, jr = math.sin(i * 2.3) * 0.0025, math.cos(i * 1.7) * 0.0025, 9 * math.sin(i * 1.3)
                M = place((st["pos"][0] + jx, st["pos"][1] + jy, st["pos"][2] + i * st["pitch"]), jr)
                out[ob] = M if i < n else M @ Matrix.Diagonal((0, 0, 0, 1))

        if self.S.get("drops"):
            self.splashes(t, out)

        if self.S.get("grinder"):
            G = self.S["grinder"]
            PPg = A["props_pose"]
            GM = self.propM["grinder"]
            out[G["crank"]] = self.crank_M(t)
            flow = channel(PPg.get("grounds", []), t, 0.0)
            sx, sy, sz = G["spout"]
            cx, cy, cz = G["cup"]
            lv = channel(PPg.get("pile", []), t, 0.0)
            top = cz + 0.004 + 0.022 * lv
            n = len(G["grains"])
            for i, ob in enumerate(G["grains"]):
                ph = (t * 1.7 + i / n + 0.37 * math.sin(i * 2.1)) % 1.0
                z = sz - ph * ph * (sz - top)
                M = GM @ Tr(sx + 0.004 * math.sin(i * 1.9), sy + 0.004 * math.cos(i * 2.7) - 0.008 * ph, z)
                k = 1.0 if flow > 0.02 and ph < flow + 0.02 else 0.0
                out[ob] = M @ Matrix.Diagonal((k, k, k, 1))
            k = 1.0 if lv > 0.01 else 0.0
            out[G["pile"]] = GM @ Tr(cx, cy, cz + 0.004 + 0.011 * lv) @ Matrix.Diagonal((k, k, k * max(lv, 0.05), 1))

        # register screen state (inactive screens scaled to zero)
        state = channel(A["props_pose"].get("screen", []), t, "idle")
        regM = self.S["register_M"]
        if self.buzz:
            amp = 0.0
            for t0, d in self.buzz:
                if t0 <= t <= t0 + d:
                    amp = max(amp, max(0.0, 1 - (t - t0) / d) ** 0.7)
            # a phone-style buzz: fast small yaw/roll wobble about the foot of the stand
            regM = regM @ Rz(3.2 * amp * math.sin(2 * math.pi * 31 * t)) @ Ry(1.6 * amp * math.sin(2 * math.pi * 27 * t + 1.0)) \
                @ Tr(0.003 * amp * math.sin(2 * math.pi * 37 * t), 0, 0)
            out[self.S["props"]["register"]] = regM
        for name, ob in self.S["screens"].items():
            M = regM @ Tr(0, 0, 0.2) @ Matrix.Rotation(math.radians(30), 4, "X") @ Tr(0, 0.0102, 0)
            if name != (state if isinstance(state, str) else "idle"):
                M = M @ Matrix.Diagonal((0, 0, 0, 1))
            out[ob] = M

        # lights + UV
        L = {k: channel(v, t, 1.0) for k, v in A.get("lights", {}).items()}
        uv = channel(A.get("uv", []), t, 0.0)
        U = self.cfg.get("extras", {}).get("uv", {})
        lamp = self.propM[U.get("prop", "uvlamp")]
        beam_o = lamp @ Vector(U.get("origin", (0, 0, 0.085)))
        beam_d = (lamp.to_3x3() @ Vector(U.get("dir", (0, 0, -1)))).normalized()
        spotM = lamp @ Tr(0, 0, 0.08)
        if "prop" in U:  # EP08 torch: the spot shines along the prop's +Y
            spotM = lamp @ Tr(*U["origin"]) @ Matrix.Rotation(math.radians(90), 4, "X")
        out[self.S["lights"]["uv_spot"]] = spotM
        vals = dict(lights=L, uv=uv, beam_o=tuple(beam_o), beam_d=tuple(beam_d))

        if self.S.get("ripples"):
            vals["ripple_alpha"] = self.ripples(t, out)
        hd = self.B["patrick"]["head"]
        vals["track"] = {"bill": tuple(hd @ Vector((0, 0.36, -0.05))), "eye": tuple(hd @ Vector((0.088, 0.135, 0.04))),
                         "head": tuple(hd.translation)}
        for name in self.paths:
            vals["track"][name] = tuple(self.propM[name].translation)
        if "spoon" in self.propM:
            vals["track"]["spoon"] = tuple(self.propM["spoon"].translation)
            vals["track"]["mouth"] = tuple(hd @ Vector((0, 0.3, -0.055)))
        cam = self.camera(t)
        return out, vals, cam

    def path_M(self, name, t):
        """Swim path (world keys) plus a gentle idle: small yaw sway and bob, different per animal."""
        k = channel(self.paths[name], t, None)
        ph = (sum(map(ord, name)) % 17) * 0.37
        M = pose_M(k)
        return M @ Matrix.Rotation(math.radians(4 * math.sin(2.3 * t + ph)), 4, "Z") @ Matrix.Translation((0, 0, 0.0015 * math.sin(1.7 * t + ph)))

    def splashes(self, t, out):
        """EP07: ballistic drops; every event takes the next slice of the pool. A drop vanishes when it falls back to the water
        inside the sink, or to the bar top outside it."""
        pool, tk = self.S["drops"], self.S["tank"]
        n = 16
        (cx, cy), (w, d, _) = tk["center"], tk["size"]
        hide = Matrix.Diagonal((0, 0, 0, 1))
        for ob in pool:
            out[ob] = hide
        for i, (t0, at, s) in enumerate(self.A["props_pose"].get("splash", [])):
            a = t - t0
            if not 0 <= a < 0.9:
                continue
            r = random.Random(700 + i)
            for k in range(n):
                ang, v, up = r.uniform(0, 2 * math.pi), r.uniform(0.15, 0.6) * s, r.uniform(0.9, 2.1) * math.sqrt(s)
                x, y = at[0] + math.cos(ang) * (0.02 + v * a), at[1] + math.sin(ang) * (0.02 + v * a)
                z = tk["top"] + up * a - 4.9 * a * a
                inside = abs(x - cx) < w / 2 and abs(y - cy) < d / 2
                if z > (tk["top"] if inside else tk["z0"] + 0.005):
                    out[pool[(i * n + k) % len(pool)]] = Tr(x, y, z)

    def ripple_src(self, emitter):
        if emitter == "head":
            return self.B["patrick"]["head"].translation
        if emitter == "bill":
            return self.B["patrick"]["head"] @ Vector((0, 0.2, -0.05))
        if isinstance(emitter, str) and emitter.startswith("prop:"):
            return self.propM[emitter[5:]].translation
        return Vector((emitter[0], emitter[1], 0))

    def ripples(self, t, out):
        """Expanding rings on the water surface; a pool of objects is reused round-robin."""
        tk = self.S["tank"]
        pool = self.S["ripples"]
        life = 1.7
        w, d, _ = tk["size"]
        cx, cy = tk["center"]
        rmax = tk.get("ring", 0.13)  # EP07: smaller rings that stay inside the bar sink
        mg = rmax + 0.012 if "ring" in tk else 0.03
        for ob in pool:
            out[ob] = Matrix.Diagonal((0, 0, 0, 1))
        alphas = [0.0] * len(pool)
        for i, e in enumerate(self.rip_ev):
            if e[0] > t + 1e-6:
                break
            if e[3] is None:
                p = self.ripple_src(e[1])
                e[3] = (min(cx + w / 2 - mg, max(cx - w / 2 + mg, p.x)), min(cy + d / 2 - mg, max(cy - d / 2 + mg, p.y)))
            x = (t - e[0]) / life
            if x >= 1:
                continue
            r = 0.012 + rmax * (1 - (1 - x) ** 2)
            k = i % len(pool)
            out[pool[k]] = Matrix.Translation((e[3][0], e[3][1], tk["top"] + 0.0015)) @ Matrix.Diagonal((r, r, 1, 1))
            alphas[k] = 0.5 * e[2] * (1 - x) ** 1.5
        return alphas

    def parent_M(self, key):
        if key == "fridge_door":
            return self.door_M(self.door_angle)
        if key.startswith("prop:"):
            return self.propM[key[5:]]
        who, part = key.split(".")
        return self.B[who][f"hand_{part}" if part in ("L", "R") else part]

    def focus_point(self, name):
        if isinstance(name, list):
            return Vector(name)
        if name == "patrick_head":
            return self.B["patrick"]["head"] @ Vector((0, 0.12, 0.03))
        if name == "bear_head":
            return self.B["bear"]["head"] @ Vector((0, 0.2, 0.05))
        if name == "register_screen":
            return self.S["register_M"] @ Vector((0, 0.01, 0.2))
        if name.startswith("prop:"):
            return self.propM[name[5:]].translation + Vector((0, 0, 0.07))
        return Vector((0, 0, 1.5))

    def camera(self, t):
        shots = self.tl["shots"]
        i = max(k for k, s in enumerate(shots) if s[0] <= t + 1e-6)
        s = shots[i]
        t0 = s[0]
        t1 = shots[i + 1][0] if i + 1 < len(shots) else self.tl["duration"]
        preset = dict(self.cfg["cameras"][s[1]])
        opt = s[2] if len(s) > 2 else {}
        preset.update({k: v for k, v in opt.items() if k in ("pos", "look", "lens", "focus", "fstop")})
        pos, look = Vector(preset["pos"]), Vector(preset["look"])
        if "offset" in opt:
            pos += Vector(opt["offset"])
            look += Vector(opt["offset"])
        x = (t - t0) / max(1e-3, t1 - t0)
        push = opt.get("push", 0.025)
        pos = pos.lerp(look, push * x)
        if "drift" in opt:
            pos += Vector(opt["drift"]) * x
        q = (look - pos).to_track_quat("-Z", "Y")
        M = q.to_matrix().to_4x4()
        M.translation = pos
        fp = self.focus_point(preset.get("focus", [0, 0, 1.5]))
        dist = max(0.1, (fp - pos).dot(q @ Vector((0, 0, -1))))
        return dict(M=M, lens=preset["lens"], focus=dist, fstop=preset.get("fstop", 2.8), shot=s[1])
