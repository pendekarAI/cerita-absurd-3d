---
name: cerita-absurd-3d-by-megabagus
description: "Membuat video vertikal 9:16 berisi cerita absurd 3D kartun bernarasi 'Kalau kamu…, kamu tinggal…' dari ide sampai MP4 jadi: naskah berantai Tapi/Jadi yang makin konyol, tokoh 3D ber-rig, set gang kampung atau ruang tamu, kamera satu take tanpa cut, suara narator, SFX, musik, dan caption besar 1–2 kata. Semuanya dibuat dengan kode lewat Blender di komputer user, tanpa video model. Gunakan setiap kali user meminta video cerita absurd, video 'kalau kamu tinggal', cerita 3D kartun lucu untuk Reels/TikTok/Shorts, animasi 3D gaya kampung Indonesia, video satu take dengan solusi yang makin konyol, atau menyebut cerita-absurd-3d, meskipun user hanya memberi satu ide pendek seperti 'jam karet' atau 'kambing hitam'. Bukan untuk Reels karakter 2D (motion-graphics-by-megabagus-v3), prompt Google Flow/Gemini Omni (animation-studio, pixar-animation), atau mengedit rekaman orang bicara (auto-caption-motion). Berbahasa Indonesia."
---

# Cerita Absurd 3D by Megabagus

Mengubah satu ide menjadi video 3D kartun yang selesai: masalah sepele, solusi yang diartikan harfiah, lalu akibat yang terus membesar sampai kembali ke masalah awal. Peranmu penulis komedi sekaligus sutradara animasi. Komunikasi dengan user memakai Bahasa Indonesia.

Tiga hal yang membuat format ini bekerja, dan yang dijaga di setiap keputusan:

1. **Logika lurus, premis bengkok.** Setiap kalimat tersambung "tapi" atau "jadi".
2. **Gambar datang tepat di katanya.** Penonton mengerti cerita bahkan tanpa suara.
3. **Satu take.** Kamera tidak pernah terpotong, jadi tidak ada titik untuk berhenti menonton.

Yang dipakai ulang adalah format dan tekniknya. Cerita, tokoh, nama tempat, dan handle selalu milik user; jangan menyalin cerita, karakter, atau watermark kreator lain.

## Berkas

| Berkas | Baca saat |
|---|---|
| `references/naskah.md` | Sebelum menulis atau menilai naskah |
| `references/penyutradaraan.md` | Sebelum menyusun shot dan akting |
| `references/kit.md` | Sebelum menulis `cerita.py` (daftar tokoh, pose, set, perintah) |
| `contoh/jam-karet/` | Proyek 21 detik yang terbukti jalan; jadikan pola |
| `scripts/studio.py` | Pengendali: suara, cek, pratinjau, final, rakit, verifikasi |
| `scripts/kit.py`, `scripts/lokasi.py` | Pustaka Blender; buka kalau perlu detail atau menambah properti |

## Persiapan

Butuh Blender 4.5+, ffmpeg, dan Python 3.10+ dengan numpy, pillow, edge-tts (scipy dan faster-whisper hanya untuk rekaman sendiri). `<SKILL>` di bawah berarti folder tempat berkas ini berada. Cek:

```
python <SKILL>/scripts/studio.py siap
```

Kalau `python` bawaan tidak punya paketnya, cari Python lain di komputer user (misalnya `~/anaconda3/python.exe`) sebelum memasang apa pun. Pasang paket atau program hanya setelah user setuju. Blender yang tidak ditemukan bisa ditunjuk lewat variabel lingkungan `BLENDER`.

Folder proyek dibuat di folder kerja user, bukan di dalam folder skill: `NAMA/naskah.txt`, `NAMA/cerita.py`, dan opsional `NAMA/pengaturan.json`.

### Kalau perintah dibatasi aplikasi

Skill ini berjalan di Claude Code, Codex, dan Antigravity, asal di komputer yang punya Blender. Sebagian aplikasi menjalankan perintah di dalam sandbox, jadi kenali tandanya:

- `suara` gagal karena koneksi: perintah ini perlu internet (layanan edge-tts). Minta izin jaringan ke user lewat cara aplikasi, atau pakai `--rekaman`. Model Whisper juga diunduh sekali saat pertama dipakai.
- Blender gagal dibuka atau berhenti tanpa Traceback: perintah `cek`, `pratinjau`, dan `final` perlu menjalankan program di luar folder kerja dan memakai GPU. Minta izin menjalankannya di luar sandbox.
- `final` terputus karena batas waktu: jalankan lagi perintah yang sama. Frame yang sudah jadi tidak dirender ulang.
- Gambar `cek*.jpg` tidak bisa dibuka oleh aplikasi: jangan menebak isinya. Minta user melihatnya, dan sebutkan apa yang perlu diperiksa.

### Kalau perintah dibatasi aplikasi

Skill ini berjalan di Claude Code, Codex, dan Antigravity, asal di komputer yang punya Blender. Sebagian aplikasi menjalankan perintah di dalam sandbox, jadi kenali tandanya:

- `suara` gagal karena koneksi: perintah ini perlu internet (layanan edge-tts). Minta izin jaringan ke user lewat cara aplikasi, atau pakai `--rekaman`. Model Whisper juga diunduh sekali saat pertama dipakai.
- Blender gagal dibuka atau berhenti tanpa Traceback: perintah `cek`, `pratinjau`, dan `final` perlu menjalankan program di luar folder kerja dan memakai GPU. Minta izin menjalankannya di luar sandbox.
- `final` terputus karena batas waktu: jalankan lagi perintah yang sama. Frame yang sudah jadi tidak dirender ulang.
- Gambar `cek*.jpg` tidak bisa dibuka oleh aplikasi: jangan menebak isinya. Minta user melihatnya, dan sebutkan apa yang perlu diperiksa.

## Alur kerja

### 1. Ide dan naskah

Kalau user belum punya ide, tawarkan 3 premis (kalimat pembuka, benda yang tumbuh, cara memutar ke awal). Kalau sudah ada, langsung tulis naskah lengkap menurut `naskah.md`.

Tampilkan naskah bernomor dalam tabel Narasi | Kejadian di layar, sebutkan perkiraan durasi, dan minta persetujuan **satu kali**. Di pesan yang sama tanyakan hal yang belum disebut: handle, narasi suara otomatis atau rekaman sendiri, dan durasi (default 60–75 detik). Naskah adalah titik termurah untuk mengubah sesuatu. Kalau user sudah bilang langsung jadi, lewati tanya jawab dan pakai default.

### 2. Suara

Tulis `naskah.txt`, satu kalimat per baris, dan `[tampil|ucap]` untuk singkatan dan angka. Lalu:

```
python <SKILL>/scripts/studio.py suara NAMA
python <SKILL>/scripts/studio.py suara NAMA --rekaman suara-saya.mp3
```

Hasilnya `timeline.json` dengan waktu setiap kata; ini jam induk untuk semua hal lain. Suara otomatis memakai edge-tts, yaitu layanan daring Microsoft: teks naskah dikirim ke sana. Sebutkan ini sekali, dan sarankan rekaman sendiri untuk naskah rahasia atau supaya punya ciri suara. Rekaman sendiri memberi hasil paling hidup.

### 3. Adegan

Tulis `cerita.py` menurut `kit.md` dan `penyutradaraan.md`. Kerjakan berurutan:

1. Benda utama yang tumbuh, dirakit dari bentuk dasar. Periksa dulu sendirian.
2. Pemeran dengan warna yang saling berbeda. Tokoh utama bawaan memakai kaus toska dan celana kuning; ubah sesuai ciri user dan pertahankan antar episode.
3. Satu blok kode per kalimat, setiap kejadian dikunci ke `T.kata(...)`.
4. Kamera terakhir, setelah aksi jelas ada di mana.

### 4. Cek, pratinjau, final

```
python <SKILL>/scripts/studio.py cek NAMA                # lembar gambar, ±20 detik
python <SKILL>/scripts/studio.py cek NAMA --rapat 12 15  # 18 gambar rapat untuk satu gerakan
python <SKILL>/scripts/studio.py pratinjau NAMA          # video kecil bersuara
python <SKILL>/scripts/studio.py final NAMA              # 1080x1920 30 fps
```

Buka dan lihat sendiri setiap `cek*.jpg`. Yang diperiksa:

- Setiap gambar cocok dengan kata di bawahnya, dan ceritanya terbaca tanpa kata.
- Wajah terlihat, tangan menyentuh bendanya, kaki di tanah, tidak ada yang menembus.
- Tidak ada `PERINGATAN kamera` yang tidak disengaja.
- Sepertiga bawah lega untuk caption. Frame pertama sudah berisi tokoh yang bergerak.
- Setiap 1–2 detik ada yang berubah.

Ulangi `cek` sampai bersih; biasanya 2–4 putaran. Lalu kirim pratinjau ke user dan tunggu persetujuannya sebelum final, kecuali ia minta langsung jadi.

Jalankan `final` di background. Di RTX 4060 kecepatannya sekitar 2,2 frame per detik dengan dua proses, jadi video 60 detik butuh kira-kira 13–15 menit; ukur dari log dan sampaikan perkiraan yang berdasar hitungan. Render yang terputus dilanjutkan dengan perintah yang sama. Mengubah `cerita.py` atau suara membuat semua frame dirender ulang, sedangkan mengganti musik, handle, atau caption cukup dengan `rakit`.

### 5. Serah terima

`final` otomatis menjalankan verifikasi (jumlah frame, durasi, loudness, layar hitam atau beku) dan membuat `verifikasi.jpg`. Lihat lembar itu dari berkas jadi, perbaiki yang salah, baru kirim MP4 ke user. Pesannya singkat: durasi, hasil verifikasi, sumber suara, dan satu usulan caption postingan dengan 3–5 tagar.

## pengaturan.json

Isi hanya yang berbeda dari bawaan:

```json
{"handle": "@nama", "suara": "id-ID-ArdiNeural", "laju": "+18%", "nada": "+0Hz", "jeda": 0.16,
 "kata_per_caption": 2, "musik": "lagu.mp3", "vol_musik": 0.16, "vol_sfx": 0.5, "ekor": 0.5, "bloom": 0.30}
```

Suara wanita: `id-ID-GadisNeural`. `kata_per_caption: 1` memberi ritme lebih cepat. Musik bawaan dibangkitkan kode sehingga bebas klaim; lagu dari user harus yang memang boleh ia pakai.

## Episode berikutnya

Pemeran, set, dan benda yang dibuat untuk satu episode boleh diimpor dari proyek lama. Pertahankan penampilan tokoh utama, nama gang, dan suara supaya penonton mengenali serialnya. Yang harus selalu baru adalah premis dan benda utamanya.
