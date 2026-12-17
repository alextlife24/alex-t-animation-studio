"""EP04 party guests: small, generic low-poly forest animals in party clothes. Same construction as the leads
(rigid faceted parts bound to a few bones) but deliberately simple - they are background, never speak, and have
no hands that grab anything. Local frame: +Y forward, +Z up; root at the hips, feet on the floor at root z - legs.

Kinds: rabbit, fox, raccoon, deer, hedgehog. Accessories: santa / cone hat, scarf, a drink held at the chest.
Channels (all optional): head [pitch, yaw, roll], lean (deg, + = backwards), stride (0..1) + stride_ph, bob.
"""
import math

from mathutils import Matrix, Vector

import lp
from lp import box, cyl, ico, mat, poly_prism

D = math.radians


def Rx(a):
    return Matrix.Rotation(D(a), 4, "X")


def Ry(a):
    return Matrix.Rotation(D(a), 4, "Y")


def Rz(a):
    return Matrix.Rotation(D(a), 4, "Z")


def Tr(*v):
    return Matrix.Translation(v)


FUR = {"rabbit": ("#b9aa98", "#efe7dc"), "fox": ("#c8642a", "#f1e6d6"), "raccoon": ("#7b7a80", "#d9d6d2"),
       "deer": ("#9a6a44", "#e8d6bd"), "hedgehog": ("#6a5340", "#d7b98f")}


class Guest:
    def __init__(self, gid, spec):
        self.id = gid
        self.col = lp.collection("Crowd")
        self.parts = []
        k = spec["kind"]
        s = spec.get("scale", 1.0)
        self.s = s
        self.leg = 0.36 * s
        fur_c, light_c = FUR[k]
        fur = mat(f"g_fur_{k}", spec.get("fur", fur_c), rough=0.9)
        light = mat(f"g_light_{k}", light_c, rough=0.9)
        cloth = mat(f"g_cloth_{gid}", spec["outfit"], rough=0.8)
        eye = mat("g_eye", "#08080a", rough=0.15, spec=0.8)
        hl = lp.emissive("eye_hl", "#ffffff", 3.0)
        nose = mat("g_nose", "#1c1414", rough=0.4)
        c = self.col

        def A(bone, ob):
            self.parts.append((ob, bone))
            return ob

        n = f"g{gid}"
        # body: sweater / dress, a belly patch in the light fur colour
        A("body", ico(f"{n}_body", 1, 2, scale=(0.2 * s, 0.17 * s, 0.3 * s), loc=(0, 0, 0.24 * s), material=cloth, col=c, jitter=0.004))
        A("body", box(f"{n}_hem", (0.36 * s, 0.3 * s, 0.05 * s), (0, 0, 0.02 * s), material=cloth, col=c, bevel=0.01))
        if spec.get("scarf"):
            sc = mat(f"g_scarf_{gid}", spec["scarf"], rough=0.9)
            A("body", cyl(f"{n}_scarf", 0.13 * s, 0.12 * s, h=0.06 * s, verts=8, loc=(0, 0.01, 0.5 * s), material=sc, col=c, jitter=0.003))
            A("body", box(f"{n}_scarf_end", (0.05 * s, 0.02 * s, 0.16 * s), (0.06 * s, 0.13 * s, 0.42 * s), rot=(-8, 0, 6), material=sc, col=c))
        for sd in (-1, 1):
            side = "R" if sd > 0 else "L"
            A(f"leg_{side}", cyl(f"{n}_leg{side}", 0.05 * s, 0.045 * s, h=self.leg, verts=6, loc=(0.09 * s * sd, 0, -self.leg), material=fur, col=c))
            A(f"leg_{side}", ico(f"{n}_foot{side}", 1, 1, scale=(0.06 * s, 0.09 * s, 0.03 * s), loc=(0.09 * s * sd, 0.04 * s, -self.leg), material=fur, col=c))
            # arms hang at the sides; the right one may hold a drink at the chest
            A(f"arm_{side}", cyl(f"{n}_arm{side}", 0.045 * s, 0.04 * s, h=0.3 * s, verts=6, rot=(180, 0, 0), material=cloth, col=c))
            A(f"arm_{side}", ico(f"{n}_paw{side}", 0.045 * s, 1, loc=(0, 0, -0.31 * s), material=fur, col=c))
        if spec.get("drink"):
            g = mat("g_glass", "#dff0f4", rough=0.05, spec=0.9, alpha=0.4)
            wine = mat(f"g_drink_{spec['drink']}", spec["drink"], rough=0.2, spec=0.6)
            A("arm_R", cyl(f"{n}_glass", 0.03 * s, h=0.1 * s, verts=8, loc=(0, 0.05 * s, -0.36 * s), rot=(-62, 0, 0), material=g, col=c, caps=False))
            A("arm_R", cyl(f"{n}_wine", 0.027 * s, h=0.06 * s, verts=8, loc=(0, 0.05 * s, -0.36 * s), rot=(-62, 0, 0), material=wine, col=c))
        # head
        hs = 0.15 * s
        A("head", ico(f"{n}_head", 1, 2, scale=(hs, hs * 1.02, hs * 0.92), material=fur, col=c, jitter=0.004))
        if k == "rabbit":
            A("head", ico(f"{n}_muz", 1, 1, scale=(hs * 0.55, hs * 0.45, hs * 0.4), loc=(0, hs * 0.8, -hs * 0.3), material=light, col=c))
            for sd in (-1, 1):
                A("head", ico(f"{n}_ear{sd}", 1, 1, scale=(hs * 0.22, hs * 0.1, hs * 0.95), loc=(hs * 0.38 * sd, -hs * 0.1, hs * 1.45),
                              rot=(-8, 10 * sd, 0), material=fur, col=c))
                A("head", ico(f"{n}_earin{sd}", 1, 1, scale=(hs * 0.12, hs * 0.05, hs * 0.75), loc=(hs * 0.38 * sd, -hs * 0.02, hs * 1.45),
                              rot=(-8, 10 * sd, 0), material=mat("g_earpink", "#d9a3a0", rough=0.9), col=c))
        elif k in ("fox", "deer"):
            snout = (0.42, 0.55, 0.35) if k == "fox" else (0.45, 0.6, 0.42)
            A("head", ico(f"{n}_muz", 1, 1, scale=(hs * snout[0], hs * snout[1], hs * snout[2]), loc=(0, hs * 0.95, -hs * 0.25), material=light if k == "fox" else fur, col=c))
            for sd in (-1, 1):
                if k == "fox":
                    A("head", poly_prism(f"{n}_ear{sd}", [(-hs * 0.28, 0), (hs * 0.28, 0), (0, hs * 0.7)], 0.03 * s, loc=(hs * 0.55 * sd, -0.01, hs * 0.65),
                                         rot=(90, 0, 0), material=fur, col=c))
                else:
                    A("head", ico(f"{n}_ear{sd}", 1, 1, scale=(hs * 0.42, hs * 0.1, hs * 0.22), loc=(hs * 1.05 * sd, -hs * 0.05, hs * 0.55),
                                  rot=(0, 25 * sd, 0), material=fur, col=c))
        elif k == "raccoon":
            A("head", ico(f"{n}_muz", 1, 1, scale=(hs * 0.45, hs * 0.5, hs * 0.35), loc=(0, hs * 0.85, -hs * 0.3), material=light, col=c))
            A("head", box(f"{n}_mask", (hs * 1.5, hs * 0.2, hs * 0.32), (0, hs * 0.82, hs * 0.12), material=mat("g_mask", "#2a2a2e", rough=0.9), col=c, bevel=0.01))
            for sd in (-1, 1):
                A("head", ico(f"{n}_ear{sd}", 1, 1, scale=(hs * 0.3, hs * 0.1, hs * 0.3), loc=(hs * 0.6 * sd, -hs * 0.05, hs * 0.8), material=fur, col=c))
        elif k == "hedgehog":
            A("head", ico(f"{n}_muz", 1, 1, scale=(hs * 0.4, hs * 0.65, hs * 0.38), loc=(0, hs * 0.9, -hs * 0.25), material=light, col=c))
            spine = mat("g_spines", "#3e3024", rough=0.9)
            for i in range(7):
                a = -60 + i * 20
                A("head", cyl(f"{n}_sp{i}", hs * 0.12, 0.0, h=hs * 0.6, verts=4, loc=(math.sin(D(a)) * hs * 0.7, -hs * 0.45, hs * 0.45 + math.cos(D(a)) * hs * 0.2),
                              rot=(-125, a * 0.6, 0), material=spine, col=c))
        tip = hs * {"rabbit": 1.7, "fox": 1.0, "raccoon": 1.05, "deer": 1.0, "hedgehog": 1.05}[k]
        A("head", ico(f"{n}_nose", 1, 1, scale=(hs * 0.13, hs * 0.1, hs * 0.1),
                      loc=(0, tip if k != "rabbit" else hs * 1.15, -hs * 0.2 if k != "rabbit" else -hs * 0.18), material=nose, col=c))
        for sd in (-1, 1):
            A("head", ico(f"{n}_eye{sd}", 0.02 * s, 1, loc=(hs * 0.42 * sd, hs * 0.78, hs * 0.18), material=eye, col=c))
            A("head", ico(f"{n}_eyehl{sd}", 0.006 * s, 1, loc=(hs * 0.42 * sd + 0.004 * sd, hs * 0.78 + 0.016 * s, hs * 0.18 + 0.008), material=hl, col=c))
        hat = spec.get("hat")
        if hat == "santa":
            red = mat("g_santa", "#b51f27", rough=0.8)
            wht = mat("g_white", "#f2efe8", rough=0.95)
            A("head", cyl(f"{n}_hat", hs * 0.78, 0.0, h=hs * 1.1, verts=8, loc=(0, -hs * 0.05, hs * 0.72), rot=(-14, 0, 8), material=red, col=c, jitter=0.002))
            A("head", cyl(f"{n}_hatrim", hs * 0.82, hs * 0.82, h=hs * 0.18, verts=8, loc=(0, -hs * 0.05, hs * 0.66), material=wht, col=c))
            A("head", ico(f"{n}_hatball", hs * 0.14, 1, loc=(hs * 0.2, -hs * 0.35, hs * 1.72), material=wht, col=c))
        elif hat == "cone":
            gold = mat(f"g_cone_{gid}", spec.get("hat_color", "#d9a63a"), rough=0.5, spec=0.5)
            A("head", cyl(f"{n}_hat", hs * 0.38, 0.0, h=hs * 1.0, verts=7, loc=(hs * 0.15, 0, hs * 0.78), rot=(0, 12, 0), material=gold, col=c))

    def pose(self, rootM, ch):
        s = self.s
        B = {}
        bob = ch.get("bob", 0.0)
        B["root"] = rootM @ Tr(0, 0, bob)
        B["body"] = B["root"] @ Rx(-ch.get("lean", 0.0)) @ Ry(ch.get("sway", 0.0))
        hp, hy, hr = ch.get("head", (0, 0, 0))
        B["head"] = B["body"] @ Tr(0, 0.02 * s, 0.68 * s) @ Rz(hy) @ Rx(hp) @ Ry(hr)
        sw = ch.get("stride", 0.0) * 22 * math.sin(ch.get("stride_ph", 0.0))
        for sd, side in ((-1, "L"), (1, "R")):
            hip = Vector((0.09 * s * sd, 0, 0))
            B[f"leg_{side}"] = B["root"] @ Tr(*hip) @ Rx(sw * sd) @ Tr(*(-hip))
            sh = B["body"] @ Tr(0.2 * s * sd, 0.0, 0.46 * s)
            if side == "R" and ch.get("drink", 0.0) > 0.5:
                B["arm_R"] = sh @ Rx(62) @ Ry(-18)  # glass held up at the chest
            else:
                B[f"arm_{side}"] = sh @ Rx(-sw * sd * 0.8) @ Ry(8 * sd)
        return [(ob, B[b]) for ob, b in self.parts], B
