from lokasi import *

T = Waktu(PROYEK)
mulai("siang")
set_gang()
K = kamera()

# ---- pemeran & properti
kamu = Tokoh("tokoh_utama", pos=(.35, 6.2, 0), wajah="panik")
J = jam((.35, 1.30, .98), r=.27)
surya = grup("surya", (1.9, 17, 10.2)); bola((1.15, .30, 1.15), (0, 0, 0), "#ffc928", garis=.04, jenis="nyala", induk=surya)
for i in range(12):
    s = grup("sinar", (0, .1, 0), (0, i * 30, 0), surya); kotak((.26, .12, .62), (0, 0, 1.62), "#ff9f1c", bulat=.05, garis=.03, induk=s, jenis="nyala")
for s in (-1, 1):
    bola((.19, .05, .24), (s * .40, -.30, .18), "#ffffff", garis=.03, jenis="nyala", induk=surya); bola((.07, .04, .09), (s * .40, -.36, .16), "#1b1012", garis=0, jenis="nyala", induk=surya)
mul = bola((.20, .05, .26), (0, -.30, -.42), "#7a1f12", garis=.03, jenis="nyala", induk=surya)
W = warga(6, (0, 9.6, 0), (4.4, 1.6), wajah=("capek", "marah"), pose="capek", gaya=("bapak", "ibu", "ojek", "nenek", "pemuda", "anak"))
for w in W:
    w.muncul(T.kal(4) + .1)      # belum ada di awal supaya video menyambung mulus saat diulang

# ---- 1. telat, lalu beli jam karet
t = T.kata("jam", 1)
kamu.jalan(0, t - .55, (.35, 1.75), lari=True, akhir="berdiri"); bunyi(.05, "whoosh", .6)
kamu.hadap(t - .5, 0, .2); kamu.pose(t - .15, "pegang", .2, wajah="senang")
muncul(J, t); bunyi(t, "pop"); debu(t, (.35, 1.0, .75))
K.shot(0, (-.1, -3.6, 1.05), (.25, 5.5, 1.25), lensa=25, dorong=.05)
K.shot(T.kata("tinggal", 1), (.1, -1.7, 1.45), (.35, 1.6, 1.12), lensa=25, masuk=.6)

# ---- 2-3. karet ditarik, waktu melar
a = T.kata("karet", 2); goyang(J, a, .7, 9, 6); bunyi(a, "boing"); kamu.wajah(a, "kaget")
K.shot(T.kal(2), (-.75, -.95, 1.35), (.35, 1.3, 1.10), lensa=25)
b = T.kata("tarik", 2); kamu.pose(b - .1, "pegang", .25, wajah="tawa", ka=(38, 34, 0, 40), ki=(38, 34, 0, 40)); skala(J, b, (1.45, 1, .92), .35); bunyi(b, "karet", .8)
c = T.kata("tarik", 3); K.shot(T.kal(3), (.35, -2.7, 1.3), (.35, 1.6, 1.12), lensa=25)
d = T.kata("tiga", 3); kamu.pose(c, "pegang", .4, ka=(30, 66, 0, 14), ki=(30, 66, 0, 14)); skala(J, c, (2.1, 1, .86), .7, .06); bunyi(c, "karet")
putar(bagian(J, "panjang"), c, (0, 1080, 0), d - c + .5); putar(bagian(J, "pendek"), c, (0, 90, 0), d - c + .5); bunyi(d, "ding", .7)
e = T.kata("telat", 3); kamu.wajah(e, "senang")

# ---- 4. matahari tertahan
f = T.kata("mataharinya", 4); K.shot(T.kal(4), (-1.5, 1.4, 1.9), (1.5, 17, 8.8), lensa=30, masuk=.5, dorong=.05); bunyi(T.kal(4), "whoosh")
goyang(surya, f + .2, 2.2, 5, 5); skala(mul, f + .5, (1.4, 1, 1.4), .3); emote(f + .5, (3.1, 16, 11.4), "keringat", 2.0, 1.3)
g = T.kata("siangnya", 4); K.shot(g, (-.75, -.6, 1.4), (.35, 1.9, 1.32), lensa=26, masuk=.5); kamu.wajah(g, "capek"); emote(g + .4, (.72, 1.6, 1.78), "keringat", 1.4, .22); kamu.hadap(g, -20)

# ---- 5. sekampung kepanasan dan mencari
h = T.kal(5); K.shot(h, (-1.0, 3.6, 1.6), (0, 9.4, 1.05), lensa=25, masuk=.45); bunyi(h, "whoosh", .7)
for i, w in enumerate(W):
    emote(h + .3 + i * .07, w, "keringat", .8, .2)
n = T.kata("nyariin", 5)
for i, w in enumerate(W):
    w.pose(n + i * .04, "tunjuk", .25, wajah="marah"); w.ke(n + .1, (w.pos.x * .8, w.pos.y - 3.6, 0), 1.3); emote(n + .15 + i * .05, w, "marah", 1.0, .3)
bunyi(n, "kejut", .7); K.shot(n, (-1.3, 1.2, 2.1), (.1, 6.6, .9), lensa=24, masuk=.35)

# ---- 6. lepas: jepret, malam
l = T.kal(6); K.shot(l, (.35, -2.5, 1.3), (.35, 1.6, 1.15), lensa=25, masuk=.4); kamu.hadap(l, 0); kamu.wajah(l, "kaget")
s = T.kata("jepret", 6); kamu.pose(s - .06, "sorak", .2, wajah="kaget"); skala(J, s, (.35, 1, 1.5), .09, 0); skala(J, s + .09, 1, .35, .3); goyang(J, s + .4, .7, 14, 8); bunyi(s, "jepret", 1.2); bunyi(s + .08, "boing", .8)
geser(J, s, (.35, .95, .29), .4, .5); debu(s + .4, (.35, .9, .1)); bunyi(s + .4, "debuk", .7)
m = T.kata("malam", 6); waktu(m - .12, "malam", .35); bunyi(m - .1, "whoosh"); hilang(surya, m - .2)
K.shot(m - .1, (.2, -4.0, 1.0), (.3, 5, 2.6), lensa=24, masuk=.6)

# ---- 7-8. lega, pagi, telat lagi (menyambung ke awal)
q = T.kal(7); K.shot(q, (.0, -.8, 1.5), (.35, 1.75, 1.30), lensa=26, masuk=.45); kamu.pose(q, "berdiri", .3, wajah="lega", badan=(6, 0, 0))
for w in W:
    w.hilang(q)
r = T.kata("besok", 7); waktu(r - .1, "siang", .35); bunyi(r, "tring", .8); kamu.pose(r + .2, "panik", .22, wajah="panik"); emote(r + .25, kamu, "seru", .5, .34); bunyi(r + .25, "kejut", .6)
u = T.kal(8); K.shot(u - .1, (-.1, -3.6, 1.05), (.25, 5.5, 1.25), lensa=25, masuk=.4, dorong=0); kamu.jalan(u, T.total + .1, (.35, 6.4), lari=True); bunyi(u, "whoosh", .8); debu(u, (.35, 1.8, .1)); hilang(J, u)
