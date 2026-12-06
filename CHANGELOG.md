# Changelog — Dua Petani Video

## [2.0.0] — 2026-12-06 (Rilis Ini)

### Ditambahkan

#### Integrasi Engine Pertanian
- **`src/engine/sets/cornFarm.ts`** — Set latar pertanian jagung 3D:
  - Tanah bergelombang dengan tekstur prosedural
  - Baris-baris jagung dengan tinggi yang bervariasi
  - Pagar kayu, gubuk petani, pohon latar
  - Langit dinamis (pagi/siang/sore sesuai story)
- **`src/engine/sets/farmMath.ts`** — Helper matematika pertanian:
  - Fungsi interpolasi pertumbuhan tanaman
  - Layout grid baris tanaman
  - Noise untuk variasi tinggi & warna tanaman
- **`src/engine/vfx/farm.ts`** — Visual effects pertanian:
  - `cropGrowth`: animasi tumbuhan tumbuh (keyframed)
  - `insects`: partikel serangga berkerumun (hama & beneficial)
  - `inspect`: efek highlight saat karakter memeriksa tanaman

#### Patch Engine Inti
- **`src/engine/avatar/hair.ts`** — Tambah style `farmerHat`:
  - Topi jerami petani: kubah rendah, tepi lebar datar, pita gelap
- **`src/engine/anim/clips.ts`** — Tambah 2 clip baru:
  - `plant`: pose membungkuk dan menanam (looping)
  - `inspect`: pose membungkuk dan memeriksa tanaman (looping)
- **`src/engine/sets/index.ts`** — Registrasi `cornFarm` ke registry set
- **`src/engine/vfx/index.ts`** — Registrasi `registerFarmVfx` ke registry VFX
- **`src/schema/cast.ts`** — `farmerHat` ditambahkan ke union tipe `HairStyle`

#### File Proyek
- **`projects/dua_petani/`** — Proyek lengkap dengan 84 shot
- **`projects/dua_petani/story.json`** — 84 shot, semua set `cornFarm`
- **`projects/dua_petani/words.json`** — Word-level alignment audio
- **`projects/dua_petani/audio/narration.wav`** — Audio narasi 18 MB, ~207 detik
- **`projects/dua_petani/validate_story.py`** — Validator story.json
- **`projects/dua_petani/make_story.py`** — Generator story.json (source of truth)

#### Infrastruktur
- **`.github/workflows/typecheck.yml`** — CI otomatis: typecheck + validate setiap push
- **`.github/workflows/render.yml`** — Workflow render manual via workflow_dispatch
- **`public/audio/dua_petani.wav`** — Audio disalin ke public/ untuk Remotion staticFile
- **`sfx/`** — Sound effects tambahan dari extra-sounds (30 file WAV)

---

## [1.0.0] — 2026-11-21 (Kit Sebelumnya — dua_petani_kit.zip)

### Ada dalam Kit Awal

- Naskah lengkap cerita Agus & Rozak (Push-Pull farming)
- `story.json` dengan 84 shot
- `cast.json` — definisi karakter Agus (hijau) & Rozak (oranye)
- `words.json` — word-level audio alignment
- `timeline.json` — timeline per babak/segmen
- `beats.md` — breakdown beat narasi
- `script.txt` — naskah mentah
- `audio/narration.wav` — file audio narasi
- `engine-ext/` — patch engine-ext (cornFarm, farmMath, farm VFX, hair, clips)
- `engine-ext/apply_engine_ext.py` — script aplikasi patch
- `engine-ext/tests/` — smoke test & clips test
- `docs/` — dokumentasi (characters.md, engine_needs.md, skill_fit.md, audio_analysis.md)

### Belum Ada dalam Kit Awal

- Engine template blocky-3d-story-video belum disatukan
- Patch engine-ext belum diterapkan ke engine template
- Belum ada struktur repository GitHub
- Belum ada GitHub Actions workflow
- Audio belum ada di `public/` untuk Remotion
