# Petunjuk untuk agen AI

Repo ini berisi satu skill: `cerita-absurd-3d-by-megabagus`, untuk membuat video cerita absurd 3D kartun lewat Blender. Folder skill-nya:

```text
plugin/skills/cerita-absurd-3d-by-megabagus/
```

## Kalau user meminta memasang skill dari repo ini

Salin **seluruh** folder skill di atas (bukan hanya `SKILL.md`, dan bukan seluruh repo) ke folder skill milik aplikasi yang sedang dipakai:

| Aplikasi | Semua proyek | Satu proyek |
|---|---|---|
| ChatGPT desktop / Codex | `~/.agents/skills/` (atau lewat `$skill-installer`) | `<proyek>/.agents/skills/` |
| Google Antigravity | `~/.gemini/config/skills/` | `<proyek>/.agents/skills/` |
| Claude Code | `claude plugin marketplace add pendekarAI/cerita-absurd-3d`, lalu `claude plugin install cerita-absurd-3d-by-megabagus@megabagus-cerita-absurd-3d` | `<proyek>/.claude/skills/` |

- Antigravity juga membaca `~/.agents/skills/`, jadi satu salinan di sana cukup untuk Codex dan Antigravity.
- Nama folder tujuan tetap `cerita-absurd-3d-by-megabagus`.
- Kalau folder itu sudah ada, tanyakan ke user sebelum menggantinya.
- Setelah selesai, pastikan `SKILL.md` ada di folder tujuan, lalu minta user membuka percakapan baru.
- Jangan memasang Blender, ffmpeg, atau paket Python saat pemasangan. Itu dilakukan saat skill dipakai, dengan izin user.

## Kalau user langsung meminta dibuatkan video

Baca `SKILL.md` di folder skill dan ikuti alurnya. Bekerjalah di folder proyek terpisah, bukan di dalam repo ini. Komunikasi dengan user memakai Bahasa Indonesia.

## Lisensi

Non-komersial, termasuk video hasilnya. Lihat `LICENSE`.
