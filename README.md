# Cerita Absurd 3D by Megabagus

**Dari satu ide konyol menjadi video 3D kartun vertikal yang siap tayang.** Agen AI menulis naskah "Kalau kamu…, kamu tinggal…", menyusun tokoh dan kampungnya, menggerakkan kamera dalam satu take, lalu menambahkan suara narator, SFX, musik, dan caption. Semua dirender lewat kode di Blender pada komputer Anda, tanpa AI pembuat video.

Bisa dipakai di **Codex**, **Google Antigravity**, dan **Claude Code**.

![Potongan gambar dari video contoh "jam karet"](plugin/skills/cerita-absurd-3d-by-megabagus/contoh/jam-karet/hasil.jpg)

Gambar di atas diambil dari video contoh 21 detik tentang orang yang membeli *jam karet* sungguhan. [Naskahnya](plugin/skills/cerita-absurd-3d-by-megabagus/contoh/jam-karet/naskah.txt) dan [kode adegannya](plugin/skills/cerita-absurd-3d-by-megabagus/contoh/jam-karet/cerita.py) ikut disertakan.

## Pasang

### Codex

Ketik di Codex:

```text
$skill-installer install https://github.com/pendekarAI/cerita-absurd-3d/tree/main/plugin/skills/cerita-absurd-3d-by-megabagus
```

Atau salin folder [`plugin/skills/cerita-absurd-3d-by-megabagus`](plugin/skills/cerita-absurd-3d-by-megabagus) ke `~/.agents/skills/` (di Windows: `%USERPROFILE%\.agents\skills\`). Setelah itu buka percakapan baru, lalu panggil skill-nya dengan mengetik `$`.

### Google Antigravity

Ketik di panel agen:

```text
Install skill dari repo ini: https://github.com/pendekarAI/cerita-absurd-3d
```

Atau salin folder [`plugin/skills/cerita-absurd-3d-by-megabagus`](plugin/skills/cerita-absurd-3d-by-megabagus) ke salah satu lokasi ini, lalu mulai percakapan baru dan ketik `/cerita-absurd-3d-by-megabagus`:

- semua proyek: `~/.gemini/config/skills/` (Windows: `%USERPROFILE%\.gemini\config\skills\`)
- satu proyek: `<folder-proyek>/.agents/skills/`

Antigravity juga membaca `~/.agents/skills/`, jadi satu salinan di sana cukup untuk Codex dan Antigravity.

### Claude Code

```sh
claude plugin marketplace add pendekarAI/cerita-absurd-3d
claude plugin install cerita-absurd-3d-by-megabagus@megabagus-cerita-absurd-3d
```

Skill ini menjalankan Blender, jadi pakailah di aplikasi yang bekerja di komputer Anda, bukan versi web.

## Cara pakai

Cukup satu ide pendek:

```text
Buatkan video cerita absurd tentang kambing hitam.
```

```text
Buat cerita 3D "kalau kamu tinggal" soal panjang tangan, 60 detik, handle @namasaya.
```

```text
Buat video cerita absurd dari naskah ini, narasinya pakai rekaman suara saya.
```

Agen menampilkan naskah untuk Anda setujui, mengirim video pratinjau, lalu merender MP4 1080x1920 30 fps dan memeriksa hasilnya.

## Kebutuhan

- **Blender 4.5+**. Skill ini dibuat dan diuji di Blender 5.3 pada Windows; macOS dan Linux belum diuji.
- **ffmpeg**, dan **Python 3.10+** dengan `numpy`, `pillow`, dan `edge-tts`. Tambahkan `scipy` dan `faster-whisper` kalau memakai rekaman suara sendiri.
- **Kartu grafis** sangat disarankan. Di RTX 4060, video 21 detik dirender hampir 5 menit; video 60 detik diperkirakan 13–15 menit.
- **Internet** untuk suara otomatis. `edge-tts` memakai layanan daring Microsoft, jadi teks naskah dikirim ke sana. Kalau memakai rekaman sendiri, skill tidak mengirim apa pun ke layanan itu; rekaman ditranskrip di komputer Anda dengan model Whisper yang diunduh sekali.

Codex dan Antigravity bisa meminta izin saat skill memakai internet atau menjalankan Blender. Tanpa izin itu, langkah suara dan render akan gagal.

## Yang tersedia

- Dua lokasi siap pakai: gang kampung dan ruang tamu, dengan suasana siang, sore, dan malam. Lokasi lain dirakit agen saat dibutuhkan.
- Tujuh gaya tokoh ber-rig yang warna, rambut, dan pakaiannya bisa diubah, lengkap dengan pose dan ekspresi wajah.
- SFX dan musik yang dibangkitkan kode, tanpa rekaman pihak lain.

## Isi repo

| Lokasi | Isi |
|---|---|
| [`SKILL.md`](plugin/skills/cerita-absurd-3d-by-megabagus/SKILL.md) | Alur kerja utama |
| [`references/`](plugin/skills/cerita-absurd-3d-by-megabagus/references) | Panduan naskah, penyutradaraan, dan penulisan adegan |
| [`scripts/`](plugin/skills/cerita-absurd-3d-by-megabagus/scripts) | Tokoh, lokasi, kamera, suara, render, dan verifikasi |
| [`contoh/jam-karet/`](plugin/skills/cerita-absurd-3d-by-megabagus/contoh/jam-karet) | Proyek contoh yang bisa langsung dirender |
| [`AGENTS.md`](AGENTS.md) | Petunjuk untuk agen AI yang diarahkan ke repo ini |

---

Dikembangkan oleh **Mega Bagus Herlambang** · [megabagus.id](https://megabagus.id) · [github.com/pendekarAI](https://github.com/pendekarAI)

<sub>**Lisensi.** Hanya untuk pemakaian non-komersial, termasuk video yang dibuat dengannya. Kode: PolyForm Noncommercial 1.0.0. Panduan dan gambar: CC BY-NC 4.0. Font: SIL OFL 1.1. Pemakaian komersial perlu izin tertulis. Detail di [LICENSE](LICENSE).</sub>
