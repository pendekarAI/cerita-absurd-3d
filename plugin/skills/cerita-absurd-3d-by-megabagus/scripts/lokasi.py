"""lokasi.py - set dan properti siap pakai. from lokasi import * (sudah termasuk kit).

Arah: jalan memanjang ke +Y, kamera biasanya di y kecil melihat ke +Y. Benda punya depan menghadap -Y.
"""
from kit import *
import kit


def gandakan(g, pos, rot=(0, 0, 0), induk=None):
    """Salin satu grup beserta isinya; mesh dipakai bersama sehingga ringan."""
    def salin(o, p):
        n = o.copy(); bpy.context.scene.collection.objects.link(n); n.parent = p; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for c in o.children:
            salin(c, n)
        return n
    n = salin(g, induk); n.location = pos; n.rotation_euler = [rad(r) for r in rot]
    return n


# ---------------------------------------------------------------- unsur kampung
def atap(lebar, dalam, pos, rot=(0, 0, 0), warna="#e0703a", induk=None):
    """Genteng bergelombang. Miring turun ke arah -Y (atur lewat rot x)."""
    nx, ny = max(8, int(lebar / .055)), max(2, int(dalam / .30)); v, f = [], []
    for j in range(ny):
        for e in (0, 1):
            for i in range(nx + 1):
                x = -lebar / 2 + lebar * i / nx
                v.append((x, dalam * (j + e * 1.02) / ny, .035 * math.sin(x * 2 * math.pi / .28) + (.05 if e == 0 else .0)))
    for r in range(ny * 2 - 1):
        for i in range(nx):
            a = r * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = mesh("atap", v, f, mat(warna, "halus"), True, induk); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .03
    o.modifiers.new("e", "EDGE_SPLIT").split_angle = rad(40)
    o.location = pos; o.rotation_euler = [rad(r) for r in rot]
    return o


def pintu(pos, warna="#2f7fc1", induk=None, nomor=None):
    g = grup("pintu", pos, induk=induk)
    kotak((.98, .10, 2.12), (0, 0, 1.06), "#f3efe6", garis=0, induk=g, jenis="halus"); kotak((.82, .08, 2.0), (0, -.03, 1.0), warna, induk=g, garis=.004)
    for z, h in ((1.45, .75), (.55, .70)):
        kotak((.56, .02, h), (0, -.075, z), warna, induk=g, garis=.004)
    bola(.03, (.32, -.10, 1.0), "#e8c04a", induk=g, garis=.003)
    if nomor:
        papan(str(nomor), (.2, .14), (.68, -.02, 1.75), "#2456c7", induk=g)
    return g


def jendela(pos, uk=(1.2, 1.0), warna="#f3efe6", induk=None, teralis=True):
    g = grup("jendela", pos, induk=induk); w, h = uk
    kotak((w + .14, .10, h + .14), (0, 0, 0), warna, garis=0, induk=g, jenis="halus"); kotak((w, .04, h), (0, -.05, 0), "#5b86a8", garis=0, induk=g, jenis="jendela", bulat=0)
    kotak((w + .24, .18, .06), (0, -.06, -h / 2 - .09), warna, garis=.004, induk=g)
    if teralis:
        for i in range(1, 7):
            kotak((.018, .018, h), (-w / 2 + w * i / 7, -.085, 0), "#28324a", garis=0, induk=g, bulat=0)
        for z in (-h * .25, h * .25):
            kotak((w, .018, .018), (0, -.085, z), "#28324a", garis=0, induk=g, bulat=0)
    return g


def pot(pos, warna="#d2553a", induk=None, tinggi=.55, seed=1):
    g = grup("pot", pos, induk=induk); putaran([(.10, 0), (.15, .24), (.17, .24), (.17, .29), (.14, .29), (.14, .26)], warna=warna, induk=g, garis=.005)
    r = random.Random(seed); v, f = [], []
    for i in range(15):
        a = r.uniform(0, 6.28); t = r.uniform(.25, .75); L = tinggi * r.uniform(.7, 1.1); o = len(v)
        for k in range(6):
            s = k / 5; c = Vector((math.cos(a) * L * t * s, math.sin(a) * L * t * s, .27 + L * (s - .45 * t * s * s))); w = .045 * math.sin(math.pi * min(1, .12 + s * .88)) + .002
            n = Vector((-math.sin(a), math.cos(a), 0)) * w; v += [c - n, c + n]
        f += [(o + 2 * k, o + 2 * k + 1, o + 2 * k + 3, o + 2 * k + 2) for k in range(5)]
    mesh("daun", v, f, mat("#3fae49", "toon"), True, g)
    return g


def pohon(pos, skala_=1.0, seed=1, buah="#ffb52e", n=1500):
    """Pohon rindang dari ribuan helai daun."""
    g = grup("pohon", pos); g.scale = (skala_,) * 3; r = random.Random(seed)
    putaran([(.30, 0), (.20, .5), (.16, 1.6), (.13, 2.6)], warna="#7a5236", induk=g, garis=.010)
    for a, l in ((40, 1.3), (160, 1.2), (280, 1.4)):
        pipa([(0, 0, 1.7), (.4 * math.cos(rad(a)), .4 * math.sin(rad(a)), 2.3), (l * math.cos(rad(a)), l * math.sin(rad(a)), 2.9)], .08, "#7a5236", induk=g)
    P = [((0, 0, 3.4), 1.25), ((.95, .2, 3.0), .95), ((-.9, -.1, 3.05), 1.0), ((.2, .8, 3.0), .95), ((-.1, -.85, 2.95), .9), ((.3, 0, 4.1), .8)]
    for c, R in P:
        bola((R * .86, R * .86, R * .72), c, "#23793a", induk=g, garis=0)
    v, f, mi = [], [], []
    for i in range(n):
        c, R = P[i % len(P)]; d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) * .9)).normalized(); p = Vector(c) + Vector((d.x, d.y, d.z * .84)) * R * r.uniform(.84, 1.04)
        t = (d + Vector((0, 0, -.9)) + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 0))).normalized(); s = t.cross(d); s = s.normalized() if s.length > .01 else Vector((1, 0, 0))
        L, W = r.uniform(.22, .34), r.uniform(.05, .075); o = len(v); v += [p, p + t * L * .45 + s * W + d * .03, p + t * L, p + t * L * .45 - s * W + d * .03]
        f += [(o, o + 1, o + 2, o + 3)]; mi.append(r.choice((0, 0, 1, 1, 2)))
    mesh("daun", v, f, [mat("#35a63f"), mat("#2c9038"), mat("#5cc04a")], False, g, idx=mi)
    for i in range(12 if buah else 0):
        a = r.uniform(0, 6.28); bola((.075, .075, .095), (1.45 * math.cos(a), 1.35 * math.sin(a), r.uniform(2.5, 3.3)), buah, induk=g)
    return g


def palem(pos, tinggi=5.0, seed=1):
    g = grup("palem", pos); r = random.Random(seed); m = r.uniform(-.5, .5)
    pipa([(m * (i / 6) ** 2, 0, tinggi * i / 6) for i in range(7)], .13, "#8a6844", induk=g); v, f = [], []
    for i in range(11):
        a = 6.283 * i / 11 + r.uniform(-.2, .2); L = r.uniform(1.7, 2.2); T = Vector((math.cos(a), math.sin(a), 0)); S = Vector((-math.sin(a), math.cos(a), 0))
        for k in range(16):
            s = k / 15; c = Vector((m, 0, tinggi)) + T * L * s + Vector((0, 0, .75 * s - 1.7 * s * s)); w = .55 * math.sin(math.pi * (.12 + .84 * s))
            for sg in (-1, 1):
                o = len(v); q = c + S * sg * w + T * .22 + Vector((0, 0, -.28 * w)); v += [c - T * .045, c + T * .045, q]; f.append((o, o + 1, o + 2))
    mesh("daun", v, f, mat("#2f9a4b"), False, g)
    return g


def tiang(pos, induk=None, h=6.6):
    g = grup("tiang", pos, induk=induk); putaran([(.12, 0), (.085, h)], warna="#aeb6c4", induk=g, garis=0, jenis="halus", seg=14)
    for z in (h - .35, h - .95):
        kotak((1.5, .08, .08), (0, 0, z), "#7c8494", induk=g, garis=0)
        for x in (-.65, -.25, .25, .65):
            silinder(.035, .14, (x, 0, z + .1), "#3c4660", induk=g, garis=0, seg=10)
    silinder(.17, .55, (.0, -.22, h - 1.6), "#8d95a6", induk=g, garis=0)
    return g


def rumah(warna="#64c6bd", warna_pintu="#2f7fc1", panjang=6.0, seed=1, nomor=None):
    """Rumah kampung satu lantai, muka menghadap -Y, titik nol di tengah kaki dinding depan."""
    g = grup("rumah"); r = random.Random(seed); w = panjang
    kotak((w, 4.5, 2.9), (0, 2.25, 1.45), warna, garis=0, bulat=0, jenis="halus", induk=g); kotak((w + .04, 4.5, .35), (0, 2.24, .175), "#e8e2d4", garis=0, bulat=0, jenis="halus", induk=g)
    atap(w + .5, 3.4, (0, -.85, 2.72), (24, 0, 0), r.choice(("#e0703a", "#d8632f", "#c8553a")), g); kotak((w + .5, .10, .16), (0, -.84, 2.72), "#f3efe6", garis=0, bulat=0, jenis="halus", induk=g)
    b = -1 if r.random() < .5 else 1
    pintu((b * w * .02 + b * .55, -.02, .02), warna_pintu, g, nomor); jendela((-b * w * .27, -.02, 1.45), induk=g); jendela((b * w * .37, -.02, 1.5), (.75, .85), induk=g)
    if r.random() < .7:  # AC luar
        a = grup("ac", (-b * w * .08, -.22, 2.15), induk=g); kotak((.8, .34, .52), (0, 0, 0), "#e9ecef", induk=a, garis=.004); silinder(.19, .02, (-.12, -.175, 0), "#44506a", (90, 0, 0), induk=a, garis=0)
    for i in range(r.randint(1, 3)):
        pot((r.uniform(-.42, .42) * w, -.32, 0), r.choice(("#d2553a", "#3b6fd4", "#e9b63b", "#d868a8")), g, r.uniform(.4, .7), seed * 7 + i)
    return g


def ruko(nama="TOKO SINAR ABADI", warna="#eef2f5", aksen="#1c9a98"):
    g = grup("ruko"); kotak((6, 5, 6.2), (0, 2.5, 3.1), warna, garis=0, bulat=0, jenis="halus", induk=g); kotak((6.2, .9, .22), (0, -.1, 3.05), aksen, garis=0, induk=g); kotak((6.2, 5.2, .35), (0, 2.45, 6.3), aksen, garis=0, induk=g)
    for x in (-1.5, 1.5):
        kotak((2.7, .08, 2.75), (x, -.02, 1.4), "#2f6fd0", garis=0, bulat=0, jenis="halus", induk=g)
        for i in range(17):
            kotak((2.7, .06, .10), (x, -.07, .12 + i * .16), "#3b82e6", garis=0, bulat=.02, induk=g)
        for q in (-.62, .62):
            jendela((x + q, -.02, 4.6), (1.05, 1.5), aksen, g, False)
    papan(nama, (5.2, .72), (0, -.60, 3.55), "#c8202c", induk=g)
    return g


def warung(nama="WARUNG BU SRI"):
    g = grup("warung"); r = random.Random(3); kotak((6, .15, 3.0), (0, 1.6, 1.5), "#58b9a6", garis=0, bulat=0, jenis="halus", induk=g); kotak((6, .5, 1.0), (0, 0, .5), "#cfc79a", garis=0, bulat=.02, jenis="halus", induk=g); kotak((6.1, .7, .07), (0, -.02, 1.03), "#a9764a", induk=g)
    for x in (-3, 3):
        kotak((.12, 1.7, 3.0), (x, .8, 1.5), "#58b9a6", garis=0, bulat=0, jenis="halus", induk=g)
    W = ("#e63946", "#ffb703", "#2a9d8f", "#4361ee", "#f28ac0", "#8ac926")
    for z in (1.35, 1.75, 2.15):
        kotak((5.6, .32, .05), (0, 1.40, z), "#a9764a", garis=0, induk=g)
        for i in range(19):
            silinder(.085, .24, (-2.6 + i * .29, 1.36, z + .15), r.choice(W), induk=g, garis=.004, seg=12)
    for i in range(6):
        silinder(.12, .30, (-2.4 + i * .8, -.05, 1.22), r.choice(W), induk=g, garis=.004); silinder(.10, .05, (-2.4 + i * .8, -.05, 1.395), "#f4f1ea", induk=g, garis=.003)
    for i in range(16):
        kotak((.13, .02, .24), (-2.8 + i * .37, -.35, 2.38 + .05 * math.sin(i)), r.choice(W), garis=.003, induk=g)
    kotak((6.3, 1.9, .05), (0, -.10, 2.80), "#f6f7fb", rot=(16, 0, 0), garis=0, bulat=0, jenis="halus", pola=("garis", "#3b82e6", 1.6, "X"), induk=g)
    papan(nama, (3.4, .62), (0, -.98, 3.02), "#1f7a4d", induk=g)
    return g


def jemuran(y, lebar=5.6, z=3.0, seed=1):
    r = random.Random(seed); a, b = Vector((-lebar / 2, y, z)), Vector((lebar / 2, y, z)); kabel(a, b, .25, .008, "#e8e8e8"); g = grup("jemuran")
    for i in range(6):
        s = (i + 1) / 7; p = a.lerp(b, s) - Vector((0, 0, .25 * 4 * s * (1 - s))); w = r.choice(("#e63946", "#ffd23f", "#4aa3e8", "#f7f7f7", "#f07fb5", "#6fcf97")); k = grup("baju", p, (r.uniform(-4, 4), 0, 0), g)
        kotak((.40, .03, .56), (0, 0, -.30), w, induk=k, garis=.005)
        for sx in (-1, 1):
            kotak((.20, .03, .20), (sx * .25, 0, -.13), w, (0, sx * 30, 0), induk=k, garis=.005)
    return g


def gapura(y, nama="GANG MELATI  RT 03", lebar=6.4):
    g = grup("gapura", (0, y, 0))
    for x in (-lebar / 2, lebar / 2):
        kotak((.42, .42, 3.5), (x, 0, 1.75), "#f4f1ea", induk=g, garis=.008); kotak((.5, .5, .3), (x, 0, 3.4), "#d62f3a", induk=g); putaran([(.2, 0), (.001, .45)], (x, 0, 3.55), "#d62f3a", induk=g)
    papan(nama, (lebar - .4, .6), (0, 0, 3.55), "#d62f3a", induk=g); return g


def set_gang(lebar=5.4, jauh=9, nama_ruko="TOKO SINAR ABADI", nama_warung="WARUNG BU SRI", nama_gang="GANG MELATI  RT 03", seed=5):
    """Gang kampung lengkap. Jalan selebar 'lebar', panggung utama di sekitar (0, 0..4, 0)."""
    r = random.Random(seed); L = 6.25; tepi = lebar / 2
    kotak((60, 150, .1), (0, 40, -.12), "#8fbf6a", garis=0, bulat=0, jenis="halus"); kotak((lebar, 110, .1), (0, 38, -.05), "#90939f", garis=0, bulat=0, jenis="halus", pola=("bintik", "#878a97", 14))
    for s in (-1, 1):
        kotak((.55, 110, .10), (s * (tepi + .28), 38, -.02), "#cfd3dc", garis=0, bulat=0, jenis="halus"); kotak((.16, 110, .02), (s * (tepi + .28), 38, .035), "#3b4152", garis=0, bulat=0, jenis="halus")
    W = ["#64c6bd", "#f3a6a0", "#8fb8ea", "#f0d58a", "#a99be0", "#8fd3a4", "#f2b880"]; P = ["#2f7fc1", "#a5673f", "#2a8c82", "#c8553a"]
    A = [rumah(W[i], P[i % 4], L - .25, i + 2, 11 + i * 2) for i in range(7)]
    for a in A:
        a.location = (0, 0, -200)
    sisi = tepi + .56
    for i in range(-2, jauh):
        y = 2.2 + i * L
        for s in (-1, 1):
            if i == 0:
                o = ruko(nama_ruko) if s < 0 else warung(nama_warung); o.location = (s * (sisi + (.35 if s < 0 else .5)), y, 0); o.rotation_euler[2] = rad(90 if s < 0 else -90)
            else:
                gandakan(A[(i * 2 + (s > 0) * 3) % 7], (s * sisi, y, 0), (0, 0, 90 if s < 0 else -90))
    T = [tiang((-tepi - .15, y, 0)) if y == 8.6 else None for y in (8.6,)]; ys = [8.6 + 13 * i for i in range(-1, 5)]
    for y in ys:
        if y != 8.6:
            gandakan(T[0], (-tepi - .15, y, 0))
    for a, b in zip(ys, ys[1:]):
        for x, z in ((-.65, 6.35), (.65, 6.35), (-.25, 5.75), (.25, 5.75)):
            kabel((-tepi - .15 + x, a, z), (-tepi - .15 + x, b, z), .45)
    pohon((tepi + 2.6, 13.5, 0), 1.75, 2); pohon((-tepi - 3.2, 27, 0), 1.7, 5); jemuran(11.5, lebar + .4); jemuran(24, lebar + .4, seed=4); gapura(33, nama_gang, lebar + .8)
    t = grup("tanda", (tepi - .05, 6.6, 0), (0, 0, -8)); silinder(.035, 1.7, (0, .05, .85), "#4b5563", induk=t); papan("AWAS\nBANYAK\nANAK", (.75, .72), (0, 0, 1.75), "#ffd23f", "#1b1012", induk=t)
    for i, x in enumerate((-34, -12, 14, 36)):
        bola((26, 8, 7 + i % 2 * 3), (x, 125, -1), "#5fae7a", garis=0, jenis="halus")


# ---------------------------------------------------------------- dalam rumah
def sofa(pos=(0, 0, 0), warna="#e2574c", hadap=0, lebar=2.1):
    g = grup("sofa", pos, (0, 0, hadap)); kotak((lebar, .85, .30), (0, 0, .25), warna, bulat=.08, garis=.008, induk=g); kotak((lebar, .26, .70), (0, .36, .62), warna, (-8, 0, 0), .11, .008, induk=g); n = 3 if lebar > 1.6 else 1; w = (lebar - .5) / n
    for i in range(n):
        x = -lebar / 2 + .25 + w * (i + .5); kotak((w - .02, .62, .18), (x, -.09, .46), warna, bulat=.07, garis=.006, induk=g); kotak((w - .03, .18, .46), (x, .22, .74), warna, (-10, 0, 0), .08, .006, induk=g)
    for s in (-1, 1):
        kotak((.26, .92, .56), (s * (lebar / 2 - .06), -.02, .42), warna, bulat=.12, garis=.008, induk=g)
        for y in (-.32, .32):
            silinder(.035, .12, (s * (lebar / 2 - .15), y, .05), "#5b3a26", induk=g, garis=.004)
    return g


def kasur(pos=(0, 0, 0), seprai="#4aa3e8", hadap=0, lebar=1.0, panjang=2.0):
    """Ranjang memanjang ke Y, kepala di +Y."""
    g = grup("kasur", pos, (0, 0, hadap)); kotak((lebar + .1, panjang + .1, .16), (0, 0, .25), "#b9804f", induk=g); kotak((lebar, panjang, .22), (0, 0, .43), "#ffffff", bulat=.07, induk=g, pola=("garis", seprai, 5, "X")); kotak((lebar + .1, .08, .85), (0, panjang / 2 + .06, .5), "#b9804f", induk=g); kotak((lebar + .1, .08, .5), (0, -panjang / 2 - .06, .33), "#b9804f", induk=g)
    kotak((lebar * .72, .36, .14), (0, panjang / 2 - .26, .58), "#fdf6e3", bulat=.06, induk=g); return g


def meja(pos=(0, 0, 0), uk=(1.2, .7, .75), warna="#c58a52", hadap=0):
    g = grup("meja", pos, (0, 0, hadap)); x, y, z = uk; kotak((x, y, .06), (0, 0, z - .03), warna, induk=g)
    for a in (-1, 1):
        for b in (-1, 1):
            kotak((.06, .06, z - .06), (a * (x / 2 - .07), b * (y / 2 - .07), (z - .06) / 2), warna, induk=g)
    return g


def set_ruang_tamu(lantai=("#f7efe0", "#f0a35a"), dinding="#f5ecd7", warna_sofa="#e2574c", pusat=(0, 0, 0)):
    """Ruang tamu 7 x 6 m, dinding depan (arah kamera) terbuka. Sofa di (0, 1.9), karpet di tengah."""
    ox, oy, oz = pusat; g = grup("ruang", pusat); K = dict(garis=0, bulat=0, jenis="halus", induk=g)
    kotak((7, 9, .1), (0, -.5, -.05), lantai[0], pola=("kotak", lantai[1], 1.6), **K); kotak((7, .1, 3.2), (0, 3.5, 1.6), dinding, **K)
    for s in (-1, 1):
        kotak((.1, 9, 3.2), (s * 3.5, -.5, 1.6), dinding, **K)
    kotak((7, 9, .1), (0, -.5, 3.25), "#fbf5e6", **K)
    for o in g.children:
        o.visible_shadow = False      # sinar matahari tetap masuk
    kotak((7, .06, .14), (0, 3.42, .07), "#c58a52", **K); kotak((3.4, 2.2, .02), (0, -.1, .012), "#f28ac0", **K); kotak((3.0, 1.8, .022), (0, -.1, .016), "#fdf6e3", **K); kotak((2.5, 1.4, .024), (0, -.1, .02), "#7cc4e8", **K)
    s = sofa((0, 1.9, 0), warna_sofa); s.parent = g; r = random.Random(2); W = ("#e63946", "#ffb703", "#2a9d8f", "#4361ee", "#f28ac0", "#8ac926")
    k = grup("rak", (-2.65, 3.2, 0), induk=g); kotak((1.3, .36, 2.0), (0, 0, 1.0), "#a9764a", induk=k)
    for z in (.22, .68, 1.14, 1.60):
        kotak((1.16, .04, .36), (0, -.17, z + .16), "#5f3d25", garis=0, bulat=0, induk=k); x = -.54
        while x < .5:
            w = r.uniform(.05, .10); h = r.uniform(.24, .33); kotak((w, .2, h), (x + w / 2, -.12, z + h / 2 - .01), r.choice(W), garis=.003, bulat=.006, induk=k); x += w + .006
    for x, z, h in ((-.9, 2.1, .5), (-.35, 2.25, .36), (.9, 2.15, .46)):
        kotak((h * .8, .04, h), (x, 3.42, z), "#c58a52", garis=.004, induk=g); kotak((h * .66, .02, h * .84), (x, 3.395, z), r.choice(("#bfe3d6", "#f7d6c4", "#cfe0f7")), garis=0, bulat=0, induk=g); bola((h * .13, .01, h * .13), (x, 3.38, z + h * .1), "#c98552", garis=0, induk=g); bola((h * .22, .01, h * .14), (x, 3.38, z - h * .16), r.choice(W), garis=0, induk=g)
    j = grup("jam", (1.9, 3.42, 2.3), induk=g); silinder(.22, .05, warna="#e63946", rot=(90, 0, 0), induk=j); silinder(.18, .06, warna="#ffffff", rot=(90, 0, 0), garis=0, induk=j); kotak((.02, .02, .13), (0, -.04, .06), "#1b1012", garis=0, induk=j); kotak((.10, .02, .02), (.05, -.04, 0), "#1b1012", garis=0, induk=j)
    l = grup("lampu", (0, .3, 3.2), induk=g); silinder(.012, .7, (0, 0, -.35), "#28324a", garis=0, induk=l); putaran([(.26, 0), (.06, .2), (.03, .22)], (0, 0, -.9), "#ffd23f", induk=l); bola(.08, (0, 0, -.88), "#fff3c4", garis=0, jenis="nyala", induk=l)
    pot((2.9, 2.9, 0), "#3b6fd4", g, 1.1, 9); m = meja((2.6, .9, 0), (.6, .6, .55)); m.parent = g
    return g


# ---------------------------------------------------------------- properti
def motor(pos=(0, 0, 0), warna="#e63946", hadap=0):
    """Motor bebek menghadap -Y. Pengendara: naiki(Tokoh(..., pose='naik_motor'), g)."""
    g = grup("motor", pos, (0, 0, hadap)); K = "#23262e"
    for y in (-.62, .58):
        r = putaran([(.20, -.045), (.285, -.045), (.30, -.02), (.30, .02), (.285, .045), (.20, .045)], (0, y, .30), K, (0, 90, 0), induk=g); silinder(.185, .105, (0, y, .30), "#c9ced8", (0, 90, 0), induk=g, garis=.004); r.name = "roda"
    pipa([(0, -.62, .30), (0, -.44, .86)], .035, "#c9ced8", induk=g); kotak((.20, .13, .52), (0, -.40, .66), warna, (-18, 0, 0), .06, induk=g); kotak((.24, .78, .20), (0, .28, .60), warna, (6, 0, 0), .08, induk=g); kotak((.16, .46, .16), (0, -.08, .40), K, bulat=.05, induk=g); kotak((.22, .66, .10), (0, .26, .745), K, (4, 0, 0), .05, induk=g)
    pipa([(-.30, -.33, .90), (-.12, -.42, .90), (.12, -.42, .90), (.30, -.33, .90)], .020, K, induk=g); bola((.10, .08, .09), (0, -.50, .93), warna, induk=g); bola((.065, .03, .06), (0, -.565, .93), "#fff6cf", induk=g, jenis="nyala", garis=.004); kotak((.14, .02, .09), (0, -.69, .62), "#ffffff", induk=g, garis=.003)
    for s in (-1, 1):
        silinder(.055, .02, (s * .30, -.36, 1.14), "#c9ced8", (90, 0, 0), induk=g, garis=.004); pipa([(s * .22, -.37, .90), (s * .30, -.36, 1.10)], .008, K, induk=g)
    pipa([(.12, .1, .30), (.13, .72, .36)], .04, "#c9ced8", induk=g); return g


def naiki(tokoh, g, geser_=(0, .12, 0), hadap=0):
    """Tumpangkan tokoh ke kendaraan atau benda bergerak; setelah itu cukup gerakkan g dengan geser/putar."""
    tokoh.arm.parent = g; tokoh.arm.location = geser_; tokoh.arm.rotation_euler[2] = rad(hadap); tokoh.pos = Vector(geser_); return tokoh


def hp(pos=(0, 0, 0), judul="TOKO KILAT", isi="JAM KARET", harga="Rp 25.000", tombol="BELI", hadap=0, sk=1.0):
    """Ponsel raksasa untuk adegan belanja, chat, atau notifikasi. Layar menghadap -Y. Tombol: g['tombol']."""
    g = grup("hp", pos, (0, 0, hadap)); g.scale = (sk,) * 3; kotak((.50, .05, .98), (0, 0, 0), "#1b1f2a", bulat=.05, induk=g); kotak((.45, .01, .90), (0, -.026, 0), "#f7f8fb", bulat=0, garis=0, jenis="nyala", induk=g); kotak((.45, .012, .11), (0, -.027, .395), "#5b3fd1", bulat=0, garis=0, jenis="nyala", induk=g)
    teks(judul, .052, (0, -.036, .392), induk=g); kotak((.38, .012, .36), (0, -.027, .12), "#ffe0e6", bulat=0, garis=0, jenis="nyala", induk=g); teks(isi, min(.055, .60 / len(isi)), (0, -.036, -.115), "#23262e", induk=g); teks(harga, .06, (0, -.036, -.185), "#e63946", induk=g); b = grup("tombol", (0, -.03, -.31), induk=g); kotak((.34, .015, .10), (0, 0, 0), "#e8590c", bulat=.007, garis=0, jenis="nyala", induk=b); teks(tombol, .055, (0, -.012, 0), induk=b); g["tombol"] = b.name
    return g


def jam(pos=(0, 0, 0), warna="#e63946", r=.42, hadap=0):
    """Jam bulat besar menghadap -Y. Jarum: bpy.data.objects[g['pendek']] / g['panjang'], putar sumbu Y."""
    g = grup("jam", pos, (0, 0, hadap)); silinder(r, .12, warna=warna, rot=(90, 0, 0), induk=g, seg=40, garis=.010); silinder(r * .84, .13, warna="#fffdf4", rot=(90, 0, 0), induk=g, seg=40, garis=0)
    for i in range(12):
        a = rad(i * 30); kotak((.018 if i % 3 else .032, .01, r * .12), (math.sin(a) * r * .70, -.07, math.cos(a) * r * .70), "#1b1012", (0, i * 30, 0), 0, 0, "nyala", g)
    for n, w, l in (("pendek", .040, .42), ("panjang", .026, .62)):
        j = grup(n, (0, -.075, 0), induk=g); kotak((w, .012, r * l), (0, 0, r * l / 2), "#1b1012", bulat=0, garis=0, jenis="nyala", induk=j); g[n] = j.name
    silinder(.03, .03, (0, -.08, 0), warna, (90, 0, 0), garis=0, induk=g); return g


def bagian(g, nama):
    return bpy.data.objects[g[nama]]


def warga(n, pusat=(0, 6, 0), sebar=(3.6, 2.0), wajah="senyum", pose="berdiri", hadap=0, seed=1, gaya=("bapak", "ibu", "pemuda", "nenek", "anak", "ojek")):
    """Kerumunan ringan dengan baju beragam. wajah: satu nama, atau beberapa (yang pertama dipakai di awal)."""
    W = (wajah,) if isinstance(wajah, str) else tuple(wajah)
    r = random.Random(seed); B = ("#e63946", "#ffb703", "#2a9d8f", "#4361ee", "#f28ac0", "#8ac926", "#9b5de5", "#f4a261"); H = []
    for i in range(n):
        g = gaya[i % len(gaya)]; x = -sebar[0] / 2 + sebar[0] * ((i + .5) / n); H.append(Tokoh(g, (pusat[0] + x, pusat[1] + r.uniform(-.5, .5) * sebar[1], pusat[2]), hadap + r.uniform(-12, 12), pose, W[0], W, **({} if g == "anak" else {"baju": r.choice(B)})))
    return H
