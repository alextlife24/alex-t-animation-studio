"""Acceptance checks on the delivered MP4 (and the build inputs behind it).

usage: python src/verify.py ep01_no_milk [path/to/final.mp4]
Writes build/<ep>/verify/report.json + contact sheets; exits non-zero if a hard check fails.
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

from common import ROOT, build_dir, episode_dir, load, save, series_cfg

WHISPER_PY = os.environ.get("WHISPER_PYTHON", sys.executable)
# characters that only exist in Simplified Chinese and commonly slip into subtitles
SIMPLIFIED = set("这个们为说时会对发经现进动应间问题来没还过实后东车门见长马鸟鱼鸭兽业务级体验费让论设计谁读写钱银"
                 "给决区网样当总头张专传将层历两单与从众优传华双变块报夺够学宝实属岁带帮广应开张强录忆总愿态"
                 "战户执扩扫护抢担择换据摆数断无旧显术机杀权条来极构标树样桥检楼欢残毕气汉汤沟泪洁浅测济浑"
                 "灭灯灵热爱牵独猎环现电画畅疗盖盘码确礼祸离种积称稳穷窃竞笔节荣药莱获营虑虽补装觉觅规视"
                 "览证识评译试详语误说请读调谈谢贝负贡贫购贸费资赏赔趋跃践车轨转轮软轻较辆辉边达迁过运还这进远")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(mp4):
    r = run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
             "stream=codec_type,codec_name,profile,width,height,r_frame_rate,avg_frame_rate,nb_read_frames,pix_fmt,sample_rate,channels,duration"
             ":format=duration,size", "-of", "json", mp4])
    return json.loads(r.stdout)


def f0(y, sr):
    fr = int(0.04 * sr)
    out = []
    for i in range(0, len(y) - fr, fr // 2):
        x = y[i:i + fr]
        if np.sqrt((x ** 2).mean()) < 0.02:
            continue
        x = x - x.mean()
        ac = np.correlate(x, x, "full")[fr - 1:]
        lo, hi = int(sr / 350), int(sr / 55)
        lag = lo + np.argmax(ac[lo:hi])
        if ac[lag] > 0.3 * ac[0]:
            out.append(sr / lag)
    return float(np.median(out)) if out else 0.0


def norm(s):
    return re.sub(r"[^a-z ]", "", s.lower().replace("-", " ")).split()


def main(ep, mp4=None):
    cfg = series_cfg()
    bd = build_dir(ep)
    ed = episode_dir(ep)
    vd = bd / "verify"
    vd.mkdir(exist_ok=True)
    tl = load(bd / "timeline.json")
    mp4 = mp4 or str(ROOT / "output" / f"{ep}.mp4")
    rep = {"file": mp4, "checks": [], "warnings": []}

    def check(name, ok, detail=""):
        rep["checks"].append({"check": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}  {detail}")

    # ---------------- container / streams
    p = probe(mp4)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    W, H, fps, N = cfg["video"]["width"], cfg["video"]["height"], cfg["video"]["fps"], tl["frames"]
    check("video H.264", v["codec_name"] == "h264", f"{v['codec_name']} {v.get('profile')} {v.get('pix_fmt')}")
    check("resolution 1080x1920", (v["width"], v["height"]) == (W, H), f"{v['width']}x{v['height']}")
    check("30 fps constant", v["r_frame_rate"] == f"{fps}/1" and v["avg_frame_rate"] == f"{fps}/1", f"{v['r_frame_rate']} avg {v['avg_frame_rate']}")
    D = tl["duration"]
    check(f"exactly {N} frames", int(v["nb_read_frames"]) == N, f"{v['nb_read_frames']} frames")
    check(f"video duration {D:.3f} s", abs(float(v["duration"]) - D) < 0.001, v["duration"])
    check("audio AAC", a is not None and a["codec_name"] == "aac", f"{a and a['codec_name']} {a and a['sample_rate']} Hz {a and a['channels']} ch")
    check(f"audio duration ~{D:g} s", a is not None and abs(float(a["duration"]) - D) < 0.05, a and a["duration"])
    check(f"container duration ~{D:g} s", abs(float(p["format"]["duration"]) - D) < 0.05, p["format"]["duration"])
    check("total length 40-45 s (never > 48 s)", 40.0 <= D <= 45.0, f"{D:.2f} s")

    # decode whole file once (catches corrupt packets)
    r = run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "null", "-"])
    check("decodes without errors", r.returncode == 0 and not r.stderr.strip(), r.stderr.strip()[:200])

    # ---------------- audio content
    wav = vd / "final_audio.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    y, sr = sf.read(wav, dtype="float32")
    lu = run(["ffmpeg", "-hide_banner", "-i", mp4, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
    js = json.loads(lu[lu.rindex("{"):lu.rindex("}") + 1])
    check("loudness about -16 LUFS", abs(float(js["input_i"]) + 16) < 1.5, f"{js['input_i']} LUFS, TP {js['input_tp']} dBTP")
    check("true peak <= -1.5 dBTP", float(js["input_tp"]) <= -1.5, js["input_tp"])

    def rms_db(t0, t1):
        seg = y[int(t0 * sr):int(t1 * sr)]
        return float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9))
    lines = tl["lines"]
    script = load(ed / "script.json")
    sil = [tuple(x) for x in tl["sound"].get("silences", [])]
    if not sil and ep.startswith("ep01"):  # EP01: the beat after L09
        sil = [(lines[i]["end"] + 0.3, lines[i + 1]["start"] - 0.3) for i, ln in enumerate(lines[:-1]) if ln["id"] == "L09"]
    speech = np.mean([rms_db(l["start"], l["end"]) for l in lines])
    for s0, s1 in sil:
        quiet = rms_db(s0, s1)
        check(f"silence {s0:.1f}-{s1:.1f}s is quiet (room/hum only)", speech - quiet > 18, f"speech {speech:.1f} dB vs silence {quiet:.1f} dB")

    # ASR on the delivered audio
    asr_p = vd / "asr.json"
    r = run([WHISPER_PY, str(ROOT / "src" / "asr_check.py"), str(wav), str(asr_p)])
    if r.returncode != 0:
        check("speech recognition ran", False, r.stderr[-300:])
    else:
        words = [w for s in load(asr_p) for w in s["words"]]
        missing = []
        # Whisper stretches a word's START back across the pause before it, so each word is given to the line
        # its END falls in (EP04 lines are only ~0.3 s apart; a +-0.5 s window around the midpoint mixed neighbours)
        # EP06: a word that ends in the gap between two lines (Whisper also runs a line's last word a little long) goes to
        # the line its interval overlaps most, not to the next line, which has not started yet
        def owner(w):
            if not any(ln["start"] <= w["e"] <= ln["end"] for ln in lines):
                ov, lid = max((min(w["e"], ln["end"]) - max(w["s"], ln["start"]), ln["id"]) for ln in lines)
                if ov > 0:
                    return lid
            best, bd_ = None, 1e9
            for ln in lines:
                d = 0.0 if ln["start"] - 0.05 <= w["e"] <= ln["end"] + 0.2 else min(abs(w["e"] - ln["start"]), abs(w["e"] - ln["end"]))
                if d < bd_:
                    best, bd_ = ln["id"], d
            return best if bd_ <= 0.5 else None
        own = [owner(w) for w in words]
        for ln in lines:
            ws = [w for w, o in zip(words, own) if o == ln["id"]]
            heard = " ".join(norm(" ".join(w["w"] for w in ws)))
            want = " ".join(norm(ln["en"]))
            ratio = difflib.SequenceMatcher(None, heard, want).ratio()
            ok = ratio >= 0.75
            if not ok:
                missing.append(f"{ln['id']}: heard '{heard}' want '{want}' ({ratio:.2f})")
            rep.setdefault("asr", []).append({"id": ln["id"], "heard": heard, "ratio": round(ratio, 2)})
        check(f"all {len(lines)} lines heard complete at their times (Whisper)", not missing, "; ".join(missing))
        # anything spoken outside dialogue windows = stray/duplicated speech
        # Whisper sometimes stretches a word's timestamp across a silence or hallucinates a token ("You") over
        # near-silence; a stray only counts if the isolated dialogue stem actually carries sound under it
        ds, dsr = sf.read(bd / "stems" / "dialogue.wav", dtype="float32")
        ds = ds.mean(1) if ds.ndim > 1 else ds

        def voiced(w):
            seg = ds[int(w["s"] * dsr):int(max(w["e"], w["s"] + 0.05) * dsr)]
            return len(seg) and 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9) > -50

        stray = [f"{w['w']}@{w['s']:.1f}s" for w in words
                 if not any(l["start"] - 0.6 <= (w["s"] + w["e"]) / 2 <= l["end"] + 0.6 for l in lines) and voiced(w)]
        check("no speech outside scripted lines", len(stray) <= 1, " ".join(stray))

    # dialogue integrity from the stems/lines
    ov = [f"{a['id']}/{b['id']}" for a, b in zip(lines, lines[1:]) if b["start"] < a["end"]]
    check("no overlapping lines", not ov, ",".join(ov))
    clipped = []
    for ln in lines:
        yy, ss = sf.read(ln["wav"], dtype="float32")
        if np.abs(yy[-int(0.03 * ss):]).max() > 0.05 or np.abs(yy[:int(0.01 * ss)]).max() > 0.05:
            clipped.append(ln["id"])
    check("no truncated line audio (clean head/tail)", not clipped, ",".join(clipped))
    pitches = {}
    for ln in lines:
        yy, ss = sf.read(ln["wav"], dtype="float32")
        pitches.setdefault(ln["who"], []).append(f0(yy, ss))
    pb, pp = np.array(pitches["bear"]), np.array(pitches["patrick"])
    check("voices never swap (every Bear line lower than every Patrick line)", pb.max() < pp.min(),
          f"bear f0 {pb.min():.0f}-{pb.max():.0f} Hz, patrick f0 {pp.min():.0f}-{pp.max():.0f} Hz")
    check("only two speaking characters", set(l["who"] for l in lines) == {"bear", "patrick"}, str(sorted(set(l["who"] for l in lines))))

    # ---------------- subtitles
    ass = (ed / "subtitles.zh-Hant.ass").read_text(encoding="utf-8-sig")
    events = [l.split(",", 9)[9] for l in ass.splitlines() if l.startswith("Dialogue:")]
    texts = [re.sub(r"\{[^}]*\}", "", e) for e in events]
    from timeline import subtitle_events
    expected = [e[2] for e in subtitle_events(lines, tl.get("manager", []))]
    check("subtitle text matches script exactly", texts == expected, "")
    simp = sorted({c for t in texts for c in t if c in SIMPLIFIED})
    big5 = sorted({c for t in texts for c in t if not _big5(c)})
    check("no Simplified-only characters", not simp and not big5, f"simplified {simp} non-Big5 {big5}")
    font = ImageFont.truetype(cfg["fonts"]["ui_cjk_file"], cfg["layout"]["subtitle_font_size"])
    widest = max(font.getlength(part) for t in texts for part in t.split("\\N"))
    check("every subtitle line fits inside safe margins", widest <= W - 2 * 90, f"widest {widest:.0f}px of {W - 180}px")
    check("max two subtitle lines", all(t.count("\\N") <= 1 for t in texts), "")
    rep["subtitles"] = texts

    # ---------------- EP04 retention / pacing
    hook = tl.get("hook")
    if hook is not None:
        check("hook title on screen from frame 0", hook["t"][0] == 0.0 and hook["t"][1] >= 2.0, f"{hook['t']}")
    check("first line starts within 1 s", lines[0]["start"] < 1.0, f"{lines[0]['id']} at {lines[0]['start']:.2f} s")
    shots = tl["shots"]
    lens = [((shots[i + 1][0] if i + 1 < len(shots) else D) - sh[0], sh[1], sh[0]) for i, sh in enumerate(shots)]
    longest = max(lens)
    check("longest shot <= 6 s", longest[0] <= 6.0, f"{longest[1]} @ {longest[2]:.2f}s = {longest[0]:.2f}s; "
          f"{len(shots)} shots, shortest {min(lens)[0]:.2f}s, mean {np.mean([l[0] for l in lens]):.2f}s")
    rep["shots"] = [{"t": round(l[2], 2), "name": l[1], "len": round(l[0], 2)} for l in sorted(lens, key=lambda x: x[2])]
    # dead air: from the first line's start to the last line's end, nothing "foreground" happening.
    # foreground = a voice actually sounding (dialogue stem > -45 dBFS in 20 ms frames) or a manager message window
    dst, dsr2 = sf.read(bd / "stems" / "dialogue.wav", dtype="float32")
    dst = dst.mean(1) if dst.ndim > 1 else dst
    hop = int(0.02 * dsr2)
    nfr = len(dst) // hop
    env = np.array([20 * np.log10(np.sqrt(np.mean(dst[i * hop:(i + 1) * hop] ** 2)) + 1e-9) for i in range(nfr)])
    act = env > -45
    for m in tl.get("manager", []):
        act[int(m["t"][0] / 0.02):int(m["t"][1] / 0.02)] = True
    a0, a1 = int(lines[0]["start"] / 0.02), int(lines[-1]["end"] / 0.02)
    gaps, run_ = [], 0
    for i in range(a0, a1):
        if not act[i]:
            run_ += 1
        else:
            if run_:
                gaps.append((run_ * 0.02, (i - run_) * 0.02))
            run_ = 0
    gmax = max(gaps) if gaps else (0.0, 0.0)
    ev = sorted([(l["start"], l["end"], l["id"]) for l in lines] + [(m["t"][0], m["t"][1], m["id"]) for m in tl.get("manager", [])])
    wg = max((b[0] - a[1], a[2], b[2]) for a, b in zip(ev, ev[1:]))
    check("dead air <= 0.4 s (measured voice activity + manager text)", gmax[0] <= 0.4 + 1e-6,
          f"longest {gmax[0]:.2f}s at {gmax[1]:.2f}s; scripted window gap max {wg[0]:.2f}s ({wg[1]}->{wg[2]})")
    rep["dead_air"] = {"measured_max_s": round(gmax[0], 2), "at_s": round(gmax[1], 2), "window_gap_max_s": round(wg[0], 3)}
    # music never fights the dialogue
    mp = bd / "stems" / "music.wav"
    if mp.exists():
        ms, msr = sf.read(mp, dtype="float32")
        ms = ms.mean(1) if ms.ndim > 1 else ms

        def seg_db(x, sr_, t0, t1):
            sg = x[int(t0 * sr_):int(t1 * sr_)]
            return 20 * np.log10(np.sqrt(np.mean(sg ** 2)) + 1e-9)
        diffs = [seg_db(dst, dsr2, l["start"], l["end"]) - seg_db(ms, msr, l["start"], l["end"]) for l in lines]
        check("music sits >= 12 dB under every line", min(diffs) >= 12, f"min {min(diffs):.1f} dB, mean {np.mean(diffs):.1f} dB")

    # ---------------- visual contact sheets
    sheet(mp4, vd / "contact_every3s.jpg", [i * 3 + 1.5 for i in range(int(D // 3))])
    keys = script.get("verify", {}).get("keymoments", [1.0, 7.2, 9.6, 11.9, 19.5, 37.5, 43.5, 48.5, 64.3, 72.3, 74.2, 76.6, 79.3, 81.5, 86.4, 89.6])
    sheet(mp4, vd / "contact_keymoments.jpg", keys)
    save(vd / "report.json", rep)
    bad = [c for c in rep["checks"] if not c["ok"]]
    print(f"\n{len(rep['checks']) - len(bad)}/{len(rep['checks'])} checks passed")
    return 1 if bad else 0


def _big5(c):
    try:
        c.encode("big5")
        return True
    except UnicodeEncodeError:
        return False


def sheet(mp4, out, times, cols=6, w=270):
    h = int(w * 16 / 9)
    ims = []
    tmp = out.parent / "_f.png"
    for t in times:
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-vf", f"scale={w}:{h}", str(tmp)])
        im = Image.open(tmp).convert("RGB")
        ImageDraw.Draw(im).text((6, 6), f"{t:.1f}s", fill=(255, 255, 0))
        ims.append(im)
    rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (cols * w, rows * h))
    for i, im in enumerate(ims):
        S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out, quality=88)
    tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "ep06_tail_lunchbox", sys.argv[2] if len(sys.argv) > 2 else None))
