"""Validator Python yang meniru pemeriksaan build-video.ts/shots.ts (tanpa node_modules). Jalankan: python validate_story.py"""
import json, sys
st = json.load(open("story.json", encoding="utf-8")); W = json.load(open("words.json", encoding="utf-8"))["words"]
cast = json.load(open("cast.json", encoding="utf-8")); tl = json.load(open("timeline.json", encoding="utf-8"))
SHOT_KEYS = {"id","cue","cueSound","sound","sfx","set","setParams","look","lookOverrides","shadow","actors","camera","vfx","crowds","motionBlur"}
ACT_KEYS = {"character","pos","yaw","clips","faces","path","talk","look","blink","contactShadow","prop","propColor","to"}
FACES = {"neutralTalk","bigHappy","laugh","happyArcs","dotSmile","smug","angryTalk","angryFrown","grittedAngry","hollowShock","scream","worried","nervous","disgust","deadpan","blank","eyesClosedTalk","mouthSmall"}
CLIPS = {"rest","shrugOut","handUpQuick","pointUp","armsUp","wave","reachForward","presentPlate","castForward","castUpBoth","cheerLoop","walk","runLeaning"}
NEW = {"plant","inspect"}
err, warn = [], []
sh = st["shots"]; total = round(tl["durationSeconds"]*30)
if sh[0]["cue"] != 0: err.append("shot pertama harus cue 0")
starts = [round(W[s["cue"]]["t"]*30) for s in sh]
for i in range(1, len(sh)):
    if starts[i] <= starts[i-1]: err.append(f'{sh[i]["id"]}: cue tidak naik')
ends = starts[1:] + [round(W[-1]["end"]*30)+32]
for i, s in enumerate(sh):
    extra = set(s) - SHOT_KEYS
    if extra: err.append(f'{s["id"]}: kunci tak dikenal {extra}')
    n = ends[i] - starts[i]
    if n < 3: err.append(f'{s["id"]}: hanya {n} frame')
    elif n < 24: warn.append(f'{s["id"]}: pendek ({n/30:.2f} dtk)')
    lo, hi = s["cue"], (sh[i+1]["cue"] if i+1 < len(sh) else len(W))
    if not s["camera"].get("keys"): err.append(f'{s["id"]}: kamera tanpa key')
    for a in s["actors"]:
        ex = set(a) - ACT_KEYS
        if ex: err.append(f'{s["id"]}: aktor kunci {ex}')
        if a["character"] not in cast: err.append(f'{s["id"]}: karakter {a["character"]} tak ada di cast.json')
        if a["faces"][0].get("f") != 0: err.append(f'{s["id"]}: wajah f:0 wajib')
        for f in a["faces"]:
            if f["v"] not in FACES: err.append(f'{s["id"]}: wajah {f["v"]}')
            if "word" in f and not (lo <= f["word"] < hi): warn.append(f'{s["id"]}: wajah di kata {f["word"]} di luar shot ({lo}-{hi-1})')
        for c in a.get("clips", []):
            if c["clip"] not in CLIPS | NEW: err.append(f'{s["id"]}: clip {c["clip"]}')
            if "word" in c and not (lo <= c["word"] < hi): warn.append(f'{s["id"]}: clip di kata {c["word"]} di luar shot')
    for k in s["camera"]["keys"]:
        if "u" not in k and "f" not in k: err.append(f'{s["id"]}: key kamera tanpa waktu')
print(f"{len(sh)} shot, cue pertama 0 OK" if not err else "")
print("ERROR:", *err, sep="\n  ") if err else print("ERROR: tidak ada")
print(f"PERINGATAN ({len(warn)}):", *warn, sep="\n  ")
used_new = sorted({c["clip"] for s in sh for a in s["actors"] for c in a.get("clips", []) if c["clip"] in NEW} | {v["type"] for s in sh for v in s.get("vfx", []) if v["type"] in ("insects","cropGrowth")} | {s["set"] for s in sh})
print("Butuh engine tambahan:", used_new)
dur = [(ends[i]-starts[i])/30 for i in range(len(sh))]; print(f"total shot {len(sh)}, rata-rata {sum(dur)/len(dur):.2f} dtk; maks {max(dur):.2f}")
sys.exit(1 if err else 0)
