"""Menulis story.json + beats.md untuk 'Dua Petani - Agus dan Rozak'.
Jalankan dari folder proyek (berisi words.json, cast.json):  python make_story.py
Perubahan staging dilakukan di file ini, bukan di story.json hasil generate.
ENGINE_EXT=True memakai tambahan engine dari engine_needs.md (set cornFarm, efek insects/cropGrowth, clip plant/inspect, prop hoe/bucket).
"""
import json, os, re, math
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
ENGINE_EXT = True
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
NW = [norm(w["w"]) for w in WORDS]
fr = lambda i: round(WORDS[i]["t"] * 30)
shots, beats = [], []
CUE = [0]

def idx(phrase, start=None):
    toks = [norm(t) for t in phrase.split() if norm(t)]
    s = CUE[0] if start is None else start
    for i in range(s, len(NW) - len(toks) + 1):
        if NW[i:i + len(toks)] == toks: return i
    raise SystemExit(f"frasa tidak ditemukan setelah kata {s}: {phrase!r}")

# ---------------------------------------------------------------- look (siang cerah desa)
SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.3, "cloudScale": 1.3, "cloudSeed": 11}
SKY_DIM = {**SKY, "top": "#7d93b0", "horizon": "#bfc9d6", "haze": "#c9d1da", "cloudDark": "#8d99ac", "cloudCover": 0.7}
SKY_GOLD = {"top": "#6f7fb0", "horizon": "#f0b890", "gradientHeight": 0.55, "haze": "#f2c6a0", "hazeHeight": 0.06, "cloudLight": "#ffd9b8", "cloudDark": "#9a7a90", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 4}
DAY = {"sky": SKY, "fog": {"color": "#cfdcf2", "density": 0.0022}, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 3.0, "from": [0.5, 0.62, 0.6], "shadow": True}}}
DIM = {"sky": SKY_DIM, "fog": {"color": "#c0c8d2", "density": 0.0032}, "lights": {"hemi": {"sky": "#c9d2e0", "ground": "#8a8a88", "intensity": 0.95}, "key": {"color": "#e8e4dc", "intensity": 1.9, "from": [0.5, 0.6, 0.6], "shadow": True}}}
GOLD = {"sky": SKY_GOLD, "fog": {"color": "#f0d2b8", "density": 0.0026}, "lights": {"hemi": {"sky": "#e8c8b0", "ground": "#8a6a58", "intensity": 0.9}, "key": {"color": "#ffd2a0", "intensity": 2.6, "from": [0.5, 0.4, 0.7], "shadow": True}}}
def scene(look, over, **params): return dict(set="cornFarm", setParams=params, look=look, lookOverrides=over, shadow={"focus": [0, 0, -10], "extent": 60})
BARE = dict(growth=-1, houses=True)
def FARM(g, look="day", d=0.0, desmo=0, napier=False, rows=True):
    lk = {"day": ("DAY_SUN", DAY), "dim": ("DAY_COOL", DIM), "gold": ("DUSK_MAGENTA", GOLD)}[look]
    return scene(lk[0], lk[1], growth=g, houses=True, rows=rows, agus={"damage": d}, rozak={"desmodium": desmo, "napier": napier})

# ---------------------------------------------------------------- helper
HELD = lambda c: (c, -990)
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), talk=None, **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "at": 0} if w == 0 else {"clip": c, "word": w} if w > 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    if talk is True: a["talk"] = True
    elif talk: a["talk"] = list(talk)
    a.update(kw); return a
PLANT = "plant" if ENGINE_EXT else "reachForward"
LOOK = "inspect" if ENGINE_EXT else "reachForward"

def cam(target, frm, push=0.18, whip=None, out=None, shake=None, fov=47, rise=0, to=None, pan=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out: keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def side_cam(frm, target, to=None, **kw): return cam(target, frm, to=to, **kw)       # kamera bebas (OTS, sudut samping)
def track(target, frm, delta, push=0.0):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    return {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
def orbit(target, p0, p1, ease="easeInQuad", fov=47): return {"fov": fov, "keys": [{"u": 0, "pos": p0, "target": target}, {"u": 1, "pos": p1, "target": target, "ease": ease}]}
def pullback(target, p0, p1, ease="easeOutQuad", fov=47):
    pm = [p0[i] + (p1[i] - p0[i]) * 0.9 for i in range(3)]
    return {"fov": fov, "keys": [{"u": 0, "pos": p0, "target": target}, {"u": 0.45, "pos": [p0[i] + (p1[i] - p0[i]) * 0.8 for i in range(3)], "target": target, "ease": ease}, {"u": 1, "pos": p1, "target": target, "ease": "linear"}]}
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]

# ---------------------------------------------------------------- efek
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def arrow(x, y, z, deg, col, ln=4.0):
    """panah mendatar: poros + kepala; deg = arah (0 = +x, 90 = +z)"""
    r = math.radians(deg); ex, ez = x + math.cos(r) * ln, z - math.sin(r) * ln
    return [dict(shape="box", pos=[(x + ex) / 2, y, (z + ez) / 2], size=[ln, 0.25, 0.25], color=col, rotY=deg),
            dict(shape="box", pos=[ex, y, ez], size=[0.75, 0.25, 0.75], color=col, rotY=deg + 45, glow=0.4)]
PUSH_C, PULL_C = "#ff8a1f", "#2a8cff"
def insects(mode, center, count=30, fraction=1.0, toward=None, area=(10, 4, 10), size=0.28, seed=1, **kw):
    v = {"type": "insects", "mode": mode, "count": count, "center": list(center), "area": list(area), "fraction": fraction, "size": size, "seed": seed, **kw}
    if toward: v["toward"] = list(toward)
    return v
GROW = lambda g0, g1: {"type": "cropGrowth", "g0": g0, "g1": g1}
SACK = lambda x, z, col="#c9a86a": [dict(shape="box", pos=[x, 0.9, z], size=[1.3, 1.8, 0.9], color=col)]
COBS = lambda x, z, n=6: [dict(shape="box", pos=[x + (k % 3) * 0.7 - 0.7, 0.3 + (k // 3) * 0.5, z], size=[0.6, 0.45, 0.6], color="#f2c230") for k in range(n)]
SPRAY = lambda x, z: [dict(shape="cyl", pos=[x, 1.1, z], size=[0.55, 1.5], color="#8a3a8a"), dict(shape="box", pos=[x, 2.1, z], size=[0.25, 0.9, 0.25], color="#444444")]
COIN = lambda x, y, z: [dict(shape="cyl", pos=[x, y, z], size=[0.5, 0.12], color="#f2c230", glow=0.5), dict(shape="cyl", pos=[x + 0.7, y + 0.3, z], size=[0.5, 0.12], color="#f2c230", glow=0.5)]

def S(id, phrase, sc, actors, camera, vfx=(), sound=None, note="", **over):
    c = idx(phrase) if shots else 0
    CUE[0] = c
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": c, **json.loads(json.dumps(sc)), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if sound: s["sound"] = sound
    s.update(over); shots.append(s)
    beats.append(dict(n=len(shots), id=id, cue=c, note=note, sc=sc, actors=actors, camera=camera, vfx=vfx, sound=sound))

# koordinat: jalan tengah x -2..2 | lahan Agus x<-2 | lahan Rozak x>2 | baris sejajar sumbu z (z +10 dekat .. -70 jauh)
AG, RZ = "agus", "rozak"
NX = 35.3        # garis rumput Napier di pinggir lahan Rozak (engine: x 34.6 dan 36.0)
PA, PR = (-3.2, -8), (3.2, -8)                        # Agus & Rozak berdiri berhadapan di jalan tengah
# ================================================================ A. PEMBUKAAN (0.00-12.49 s)
S("aerial", "DUA", FARM(0.7, napier=True, desmo=1), [],
  {"fov": 50, "keys": [{"u": 0, "pos": [0, 150, 60], "target": [0, 0, -40]}, {"u": 1, "pos": [0, 90, 35], "target": [0, 0, -40], "ease": "easeOutQuad"}]},
  note="Aerial establishing: dua lahan jagung berdampingan, kamera turun perlahan", shadow={"focus": [0, 0, -40], "extent": 130})
S("agus_hook", "TAPI", FARM(0.7, napier=True, desmo=1), [A(AG, -3, -8, 15, "smug", faces=[(idx("KEPUTUSAN"), "worried")])],
  close(-3, -8, push=0.2, whip=7), sound="whoosh", note="Close-up Agus percaya diri; ekspresi mulai berubah di 'BERUBAH'")
S("agus_think", "BERUBAH", FARM(0.7, napier=True, desmo=1), [A(AG, -3, -8, 15, "worried", faces=[(idx("PIKIRAN"), "blank")], look=[0.03, 0])],
  close(-3, -8, side=-1.8, dist=8.5, push=0.15), note="Reaksi Agus menoleh ke lahan Rozak")
S("village", "Di sebuah", FARM(-1), [A(AG, -4, -4, 90, "happyArcs", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-8, -4]}, {"u": 1, "pos": [-3.2, -4]}]),
                                    A(RZ, 4, -4, -90, "happyArcs", clips=[("walk", -1000)], path=[{"u": 0, "pos": [8, -4]}, {"u": 1, "pos": [3.2, -4]}])],
  wide(0, -12, side=2, dist=38, h=14, ty=4, push=0.25), note="Wide desa: lahan bera, rumah di kejauhan, dua petani berjalan ke jalan tengah")
S("two", "dua orang", FARM(-1), [A(AG, -3.2, -8, 90, "happyArcs"), A(RZ, 3.2, -8, -90, "happyArcs")],
  orbit([0, 4.2, -8], [0, 5, 6], [8, 5, 4]), note="Medium dua petani berhadapan, orbit pelan")
S("names", "bernama", FARM(-1), [A(AG, -3.2, -8, 45, "bigHappy", clips=[("wave", idx("Agus", idx("bernama")))]), A(RZ, 3.2, -8, -45, "bigHappy", clips=[("wave", idx("Rozak", idx("bernama")))])],
  med(0, -8, side=0, dist=15, push=0.2), note="Two-shot front: Agus lalu Rozak melambai saat namanya disebut")
# ================================================================ B. PENGENALAN (13.00-55.73 s)
S("equal", "Keduanya", FARM(-1), [], pullback([0, 2, -30], [0, 40, 10], [0, 70, 38]), note="Pull-back: dua lahan sama luas, sisi kiri dan kanan jalan")
S("seeds", "Mereka juga", FARM(-1), [A(AG, -3.2, -8, 20, "neutralTalk", clips=[HELD("rest")]), A(RZ, 3.2, -8, -20, "neutralTalk")],
  med(0, -8, side=0, dist=14, push=0.2, whip=-6), vfx=[props(*SACK(-5.2, -6.8), *SACK(5.2, -6.8))], sound="whoosh", note="Dua petani dengan karung benih yang sama")
S("same_time", "memulai", FARM(-1), [A(AG, -8, -10, 0, "smug", clips=[(PLANT, 0)]), A(RZ, 8, -10, 0, "smug", clips=[(PLANT, 0)])],
  wide(0, -10, side=0, dist=26, h=8, push=0.2), note="Wide simetris: keduanya mulai bekerja bersamaan")
S("diff_a", "Namun", FARM(-1), [A(AG, -3.2, -8, 90, "neutralTalk"), A(RZ, 3.2, -8, -90, "neutralTalk")],
  orbit([0, 4.2, -8], [-8, 5, 4], [0, 5, 9]), sound="whoosh", note="Whip ke orbit dua petani")
S("diff_b", "perbedaan", FARM(-1), [], cam([0, 1.5, -20], [0, 3.5, 4], push=0.3, whip=5), note="Push-in pada celah jalan di antara dua lahan: perbedaan ada di dalamnya")
S("agus_like", "Agus adalah", FARM(-1), [A(AG, -3, -8, 15, "smug", clips=[("handUpQuick", idx("menyukai"))], talk=[idx("Agus adalah"), idx("bertani")])],
  med(-3, -8, push=0.22), note="Agus percaya diri, bertani seperti biasa")
S("others", "kebanyakan", FARM(-1), [A("warga1", -9, -12, 90, "happyArcs", clips=[(PLANT, 0)]), A("warga2", -12, -20, 90, "happyArcs", clips=[(PLANT, 0)]), A(AG, -4, -8, 60, "dotSmile")],
  wide(-6, -12, side=5, dist=22, h=7, push=0.2), note="Warga lain menanam dengan cara yang sama")
S("soil", "selama", FARM(-1), [A(AG, -6, -8, 0, "neutralTalk", clips=[(PLANT, 0)])], med(-6, -8, push=0.2, whip=-5), note="Agus mengolah tanah")
S("seed", "benih", FARM(0), [A(AG, -6, -8, 0, "neutralTalk", clips=[(PLANT, 0)])], close(-6, -8, dist=9, ty=3.2, h=3.8, push=0.2), vfx=[props(*SACK(-4.4, -7))], note="Menabur benih")
S("fert", "pupuk", FARM(0.1), [A(AG, -6, -8, 0, "neutralTalk", clips=[("presentPlate", 0)])], med(-6, -8, side=-3, push=0.2), vfx=[props(*SACK(-4.4, -7, "#e8e0d0"))], note="Memberi pupuk")
S("care", "dirawat", FARM(0.3), [A(AG, -6, -8, 0, "happyArcs", clips=[(LOOK, 0)])], wide(-6, -8, side=4, dist=18, h=6, push=0.2), note="Merawat tanaman")
S("harvest", "maka", FARM(1), [A(AG, -4, -8, 20, "bigHappy", clips=[("armsUp", idx("panen"))], talk=False)],
  pullback([-4, 2, -8], [-2, 4.5, 2], [-6, 9, 20]), vfx=[props(*COBS(-6.2, -5, 8))], note="Agus membayangkan panen; pull-back menampakkan tumpukan jagung")
S("rozak_diff", "Sementara", FARM(-1), [A(RZ, 3.5, -8, -15, "dotSmile", talk=[idx("Sementara"), idx("berbeda")])], med(3.5, -8, side=-3, push=0.22, whip=-9), sound="whoosh", note="Whip pan ke Rozak, tenang dan cerdas")
S("search", "Dia sering", FARM(-1), [A(RZ, 3.5, -8, -20, "neutralTalk", clips=[(LOOK, idx("mencari"))], talk=False)],
  med(3.5, -8, side=-2.5, push=0.22), vfx=[props(dict(shape="box", pos=[4.9, 1.2, -7], size=[0.9, 1.4, 0.15], color="#e8e0d0", rotY=-40))], note="Rozak membaca informasi")
S("countries", "dari", FARM(-1), [A(RZ, 3.5, -8, -20, "bigHappy")],
  close(3.5, -8, side=-1.5, push=0.2), vfx=[props(*[dict(shape="box", pos=[2.0 + k * 0.9, 7.2 - (k % 2) * 0.5, -8], size=[0.7, 0.45, 0.06], color=c) for k, c in enumerate(["#c8382c", "#2a8cff", "#f2c230", "#2fb36a", "#ffffff"])])], sound="whoosh",
  note="Bendera warna-warni (bukan bendera nyata) melayang di atas kepala = 'berbagai negara'")
S("try", "Bahkan", FARM(0), [A(RZ, 3.5, -8, 0, "smug", clips=[(PLANT, idx("mencoba"))])], med(3.5, -8, push=0.22, side=-3), note="Rozak mencoba metode baru")
S("odd", "yang", FARM(0), [A("warga1", -1.4, -4, 60, "blank", faces=[(idx("aneh"), "worried")]), A("warga2", 1.4, -4, -60, "blank", faces=[(idx("aneh"), "disgust")])],
  med(0, -4, side=0, dist=11, push=0.2), note="Warga memandang Rozak dengan aneh")
# ================================================================ C. PERBEDAAN METODE (56.59-85.51 s)
S("season", "Ketika", FARM(-1, "gold"), [A(AG, -2, 4, None, "neutralTalk", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-2, 4]}, {"u": 1, "pos": [-8, -8]}])],
  track([-2, 4.2, 4], [4, 4.6, 16], [-6, 0, -12], push=0.1), note="Tracking: Agus berjalan menuju lahannya saat musim tanam")
S("clear", "membersihkan", FARM(-1), [A(AG, -8, -10, 0, "neutralTalk", clips=[(PLANT, 0)])], med(-8, -10, push=0.22), note="Membersihkan tanah")
S("rows", "membuat", FARM(-0.5), [A(AG, -8, -6, 180, "neutralTalk", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-8, 4]}, {"u": 1, "pos": [-8, -20]}])],
  track([-8, 3, 2], [-14, 10, 14], [0, 0, -22], push=0.0), note="Tracking dari atas: baris tanam terbentuk")
S("sow", "kemudian", FARM(0), [A(AG, -8, -10, 0, "smug", clips=[(PLANT, 0)])], med(-8, -10, push=0.22, side=-3), note="Menanam benih jagung")
S("rozak_same", "Rozak", FARM(0), [A(RZ, 8, -10, 0, "smug", clips=[(PLANT, 0)])], med(8, -10, push=0.22, whip=8), sound="whoosh", note="Cermin: Rozak melakukan hal yang sama")
S("villagers", "Namun,", FARM(0.2, desmo=1), [A("warga1", -1, 6, 90, "neutralTalk", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-2, 6]}, {"u": 1, "pos": [0.5, -2]}]), A("warga2", -3, 8, 90, "neutralTalk", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-3, 8]}, {"u": 1, "pos": [-0.5, 0]}])],
  pullback([8, 2, -14], [-3, 4.5, 10], [-8, 8, 24]), note="Warga berjalan lalu terlihat lahan Rozak (pull-back reveal)")
S("strange", "mereka", FARM(0.2, desmo=1), [A("warga1", 0, -2, 0, "blank", faces=[(idx("biasa"), "hollowShock")]), A("warga2", 3, -3, -30, "blank")],
  close(1.5, -2, side=-1, dist=8.5, push=0.2), note="Close-up warga heran")
S("desmo", "Di antara", FARM(0.3, desmo=1), [A(RZ, 8.75, -6, 90, "dotSmile", clips=[(PLANT, 0)])],
  cam([8.75, 1.4, -14], [8.75, 1.8, 8], push=0.3, whip=4), vfx=[props(*arrow(8.2, 2.6, -14, 270, "#a35bd6", 1.5))], note="Koridor baris: Desmodium (ungu-hijau, rendah) di antara jagung")
S("desmo_name", "Desmodium", FARM(0.3, desmo=1), [A(RZ, 8.75, -6, 90, "dotSmile", clips=[(PLANT, 0)])],
  cam([8.75, 0.9, -8], [11, 1.8, 0], push=0.2), note="Close rendah pada Desmodium")
S("notonly", "Bukan", FARM(0.3, desmo=1), [], {"fov": 47, "keys": [{"f": -1, "pos": [8.75, 1.8, 4], "target": [8.75, 1.4, -14]}, {"f": 14, "pos": [14, 3.5, 6], "target": [34, 3.0, -8], "ease": "easeInOutSine"}]},
  sound="whoosh", note="Whip pan dari baris ke pinggir lahan")
S("napier", "di bagian", FARM(0.3, desmo=1, napier=True), [A(RZ, 33, -12, -90, "dotSmile", clips=[(PLANT, 0)])],
  orbit([NX, 3.5, -12], [24, 4.5, -2], [26, 5, -22]), note="Orbit: Rozak menanam rumput Napier di pinggir lahan")
S("napier_name", "rumput", FARM(0.3, desmo=1, napier=True), [A(RZ, 33, -12, -90, "dotSmile")],
  cam([NX, 3.2, -12], [40, 2.2, 0], push=0.2), note="Close rendah dari luar lahan: Napier tinggi, daun panjang, tanpa tongkol")
# ================================================================ D. DIALOG (86.17-122.49 s)
S("curious", "Melihat", FARM(0.3, desmo=1, napier=True), [A(AG, -2.4, -6, 60, "blank", faces=[(idx("penasaran"), "worried")], look=[0.04, 0])],
  close(-2.4, -6, side=-1.5, push=0.15), note="Close Agus penasaran")
S("walks", "Dia", FARM(0.3, desmo=1, napier=True), [A(AG, -6, -6, 90, "neutralTalk", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-6, -6]}, {"u": 1, "pos": [-2.4, -6]}]), A(RZ, 2.4, -6, -90, "dotSmile")],
  track([-4, 4.2, -6], [-4, 4.6, 6], [2, 0, 0], push=0.0), note="Tracking: Agus menghampiri Rozak (sebelum bertanya)")
ags_ots = [-8.0, 5.0, -9.5]     # kamera OTS di belakang bahu Agus
S("ask_a", '"Zak,', FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "neutralTalk", clips=[("handUpQuick", 0)], talk=True), A(RZ, 2.2, -6, -90, "dotSmile")],
  close(-2.2, -6, side=2.5, dist=7.5, push=0.2), note="Close-up Agus memanggil")
S("ask_b", "kenapa", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "worried", clips=[("pointUp", idx("tanaman"))], talk=True), A(RZ, 2.2, -6, -90, "dotSmile")],
  side_cam([8.0, 5.0, -3.0], [-2.4, 4.3, -6], push=0.2), note="Over-the-shoulder dari belakang Rozak ke Agus yang bertanya")
S("ask_field", "di antara", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "worried", talk=True), A(RZ, 2.2, -6, -90, "dotSmile")],
  cam([8.75, 1.5, -14], [8.75, 2.6, 6], push=0.2, whip=3), sound="whoosh", note="Inset: sudut pandang Agus ke baris Desmodium")
S("ask_c", "Bukannya", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "worried", faces=[(idx("lebih"), "neutralTalk")], clips=[("shrugOut", 0)], talk=True), A(RZ, 2.2, -6, -90, "dotSmile")],
  close(-2.2, -6, side=2.5, dist=7.5, push=0.2), note="Close Agus: bukannya lebih baik semua lahan jagung")
S("ask_d", "seluruh", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 70, "neutralTalk", clips=[("presentPlate", 0)], talk=True), A(RZ, 2.2, -6, -110, "dotSmile")],
  med(0, -6, side=0, dist=16, push=0.2), note="Two-shot: Agus menyapu isyarat ke seluruh lahan")
S("smile", "Rozak hanya", FARM(0.3, desmo=1, napier=True), [A(RZ, 2.2, -6, -90, "dotSmile", faces=[(idx("tersenyum"), "happyArcs")])],
  close(2.2, -6, side=-2.5, dist=7.5, push=0.2), note="Close Rozak tersenyum")
S("explain", "Dia menjelaskan", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "neutralTalk"), A(RZ, 2.2, -6, -90, "neutralTalk", clips=[("presentPlate", idx("bahwa")), ("pointUp", idx("tersebut"))], talk=True)],
  side_cam([-8.0, 5.0, -3.0], [2.4, 4.3, -6], push=0.2), note="OTS dari belakang Agus ke Rozak yang menjelaskan")
S("explain_b", "bukan", FARM(0.3, desmo=1, napier=True), [A(RZ, 2.2, -6, -60, "neutralTalk", clips=[("presentPlate", 0)], talk=True)],
  orbit([2.2, 4, -6], [-3, 4.6, 4], [6, 4.8, 5]), note="Orbit: Rozak menunjuk tanaman 'bukan penghias'")
S("pushpull", "Dia sedang", FARM(0.3, desmo=1, napier=True), [A(RZ, 2.2, -6, -30, "smug", clips=[("pointUp", idx("teknik"))], talk=True)],
  med(2.2, -6, push=0.22, side=2), note="Medium Rozak: menerapkan teknik pertanian")
S("pp_name", "Push-Pull", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "blank"), A(RZ, 2.2, -6, -90, "smug")],
  med(0, -6, side=0, dist=15, push=0.2), vfx=[props(*arrow(-0.8, 8.2, -6, 0, PUSH_C, 1.8), *arrow(1.8, 8.9, -6, 180, PULL_C, 1.8))], sound="hit", note="Panah Push (oranye, keluar) dan Pull (biru, masuk) muncul sebagai ikon perkenalan")
S("agus_lost", "Namun, Agus", FARM(0.3, desmo=1, napier=True), [A(AG, -2.2, -6, 90, "blank", faces=[(idx("memahami"), "worried")], look=[0.04, 0])],
  close(-2.2, -6, side=2, push=0.15, whip=-6), sound="whoosh", note="Close Agus bingung")
S("agus_hard", "Baginya", FARM(0.3, desmo=1, napier=True), [A(AG, -6, -8, 20, "worried", clips=[("shrugOut", idx("saja"))])],
  pullback([-6, 3.5, -8], [-3, 4.2, 0], [-8, 8, 18]), note="Pull-back: Agus kecil di lahannya yang luas, merasa repot")
S("rozak_busy", "Sekarang", FARM(0.3, desmo=1, napier=True), [A(AG, -3.2, -6, 70, "worried", look=[0.04, 0]), A(RZ, 6, -12, 0, "neutralTalk", clips=[(PLANT, 0)])],
  cam([0, 4, -9], [-6, 5, 6], push=0.1, pan=[6, 3.5, -12]), note="Pan dari Agus ke Rozak yang masih sibuk menanam")
S("more_work", "dengan", FARM(0.3, desmo=1, napier=True), [A(RZ, 6, -12, 0, "dotSmile", clips=[(PLANT, 0)])], med(6, -12, push=0.22, whip=6), sound="whoosh", note="Rozak menanam tanaman lain")
# ================================================================ E. PERTUMBUHAN (123.31-132.70 s)
S("time", "Waktu", FARM(0.1, "gold", desmo=1, napier=True), [], {"fov": 47, "keys": [{"f": -1, "pos": [0, 4, 8], "target": [14, 20, -20]}, {"f": 20, "pos": [0, 4, 8], "target": [0, 14, -30], "ease": "easeOutCubic"}, {"u": 1, "pos": [0, 4.2, 6], "target": [0, 14, -30], "ease": "linear"}]},
  note="Whip ke langit: matahari bergerak, tanda waktu berlalu")
S("sprout", "Tanaman", FARM(0.1, desmo=1, napier=True), [], cam([8.75, 0.8, -6], [11, 1.4, 4], push=0.2), vfx=[GROW(0.1, 0.5)], note="Timelapse sinematik: tunas jagung dan Desmodium tumbuh")
S("taller", "Daunnya", FARM(0.5, desmo=1, napier=True), [], {"fov": 47, "keys": [{"u": 0, "pos": [0, 2.5, 8], "target": [-6, 3, -16]}, {"u": 1, "pos": [0, 9, 4], "target": [-6, 7, -16], "ease": "easeInOutSine"}]}, vfx=[GROW(0.5, 0.95)], note="Crane naik di sepanjang baris saat jagung semakin tinggi")
S("green", "lahan", FARM(1, desmo=1, napier=True), [], pullback([0, 4, -30], [0, 12, -2], [0, 30, 26]), note="Pull-back reveal: hamparan hijau dua lahan", shadow={"focus": [0, 0, -30], "extent": 90})
# ================================================================ F. KONFLIK HAMA (133.26-156.72 s)
S("trouble", "Sampai", FARM(1, "dim", desmo=1, napier=True), [A(AG, -2, 2, None, "worried", clips=[("walk", -1000)], path=[{"u": 0, "pos": [-2, 4]}, {"u": 1, "pos": [-2, -14]}])],
  track([-2, 4.5, 4], [4, 5, 14], [0, 0, -18], push=0.1), note="Langit mendung; Agus berjalan di jalan tengah, gelisah")
S("swarm", "Lahan", FARM(1, "dim", 0.15, desmo=1, napier=True), [], {"fov": 47, "keys": [{"u": 0, "pos": [-30, 22, 20], "target": [-30, 4, -30]}, {"u": 1, "pos": [-30, 17, 6], "target": [-30, 4, -30], "ease": "linear"}]},
  vfx=[insects("attack", [-30, 10.5, -30], 70, 1.0, area=(30, 6, 40))], sound="hit", note="Wide: kawanan serangga mulai menyerang lahan jagung desa")
S("borer", "diserang", FARM(1, "dim", 0.4, desmo=1, napier=True), [], cam([-10.5, 4, -8], [-8.75, 4.2, -4.5], push=0.2),
  vfx=[insects("attack", [-10.5, 4, -8], 14, 1.0, area=(3, 2, 3), size=0.2)], note="Macro batang jagung: serangga penggerek batang menggerek")
S("damage", "Hama", FARM(1, "dim", 0.8, desmo=1, napier=True), [], cam([-10.5, 4, -8], [-8.75, 3.8, -4.5], push=0.2), vfx=[insects("attack", [-10.5, 4, -8], 10, 1.0, area=(3, 2, 3), size=0.2)], note="Batang menguning dan layu")
S("weak", "dapat", FARM(1, "dim", 0.9, desmo=1, napier=True), [A(AG, -2, -4, 60, "worried")], wide(-8, -10, side=4, dist=20, h=7, push=0.15),
  vfx=[insects("attack", [-12, 5, -14], 40, 1.0, area=(18, 5, 20))], note="Wide: pertumbuhan terganggu; Agus kecil di depan tanaman layu")
S("worry", "Agus mulai", FARM(1, "dim", 0.9, desmo=1, napier=True), [A(AG, -2, -4, 20, "worried", faces=[(idx("khawatir"), "nervous")], look=[0, -0.04])],
  close(-2, -4, push=0.2), sound="hit", note="Close Agus khawatir")
S("cost", "Dia harus", FARM(1, "dim", 0.9, desmo=1, napier=True), [A(AG, -2, -4, 20, "worried", clips=[("handUpQuick", idx("biaya"))])],
  med(-2, -4, push=0.22, side=-2), vfx=[props(*SPRAY(0.2, -3.4), *COIN(-0.4, 5.2, -4))], note="Agus memikirkan biaya pengendalian hama (alat semprot, koin)")
S("inspect", "Sementara", FARM(1, "dim", 0.9, desmo=1, napier=True), [A(AG, -5.25, -6, 0, "worried", clips=[(LOOK, 0)])], med(-5.25, -6, push=0.22, whip=-6), vfx=[insects("attack", [-5.25, 4, -7], 12, 1.0, area=(4, 2, 4), size=0.2)], sound="whoosh", note="Agus memeriksa batang jagung")
S("ensure", "memastikan", FARM(1, "dim", 0.9, desmo=1, napier=True), [A(AG, -5.25, -6, 0, "worried", clips=[(LOOK, 0)])], orbit([-5.25, 4, -6], [-8.75, 4.8, 1], [-2.5, 4.8, 2]), note="Orbit: Agus memastikan tanamannya tetap tumbuh")
# ================================================================ G. PLOT TWIST (157.35-174.81 s)
S("rozak_ready", "Namun, Rozak", FARM(1, "day", 0.9, desmo=1, napier=True), [A(RZ, 2.0, -6, -30, "dotSmile", clips=[(LOOK, 0)])],
  med(2.0, -6, push=0.22, side=-3, whip=-8), sound="whoosh", note="Cahaya kembali cerah; whip pan ke Rozak yang tenang")
S("reveal", "Inilah", FARM(1, "day", 0.9, desmo=1, napier=True), [A(RZ, 2.0, -8, -20, "smug", clips=[("presentPlate", idx("sebenarnya"))])],
  pullback([8, 3, -14], [2.0, 4.4, -2], [-2, 22, 28]), sound="hit", note="Reveal: pull-back dari wajah Rozak ke seluruh lahannya; terlihat Desmodium dan Napier", shadow={"focus": [8, 0, -20], "extent": 70})
S("desmo_row", "Desmodium", FARM(1, "day", 0.9, desmo=1, napier=True), [A(RZ, 8.75, -2, 180, "dotSmile", clips=[("pointUp", 0)])],
  cam([8.75, 1.4, -14], [8.75, 1.7, 8], push=0.25, whip=3), vfx=[props(*arrow(8.2, 2.6, -14, 270, "#a35bd6", 1.5))], note="Koridor baris: Desmodium rendah di antara jagung tinggi")
S("push", "yang", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([8.75, 9, -14], [14, 15, 6], push=0.2),
  vfx=[insects("push", [8.75, 9.5, -14], 24, 0.6, toward=[-4, 8, -14], area=(5, 4, 10), size=0.28, seed=3), *[props(*arrow(8.0, 11.5, -10, 180, PUSH_C, 3.5))]], note="Sebagian serangga terdorong menjauh dari jagung Rozak (tidak semua)")
S("hesitate", "atau", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([8.75, 9.5, -12], [12, 11.5, -5], push=0.2),
  vfx=[insects("push", [8.75, 9.5, -12], 10, 0.5, toward=[-4, 6, -12], area=(2.5, 2, 3), size=0.22, seed=5)], note="Close serangga ragu: perilaku sebagian terganggu, sebagian lagi tetap")
S("stemborer", "termasuk", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([8.75, 9.5, -12], [11, 10.5, -8.5], push=0.15),
  vfx=[insects("push", [8.75, 9.5, -12], 4, 1.0, toward=[-4, 5, -12], area=(1.5, 1.5, 1.5), size=0.3, seed=7)], sound="hit", note="Macro: penggerek batang berbalik menjauh")
# ================================================================ H. PUSH-PULL (175.33-196.18 s)
S("napier_trap", "Sedangkan", FARM(1, "day", 0.9, desmo=1, napier=True), [A(RZ, 38, -14, 90, "dotSmile")],
  cam([NX, 4, -14], [42, 3, 0], push=0.2, whip=-10), vfx=[insects("pull", [18, 10, -14], 24, 0.6, toward=[NX, 4, -14], area=(6, 4, 10), seed=11), props(*arrow(24, 11.5, -14, 0, PULL_C, 3.5))], sound="whoosh",
  note="Whip ke Napier di pinggir; sebagian serangga tertarik ke arahnya")
S("trap_line", "berfungsi", FARM(1, "day", 0.9, desmo=1, napier=True), [], pullback([NX, 3, -20], [42, 4, -6], [46, 14, 14]), vfx=[insects("pull", [20, 10, -20], 30, 0.6, toward=[NX, 4, -20], area=(8, 5, 18), seed=13)],
  note="Pull-back: Napier membentuk garis perangkap di tepi lahan")
S("leaf", "Rumput", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([NX, 3.5, -12], [38, 3.8, -6], push=0.15), vfx=[insects("pull", [NX - 4, 4, -12], 12, 0.6, toward=[NX, 3.5, -12], area=(5, 3, 4), size=0.24, seed=17)], note="Close daun Napier: sebagian serangga mendarat")
S("eggs", "meletakkan", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([NX, 3.0, -12], [36.5, 3.2, -8.5], push=0.1),
  vfx=[insects("pull", [NX - 1, 3.2, -12], 6, 1.0, toward=[NX, 3.0, -12], area=(2, 2, 2), size=0.3, seed=19, eggs=True), props(*[dict(shape="box", pos=[NX + 0.2, 2.6 + (k % 3) * 0.35, -12 + (k // 3) * 0.3], size=[0.1, 0.1, 0.1], color="#ffffff", glow=0.6) for k in range(8)])], sound="hit",
  note="Macro: serangga meletakkan telur di rumput Napier")
S("combo", "Kombinasi", FARM(1, "day", 0.9, desmo=1, napier=True), [], orbit([16, 0, -20], [16, 70, 30], [40, 60, 10], ease="easeInOutSine"),
  vfx=[props(*arrow(6, 20, -20, 0, PUSH_C, 4), *arrow(26, 20, -20, 0, PULL_C, 4))], note="Aerial orbit atas lahan Rozak: dua elemen digabung", shadow={"focus": [16, 0, -20], "extent": 90})
S("name2", "Push-Pull", FARM(1, "day", 0.9, desmo=1, napier=True), [A(RZ, 2.0, -6, -30, "smug", clips=[("presentPlate", 0)], talk=True), A(AG, -2.0, -6, 90, "blank")],
  med(0, -6, side=0, dist=15, push=0.2), vfx=[props(*arrow(-0.8, 8.2, -6, 0, PUSH_C, 1.8), *arrow(1.8, 8.9, -6, 180, PULL_C, 1.8))], note="Two-shot: Rozak menyebut nama teknik")
S("push_def", "Push", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([8.75, 9, -12], [14, 15, 6], push=0.2),
  vfx=[insects("push", [8.75, 9.5, -12], 22, 0.7, toward=[-4, 8, -12], area=(5, 4, 12), seed=23), props(*arrow(8.0, 11.5, -10, 180, PUSH_C, 4))], sound="whoosh", note="Visual Push: serangga didorong keluar dari jagung (panah oranye)")
S("push_def2", "menjauh", FARM(1, "day", 0.9, desmo=1, napier=True), [], wide(8, -14, side=14, dist=20, h=15, ty=6, push=0.15),
  vfx=[insects("push", [8.75, 9.5, -14], 26, 0.7, toward=[-8, 9, -14], area=(5, 4, 16), seed=29), props(*arrow(8.0, 11.5, -14, 180, PUSH_C, 5))], note="Lintasan serangga menjauhi tanaman utama")
S("pull_def", "Pull", FARM(1, "day", 0.9, desmo=1, napier=True), [], cam([NX - 4, 7, -14], [12, 15, 10], push=0.2, whip=8),
  vfx=[insects("pull", [20, 10, -14], 22, 0.7, toward=[NX, 4, -14], area=(5, 4, 12), seed=31), props(*arrow(24, 11.5, -14, 0, PULL_C, 4))], sound="whoosh", note="Visual Pull: serangga ditarik ke arah Napier (panah biru)")
S("pull_def2", "menuju", FARM(1, "day", 0.9, desmo=1, napier=True), [], wide(32, -14, side=-14, dist=22, h=15, ty=4, push=0.15),
  vfx=[insects("pull", [18, 10, -14], 26, 0.7, toward=[NX, 4, -14], area=(6, 4, 16), seed=37), props(*arrow(24, 11.5, -14, 0, PULL_C, 5))], note="Lintasan serangga menuju tanaman perangkap")
# ================================================================ I. PENUTUP (196.79-206.03 s)
S("react", "Jadi,", FARM(1, "dim", 0.9, desmo=1, napier=True), [A(AG, -8.75, -8, 20, "worried", clips=[("presentPlate", idx("pengendalian"))])],
  cam([-8.75, 4.2, -8], [-7.6, 4.6, -1.5], push=0.2), vfx=[props(*SPRAY(-9.9, -7.4))], note="Agus menyemprot setelah hama menyerang (pengendalian reaktif)")
S("system", "Rozak", FARM(1, "day", 0.9, desmo=1, napier=True), [A(RZ, 2.0, -6, -20, "dotSmile", clips=[("presentPlate", 0)])],
  orbit([2.0, 4, -6], [-4, 5, 10], [7, 5, 12]), sound="whoosh", note="Orbit Rozak dengan sistem tanamannya")
S("less", "yang", FARM(1, "day", 0.9, desmo=1, napier=True), [], pullback([0, 5, -22], [0, 10, 0], [0, 22, 30]), note="Pull-back sudut sinematik: dua lahan berdampingan, lahan Rozak lebih hijau dan utuh")
S("final", "sejak", FARM(1, "day", 0.9, desmo=1, napier=True), [A(AG, -2.0, -8, 90, "worried", faces=[(idx("awal"), "deadpan")], look=[0.04, 0]), A(RZ, 2.0, -8, -90, "dotSmile")],
  side_cam([-0.5, 4.8, 10.5], [-2.0, 4.3, -8], to=[-1.3, 4.8, 3.5]), note="Penutup: Agus memperhatikan sistem Rozak dengan ekspresi berpikir; push-in pelan")

# ================================================================ output
_ends = [fr(b["cue"]) for b in beats[1:]] + [round(WORDS[-1]["end"] * 30) + 32]
for _s, _e in zip(shots, _ends):
    for _v in _s.get("vfx", []):
        if _v["type"] == "cropGrowth": _v.setdefault("frames", max(1, _e - fr(_s["cue"])))
story = {"audio": "audio/dua_petani.wav", "names": ["Agus", "Rozak", "Desmodium", "Napier", "Push-Pull", "Technology", "Zak"], "sfx": [], "endHoldFrames": 32, "width": 720, "height": 1280, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
rows = ["# beats.md — Beat table (Tahap 4)", "", "Waktu dari words.json (estimasi per kata; batas kalimat terverifikasi). Visual = rencana, **belum dirender**.", "",
        "| # | Waktu (dtk) | Kata awal | Visual | Karakter | Kamera | Efek | Suara |", "|---|---|---|---|---|---|---|---|"]
for i, b in enumerate(beats):
    t0 = WORDS[b["cue"]]["t"]; t1 = WORDS[beats[i + 1]["cue"]]["t"] if i + 1 < len(beats) else 206.03
    who = ", ".join(a["character"] for a in b["actors"]) or "-"
    cm = b["camera"]["keys"]; kind = "whip" if any(k.get("f") == -1 for k in cm) else "move"
    fx = ", ".join(sorted({v["type"] for v in b["vfx"]})) or "-"
    rows.append(f"| {b['n']} | {t0:.2f}-{t1:.2f} | {WORDS[b['cue']]['w']} | {b['note']} | {who} | {kind} | {fx} | {b['sound'] or '-'} |")
open(os.path.join(HERE, "beats.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
lens = [(WORDS[beats[i + 1]['cue']]['t'] if i + 1 < len(beats) else 206.03) - WORDS[b['cue']]['t'] for i, b in enumerate(beats)]
print(f"{len(shots)} shot; panjang rata-rata {sum(lens)/len(lens):.2f} dtk; min {min(lens):.2f}; max {max(lens):.2f}")
