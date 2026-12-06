# Dua Petani — Animasi 3D Blocky

Video animasi pendek 3D tentang dua petani (Agus dan Rozak) yang menerapkan teknologi Push-Pull farming untuk mengendalikan hama jagung secara alami.

Dirender menggunakan **Remotion** (React + Three.js), engine blocky-3d-story-video.

---

## Struktur Proyek

```
dua_petani/
├── src/
│   ├── engine/              # Engine Remotion + Three.js (blocky-3d-story-video)
│   │   ├── sets/            # Set/latar: cornFarm (baru), aerialKingdoms, dll
│   │   ├── vfx/             # Visual effects: farm.ts (insects, cropGrowth)
│   │   ├── avatar/          # Karakter blocky (Agus, Rozak)
│   │   ├── anim/            # Animasi: clips termasuk plant, inspect
│   │   └── ...
│   ├── remotion/            # Komponen Remotion (Final, Captions, CanvasHost)
│   ├── schema/              # Zod schema (cast, shots)
│   └── Root.tsx             # Entry point Remotion
├── projects/
│   └── dua_petani/
│       ├── story.json       # 84 shot + audio path + sfx
│       ├── cast.json        # Karakter Agus & Rozak
│       ├── words.json       # Word-level alignment audio
│       ├── timeline.json    # Timeline per babak
│       ├── script.txt       # Naskah asli
│       ├── beats.md         # Breakdown beat per babak
│       ├── make_story.py    # Generator story.json
│       ├── validate_story.py # Validator story.json
│       └── audio/
│           └── narration.wav    # Audio narasi (18 MB, ~207 detik)
│           └── dua_petani.wav   # Alias untuk Remotion staticFile
├── public/
│   ├── audio/
│   │   └── dua_petani.wav   # Audio untuk Remotion (staticFile)
│   ├── voiceover/
│   │   └── narration.wav    # Salinan narasi
│   └── fonts/               # Poppins-Bold
├── sfx/                     # Sound effects (WAV)
├── scripts/                 # Build & utility scripts
├── data/                    # Cast data global
├── .github/workflows/       # GitHub Actions
│   ├── typecheck.yml        # Typecheck + validate (otomatis)
│   └── render.yml           # Render video (manual)
└── params/                  # Default parameter JSON
```

---

## Prasyarat

| Tool | Versi |
|------|-------|
| Node.js | 20+ |
| npm | 10+ |
| Python | 3.11+ |
| ffmpeg | Tersedia di PATH (untuk mix audio) |

---

## Pemasangan ke GitHub

### 1. Buat repository baru di GitHub

```bash
# Di GitHub: buat repo baru, misalnya "dua-petani-video"
# Jangan tambahkan README atau .gitignore saat membuat repo
```

### 2. Ekstrak ZIP dan masuk ke folder

```bash
unzip dua_petani_final.zip -d dua-petani-video
cd dua-petani-video
```

### 3. Inisialisasi Git dan push

```bash
git init
git add .
git commit -m "feat: proyek animasi dua petani — setup awal"
git branch -M main
git remote add origin https://github.com/<USERNAME>/dua-petani-video.git
git push -u origin main
```

Ganti `<USERNAME>` dengan username GitHub kamu.

---

## Instalasi Dependensi (lokal)

```bash
npm install
pip install -r requirements.txt
```

---

## Perintah Pengembangan

### Validasi story.json

```bash
cd projects/dua_petani
python validate_story.py
```

Output normal:
```
84 shot, cue pertama 0 OK
ERROR: tidak ada
PERINGATAN (1):
  38_ask_a: pendek (0.67 dtk)   ← normal, kata "Zak," memang singkat
Butuh engine tambahan: ['cornFarm', 'cropGrowth', 'insects', 'inspect', 'plant']
total shot 84, rata-rata 2.47 dtk; maks 5.13
```

> **Catatan:** Pesan "Butuh engine tambahan" bukan error — set cornFarm dan VFX farm sudah terintegrasi di `src/engine/`.

### Typecheck TypeScript

```bash
npm run typecheck
```

### Build data video (wajib sebelum render)

```bash
npx tsx scripts/build-video.ts projects/dua_petani
# Menghasilkan: projects/dua_petani/final.json
```

### Preview di browser

```bash
npx remotion preview src/index.ts
```

### Render video lokal

```bash
npx remotion render src/index.ts Final \
  --props=projects/dua_petani/final.json \
  --concurrency=4 \
  --gl=angle \
  --output=out/dua_petani.mp4
```

---

## GitHub Actions

### Otomatis (setiap push ke main/dev)

Workflow `typecheck.yml` akan berjalan otomatis:
- TypeScript typecheck (`npm run typecheck`)
- Validasi `story.json` (`python validate_story.py`)

### Manual — Render Video

1. Buka tab **Actions** di repository GitHub
2. Pilih workflow **"Render Video (manual)"**
3. Klik **"Run workflow"**
4. Isi parameter (opsional):
   - `concurrency`: jumlah core untuk render (default: 4)
   - `frames`: range frame, misal `0-300` (kosongkan untuk render penuh)
5. Klik **"Run workflow"** (tombol hijau)
6. Setelah selesai, download artifact `dua-petani-video` → berisi `dua_petani.mp4`

### Manual — Render Storyboard

1. Buka **Actions** → **"Typecheck & Validate"**
2. Klik **"Run workflow"** → workflow akan menjalankan storyboard juga
   (workflow_dispatch memicu job `storyboard`)

---

## Komponen Engine yang Diperlukan

Semua komponen berikut sudah tersedia di `src/engine/`:

| Komponen | File | Status |
|----------|------|--------|
| `cornFarm` set | `src/engine/sets/cornFarm.ts` | ✅ Terintegrasi |
| `farmMath` helper | `src/engine/sets/farmMath.ts` | ✅ Terintegrasi |
| `farm` VFX (insects, cropGrowth) | `src/engine/vfx/farm.ts` | ✅ Terintegrasi |
| `farmerHat` hair style | `src/engine/avatar/hair.ts` | ✅ Ditambal |
| `plant` & `inspect` clips | `src/engine/anim/clips.ts` | ✅ Ditambal |
| Registrasi `cornFarm` | `src/engine/sets/index.ts` | ✅ Ditambal |
| Registrasi farm VFX | `src/engine/vfx/index.ts` | ✅ Ditambal |

---

## Pesan Peringatan yang Normal

| Pesan | Artinya |
|-------|---------|
| `38_ask_a: pendek (0.67 dtk)` | Shot ini sengaja pendek ("Zak,") — bukan error |
| `Butuh engine tambahan: [...]` | Validator story.json tidak mengintip src/, set sudah ada di engine |

---

## Dependensi Utama

| Paket | Versi |
|-------|-------|
| remotion | 4.0.545 |
| @remotion/cli | 4.0.545 |
| three | 0.187.0 |
| react | 19.3.1 |
| tsx | ^4.23.15 |
| zod | ^3.25.76 |
| typescript | 5.9.3 |

---

## Catatan Teknis

- **Audio:** `public/audio/dua_petani.wav` diakses Remotion via `staticFile("audio/dua_petani.wav")`
- **Resolusi:** 720×1280 (portrait/vertikal, format Shorts/Reels)
- **FPS:** 30 (default engine)
- **Durasi total:** ~207 detik + end hold, sekitar 84 shot
- **Karakter:** Agus (farmerHat, hijau) & Rozak (farmerHat, oranye)
