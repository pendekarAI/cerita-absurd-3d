# Kit: menulis cerita.py

Isi: [Kerangka](#kerangka) · [Aturan ruang](#aturan-ruang) · [Waktu](#waktu) · [Tokoh](#tokoh) · [Benda](#benda) · [Animasi benda](#animasi-benda) · [Set dan properti](#set-dan-properti) · [Kamera, langit, suara](#kamera-langit-suara) · [Resep](#resep) · [Pemecahan masalah](#pemecahan-masalah)

## Kerangka

```python
from lokasi import *            # sudah termasuk semua isi kit

T = Waktu(PROYEK)               # PROYEK disediakan otomatis
mulai("siang")                  # siang | sore | malam
set_gang(nama_ruko="TOKO SINAR ABADI", nama_warung="WARUNG BU SRI", nama_gang="GANG MELATI  RT 03")
K = kamera()

kamu = Tokoh("tokoh_utama", pos=(.35, 2, 0), wajah="senyum")
# ... lalu satu blok per kalimat naskah
```

Contoh lengkap yang sudah terbukti jalan: `contoh/jam-karet/cerita.py`. Baca itu sebelum menulis yang baru.

Skrip dijalankan dari atas ke bawah dan **merekam** gerak, bukan memutarnya. Untuk satu tokoh atau benda, tulis perintah berurutan menurut waktu. Kalau waktunya mundur, gerak baru otomatis diundur sampai gerak sebelumnya selesai.

## Aturan ruang

- Meter. +Z ke atas, +Y menjauh dari kamera, +X ke kanan layar.
- `hadap=0` menghadap kamera, `90` ke kanan layar, `-90` ke kiri, `180` membelakangi.
- Tinggi orang 1,75 m; titik tokoh ada di telapak kaki. Dada 1,1 m, mata 1,52 m.
- Panggung gang: x −2,3 sampai 2,3, y 0 sampai 10. Kamera biasanya di y −4 sampai 1.

## Waktu

- `T.kal(3)` awal kalimat 3, `T.akhir(3)` akhirnya, `T.total` durasi.
- `T.kata("karet")` kemunculan pertama kata berawalan itu; `T.kata("tarik", 3)` di kalimat 3; `T.kata("jam", 3, ke=2)` kemunculan kedua di kalimat 3. Kata yang tidak ada memunculkan pesan berisi daftar kata yang tersedia.

## Tokoh

`Tokoh(gaya, pos, hadap, pose, wajah, sederhana=False, **ubah)`

- Gaya: `tokoh_utama bapak ibu nenek anak pemuda petugas ojek`
- Ubah: `baju celana kulit warna_rambut warna_topi` (hex), `bawah` (pendek panjang rok sarung), `rambut` (pendek ikal panjang sanggul hijab peci topi helm botak), `alas` (sandal sepatu), `skala`, `kepala`, `pola_baju=("garis","#fff",12,"Z")`
- `sederhana=True` untuk figuran (satu wajah, ringan); `sederhana=["marah"]` menambah pilihan wajah.

| Perintah | Guna |
|---|---|
| `.pose(t, nama, dur=.28, wajah=None, **timpa)` | Pose: `berdiri sapa sorak bingung garuk tunjuk tunjuk_samping pegang lihat_hp dorong tarik panik pinggang silang capek duduk jongkok tidur naik_motor terjatuh` |
| `.wajah(t, nama)` | `senyum datar senang tawa kaget panik marah kesal sedih tidur capek curiga lega` |
| `.jalan(t0, t1, (x, y), lari=False, akhir="berdiri")` | Berjalan, langkah menyesuaikan jarak. Lari ±3–5 m/dtk, jalan ±1–1,5 m/dtk |
| `.ke(t, pos, dur, lengkung=0)` | Bergeser atau melompat (`lengkung` meter) |
| `.hadap(t, derajat atau (x, y))` | Menoleh badan |
| `.ayun(t0, t1, "pose_a", "pose_b", hz)` | Bolak-balik: melambai, menggedor, mengipas |
| `.pindah(t, pos, hadap)` | Teleport saat di luar layar |
| `.muncul(t)` `.hilang(t)` `.pegang(benda, "ka")` | |

Menimpa pose: `ka=(depan, samping, puntir, siku)` lengan kanan, `ki` lengan kiri, `kka/kki=(depan, samping, lutut)` kaki, `badan=(bungkuk, miring, putar)`, `kepala=(tunduk, miring, toleh)`, `turun` meter. Contoh merentangkan lengan: `kamu.pose(t, "pegang", ka=(30, 66, 0, 14), ki=(30, 66, 0, 14))`.

Titik yang pas: duduk di `sofa((0,1.9,0))` → tokoh `(x, 1.72, .10)`; tidur di `kasur((0,0,0))` → tokoh `(0, -.80, .63)` pose `tidur`; naik motor → `naiki(tokoh, motor)`.

## Benda

Semua mengembalikan objek yang bisa dianimasikan. Sudut tumpul dan garis tepi otomatis.

- `kotak((x,y,z), pos, warna, rot, bulat, garis)`, `silinder(r, tinggi, ...)`, `bola(r atau (x,y,z), ...)`
- `putaran([(radius, z), ...])` benda bubut: botol, gelas, pot, galon, lampu
- `pipa([(x,y,z), ...], r, warna)` tali, gagang, pagar; `kabel(a, b, turun)`
- `teks("ISI", ukuran, pos)`, `papan("BARIS\nDUA", (lebar, tinggi), pos, latar, tulis)`
- `grup(nama, pos)` lalu `induk=g` pada setiap bagian: cara merakit benda baru. Animasikan `g`.
- `jenis`: `toon` untuk pemeran dan properti, `halus` untuk latar, `nyala` untuk layar dan lampu.
- `pola`: `("garis", warna2, kerapatan, "X")`, `("kotak", warna2, skala)`, `("bintik", warna2, skala)`

Benda utama cerita hampir selalu perlu dirakit sendiri. Buat dari 5–20 bentuk dengan siluet jelas dan warna jenuh, tulis sebagai fungsi di `cerita.py`, dan periksa sendiri dulu dengan satu `cek --waktu`.

## Animasi benda

`muncul(o,t)` `hilang(o,t)` `geser(o,t,pos,dur,lengkung)` `putar(o,t,(rx,ry,rz),dur)` `skala(o,t,s,dur,pantul)` `goyang(o,t,dur,sudut,hz)` `debu(t,pos)` `emote(t, tokoh_atau_titik, jenis, dur, uk)` dengan jenis `seru tanya marah zzz hati keringat` atau teks bebas.

`skala` menerima `(x,y,z)` untuk meregang atau meninggikan. Titik nol benda menentukan arah tumbuh: letakkan bagian di atas z=0 supaya tumbuh ke atas dari tanah.

## Set dan properti

- `set_gang(...)`: jalan 5,4 m, ruko kiri, warung kanan, rumah, tiang, jemuran, pohon, gapura.
- `set_ruang_tamu(pusat=(100,0,0))`: 7×9 m, sofa di y=1,9, karpet di tengah, terbuka ke arah kamera. Letakkan jauh dari gang kalau memakai keduanya.
- `rumah ruko warung pohon palem tiang jemuran gapura pot pintu jendela atap`
- `sofa kasur meja motor hp jam`, `warga(n, pusat, sebar, wajah=("senyum","marah"), pose=...)`
- `gandakan(g, pos, rot)` menyalin rakitan dengan ringan (deretan, antrean, tumpukan).
- `bagian(g, "tombol")` untuk `hp`, `bagian(g, "panjang")`/`"pendek"` untuk jarum `jam`.

Lokasi lain (sawah, kantor, sekolah, pasar, jalan raya) dirakit dari bentuk dasar mengikuti pola fungsi di `scripts/lokasi.py`: latar `jenis="halus"` tanpa garis, benda depan `toon` bergaris. Kalau hasilnya bagus dan umum, tawarkan ke user untuk menambahkannya ke `lokasi.py`.

## Kamera, langit, suara

- `K.shot(t, pos, lihat, lensa=26, dorong=.07, geser_=(0,0,0), masuk=.45, potong=False)`; lihat `penyutradaraan.md`.
- `waktu(t, "malam", dur=.35)`
- `bunyi(t, nama, vol)`: `pop whoosh debuk boing karet jepret ding tring klik peluit ngorok mesin seret kejut`, atau nama berkas di `PROYEK/sfx/`.
- `kilat(t)` kilat putih untuk kilas balik.

## Resep

```python
# benda tumbuh bertahap
for n, s in ((3, 1.4), (5, 2.1), (7, 3.4)):
    skala(G, T.kata("tinggi", n), (1, 1, s), .4); bunyi(T.kata("tinggi", n), "debuk")

# deretan yang bertambah satu per satu
for i in range(12):
    g = gandakan(asli, (0, 3 + i * 1.6, 0)); muncul(g, t0 + i * .09); bunyi(t0 + i * .09, "pop", .4)

# belanja lewat HP
h = hp((x, y - .8, 1.35), "TOKO KILAT", "KAMBING HITAM", "Rp 99.000"); muncul(h, t); bunyi(t + .6, "klik"); skala(bagian(h, "tombol"), t + .6, .85, .1, 0); hilang(h, t + 1.4)

# motor melintas menutupi kamera (pengganti cut)
m = motor((-.6, 14, 0)); p = naiki(Tokoh("ojek", pose="naik_motor", sederhana=True), m); geser(m, t, (-.9, -6, 0), 1.1); bunyi(t, "mesin")

# kilas balik
kilat(t); K.shot(t, (100, -3.5, 1.4), (100, 1.5, 1.2), potong=True)
```

## Pemecahan masalah

- `cek` menampilkan `PERINGATAN kamera < 0.45 m dari '...'`: geser jalur kamera ke x = −1…−1,5 atau naikkan. Biarkan hanya kalau pelintasannya memang disengaja.
- `Render gagal` disertai Traceback menunjuk baris di `cerita.py`.
- Benda berkedip di sambungan: dua permukaan berimpit, geser 1–2 cm.
- Garis tepi terlalu tebal pada benda yang diperkecil atau diperbesar: atur `garis=` saat membuat.
- Membuka di Blender untuk disunting tangan: jalankan `jalankan.py` dengan `--mode blend --keluar FOLDER`.
