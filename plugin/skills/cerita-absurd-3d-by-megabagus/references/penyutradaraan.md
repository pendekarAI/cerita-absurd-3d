# Penyutradaraan: satu take tanpa putus

Isi: [Hasil bedah](#hasil-bedah-video-acuan) · [Kamera](#kamera) · [Sinkron ke kata](#sinkron-ke-kata) · [Akting](#akting) · [Perpindahan tempat dan waktu](#perpindahan-tempat-dan-waktu) · [Komposisi](#komposisi-916) · [Suara](#suara) · [Kesalahan yang sering terjadi](#kesalahan-yang-sering-terjadi)

## Hasil bedah video acuan

| Unsur | Temuan terukur |
|---|---|
| Format | 9:16, 30 fps, 82–102 detik, loudness −14,1 LUFS |
| Potongan | Praktis nol. Seluruh video adalah satu gerak kamera menyambung; kilas balik disembunyikan di balik kilat putih ±0,8 detik |
| Ritme | Ada kejadian visual baru tiap 1–2 detik; komposisi kamera berganti tiap 2–4 detik |
| Rupa | 3D dengan bayangan tegas dua nada, garis tepi hitam pada tokoh dan properti, latar tanpa garis tebal dan berbayang halus, langit biru jenuh berawan, pendar tipis, blur gerak saat kamera menyapu |
| Caption | 1–2 kata, HURUF BESAR, Montserrat tebal, putih bergaris hitam, tengah, di ±72% tinggi layar, ganti seketika tanpa animasi, tidak pernah kosong |
| Handle | Kecil transparan di kiri atas; sesekali tercetak di benda utama |
| Suara | Satu narator pria santai, ±2,9–3,0 kata/detik, jeda 0,1–0,35 detik; di bawahnya ada alas bunyi dan efek pada kejadian penting |

Cara produksi aslinya tidak diketahui; kit ini mencapai rupa yang setara lewat Blender EEVEE yang digerakkan kode.

## Kamera

`K.shot(t, pos, lihat, lensa, dorong, masuk)` berarti: mulai bergerak ke komposisi ini pada detik t, sampai setelah `masuk` detik, lalu terus merayap mendekat sampai shot berikutnya. Kamera tidak pernah diam total; rayapan itulah yang memberi rasa satu take.

- Satu shot per anak kalimat penting: 2–4 detik per shot, 15–25 shot untuk 60 detik.
- `masuk=.35–.5` untuk sapuan cepat (blur gerak menutupi perpindahan), `.7–1.0` untuk mengikuti benda.
- Lensa 24–26 (lebar) untuk hampir semua shot; 30–36 hanya untuk detail. Lebar membuat gerak terasa dan gang terlihat dalam.
- Tinggi kamera: 1,0–1,6 m untuk akting; 4–8 m saat ingin memamerkan skala (deretan, kerumunan, benda raksasa). Naikkan ketinggian seiring benda utama tumbuh.
- Variasikan jarak: lebar → sedang → dekat wajah saat reaksi → lebar lagi. Dua shot berturut-turut jangan punya jarak dan sudut yang sama.
- Kamera berpindah lewat ruang kosong. Tokoh utama biasanya di x = 0,35; lewatkan kamera di x = −1 sampai −1,5. `studio.py cek` melaporkan `PERINGATAN kamera < 0.45 m` kalau ada tabrakan.
- Pelintasan yang disengaja (motor lewat menutupi layar, menembus jendela) justru bagus sebagai pengganti cut.

## Sinkron ke kata

Kejadian muncul **pada kata yang menyebutnya**, bukan di awal kalimat. Pakai `T.kata("kasur", 6)` (kata "kasur" di kalimat 6), bukan angka detik yang diketik manual. Dengan begitu, mengubah naskah atau suara tidak merusak sinkron.

- Persiapan gerak (menoleh, mengangkat tangan) 0,1–0,2 detik sebelum kata; puncaknya tepat di kata.
- Reaksi wajah 0,1–0,3 detik setelah kejadian.
- Kamera mulai berangkat di awal kalimat supaya sudah sampai saat katanya diucapkan.
- Setiap benda baru datang dengan `muncul` + `bunyi("pop")` + `debu`. Tiga hal itu bersama-sama membuatnya terasa punya bobot.

## Akting

- Setiap 1–2 detik harus ada pose atau wajah yang berubah pada tokoh yang sedang dibicarakan. Tokoh yang berdiri diam lebih dari 2 detik terasa mati.
- Pose terbaca sebagai siluet: lengan keluar dari badan, tidak menutup wajah.
- Wajah berganti seketika seperti komik. Pasangan yang efektif: `senang` → `kaget` → `capek`.
- Tokoh utama selalu terlihat bekerja: mendorong, menarik, mengangkat, memasang. Solusi yang muncul sendiri kurang lucu daripada solusi yang ia pasang dengan bangga.
- Tokoh pendukung bereaksi satu langkah lebih lambat daripada tokoh utama.
- Kerumunan: 5–8 orang sudah terasa sekampung di gang 5 meter. Geser waktu masing-masing 0,04–0,07 detik supaya tidak serempak seperti robot.

## Perpindahan tempat dan waktu

- **Siang ke malam:** `waktu(t, "malam", .35)` di tempat yang sama, tanpa cut. Paling murah dan paling berkesan untuk "besoknya" dan "semalaman".
- **Kilas balik atau khayalan:** `kilat(t)` + `K.shot(t, ..., potong=True)`.
- **Dalam ke luar rumah:** bangun kedua set di dunia yang sama, lewatkan kamera melalui pintu atau jendela. Kalau repot, sembunyikan dengan `kilat`.
- **Belanja daring:** `hp()` raksasa memenuhi layar, tombol berubah, lalu barang datang.
- **Tampak potongan:** benda utama dibuka seperti diorama supaya isi dan luarnya terlihat bersamaan. Sangat efektif untuk "ternyata di dalamnya…".
- **Mengulang mulus:** komposisi, waktu, dan pemeran di frame terakhir dibuat sama dengan frame pertama.

## Komposisi 9:16

- Aksi di 25–65% tinggi layar. Sepertiga bawah sengaja jalan atau lantai kosong untuk caption dan tombol aplikasi.
- Frame pertama harus sudah memuat tokoh yang jelas (tinggi ≥ 20% layar) dan sedang bergerak, karena itu yang dilihat saat orang menggulir.
- Tokoh utama satu warna baju yang tidak dipakai siapa pun di adegan.
- Benda utama berwarna paling jenuh. Latar pastel.

## Suara

- Narasi dominan. Musik petik tipis, turun otomatis saat ada suara.
- SFX hanya untuk kejadian yang terlihat: 1–2 per detik paling banyak. Pasangan: muncul → `pop`; jatuh → `debuk`; sapuan kamera besar → `whoosh`; berhasil → `ding`/`tring`; kaget → `kejut`; elastis → `boing`/`karet`; lepas → `jepret`; kendaraan → `mesin`; ditarik → `seret`.
- Jangan menaruh SFX keras tepat di kata kunci lelucon; geser 0,05–0,1 detik sesudahnya.

## Kesalahan yang sering terjadi

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Terasa seperti slideshow | Setiap kalimat hanya satu gambar | Pecah per anak kalimat, tambah reaksi |
| Penonton pusing | Kamera menyapu tiap detik atau `masuk` < 0,3 terus-menerus | Tahan 2–4 detik, sisakan sapuan untuk pergantian ide |
| Lelucon lewat begitu saja | Benda muncul sebelum disebut | Kunci ke `T.kata(...)` |
| Skala tidak terasa | Kamera ikut mundur seiring benda membesar | Pertahankan tokoh sebagai pembanding, kamera naik atau mendongak |
| Tokoh melayang atau tenggelam | Pose duduk/jongkok pada tinggi yang salah | Atur z posisi, lihat `cek --rapat` |
| Wajah tidak kelihatan | Tokoh menunduk atau membelakangi kamera | `kepala=(-10,0,0)`, `hadap(t, 0)` |
