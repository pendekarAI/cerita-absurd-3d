"""kit.py - pustaka Blender untuk cerita absurd 3D bergaya kartun (cel shading + garis tepi).

Dipakai dari cerita.py di folder proyek:  from kit import *
Satuan meter, waktu dalam detik. Tokoh dengan hadap=0 menghadap kamera (arah -Y).
Jalan/gang memanjang ke arah +Y. Kanan tokoh = -X.
"""
import bpy, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler

FPS = 30
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(AKAR, "assets", "fonts", "montserrat-tebal.ttf")
rad = math.radians


def _f(t):
    return t * FPS + 1


# ---------------------------------------------------------------- warna & material
def lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [a])


_mat = {}
_cahaya = None


def _grup_cahaya():
    """Satu node group dipakai semua material: warna cahaya global + nilai malam.
    Mengganti siang ke malam cukup menganimasikan dua node di sini."""
    global _cahaya
    if _cahaya:
        return _cahaya
    g = bpy.data.node_groups.new("Cahaya", "ShaderNodeTree")
    g.interface.new_socket(name="Tint", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket(name="Malam", in_out="OUTPUT", socket_type="NodeSocketFloat")
    o = g.nodes.new("NodeGroupOutput")
    c = g.nodes.new("ShaderNodeRGB"); c.name = "Tint"; c.outputs[0].default_value = (1, 1, 1, 1)
    v = g.nodes.new("ShaderNodeValue"); v.name = "Malam"; v.outputs[0].default_value = 0
    g.links.new(c.outputs[0], o.inputs[0]); g.links.new(v.outputs[0], o.inputs[1])
    _cahaya = g
    return g


def _mix(nt, fac, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
    for sock, val in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, sock)
        else:
            sock.default_value = val
    return n.outputs[2]


def mat(warna, jenis="toon", pola=None):
    """jenis: toon (bayangan tegas: tokoh & properti), halus (set/latar), nyala (tanpa bayangan),
    jendela (menyala saat malam). pola: ('garis', warna2, skala, sumbu) | ('kotak', warna2, skala)
    | ('bintik', warna2, skala)"""
    kunci = (warna, jenis, pola)
    if kunci in _mat:
        return _mat[kunci]
    m = bpy.data.materials.new(f"{jenis}_{warna}")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission")
    L(em.outputs[0], out.inputs[0])
    dasar = lin(warna)
    if pola:
        tc = N("ShaderNodeTexCoord")
        if pola[0] == "garis":
            sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0])
            mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = pola[2]
            L(sp.outputs["XYZ".index(pola[3])], mu.inputs[0])
            fr = N("ShaderNodeMath"); fr.operation = "FRACT"; L(mu.outputs[0], fr.inputs[0])
            gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .5
            L(fr.outputs[0], gt.inputs[0]); fac = gt.outputs[0]
        elif pola[0] == "kotak":
            ck = N("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = pola[2]
            L(tc.outputs["Object"], ck.inputs["Vector"]); fac = ck.outputs["Factor"] if "Factor" in ck.outputs else ck.outputs[1]
        else:
            no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = pola[2]
            L(tc.outputs["Object"], no.inputs["Vector"])
            mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .45; mr.inputs[2].default_value = .6
            L(no.outputs[0], mr.inputs[0]); fac = mr.outputs[0]
        dasar = _mix(nt, fac, lin(warna), lin(pola[1]))
    gr = N("ShaderNodeGroup"); gr.node_tree = _grup_cahaya()
    if jenis == "nyala":
        col = dasar
    elif jenis == "jendela":
        col = _mix(nt, gr.outputs[1], _mix(nt, 1.0, dasar, gr.outputs[0], "MULTIPLY"), lin("#ffdf8a"))
    else:
        df = N("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (1, 1, 1, 1)
        s2 = N("ShaderNodeShaderToRGB"); L(df.outputs[0], s2.inputs[0])
        bw = N("ShaderNodeRGBToBW"); L(s2.outputs[0], bw.inputs[0])
        mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
        lo, hi = (.46, .60) if jenis == "toon" else (.22, .95)
        mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi
        L(bw.outputs[0], mr.inputs[0])
        gelap = _mix(nt, 1.0, dasar, (.46, .44, .62, 1) if jenis == "toon" else (.40, .44, .66, 1), "MULTIPLY")
        col = _mix(nt, mr.outputs[0], gelap, dasar)
        ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .35; ao.samples = 8
        am = N("ShaderNodeMapRange"); am.inputs[1].default_value = .2; am.inputs[2].default_value = .9
        am.inputs[3].default_value = .62; L(ao.outputs["AO"], am.inputs[0])
        cb = N("ShaderNodeCombineColor")
        for i in range(3):
            L(am.outputs[0], cb.inputs[i])
        col = _mix(nt, 1.0, col, cb.outputs[0], "MULTIPLY")
        col = _mix(nt, 1.0, col, gr.outputs[0], "MULTIPLY")
    if isinstance(col, bpy.types.NodeSocket):
        L(col, em.inputs[0])
    else:
        em.inputs[0].default_value = col
    _mat[kunci] = m
    return m


def _mat_garis():
    if "garis" in _mat:
        return _mat["garis"]
    m = mat("#120c10", "nyala").copy(); m.name = "garis_tepi"
    m.use_backface_culling = True
    if hasattr(m, "use_backface_culling_shadow"):
        m.use_backface_culling_shadow = True
    _mat["garis"] = m
    return m


def garis_tepi(ob, tebal=.007):
    """Garis tepi kartun: cangkang terbalik (inverted hull) lewat modifier Solidify."""
    n = len(ob.data.materials)
    if not n:
        return ob
    ob.data.materials.append(_mat_garis())
    s = ob.modifiers.new("garis", "SOLIDIFY")
    s.thickness = tebal; s.offset = 1; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = n
    s.use_quality_normals = True
    return ob


# ---------------------------------------------------------------- bentuk dasar
def _tautkan(ob, induk=None):
    bpy.context.scene.collection.objects.link(ob)
    if induk:
        ob.parent = induk
    return ob


def mesh(nama, v, f, m, halus=True, induk=None, garis=0, idx=None):
    me = bpy.data.meshes.new(nama); me.from_pydata([tuple(x) for x in v], [], f)
    for mm in (m if isinstance(m, (list, tuple)) else [m]):
        me.materials.append(mm)
    if idx:
        me.polygons.foreach_set("material_index", idx)
    me.polygons.foreach_set("use_smooth", [bool(halus)] * len(me.polygons))
    me.validate(); me.update()
    ob = _tautkan(bpy.data.objects.new(nama, me), induk)
    if garis:
        garis_tepi(ob, garis)
    return ob


def grup(nama="grup", pos=(0, 0, 0), rot=(0, 0, 0), induk=None):
    e = bpy.data.objects.new(nama, None); e.empty_display_size = .1
    e.location = pos; e.rotation_euler = [rad(r) for r in rot]
    return _tautkan(e, induk)


def kotak(uk, pos=(0, 0, 0), warna="#cccccc", rot=(0, 0, 0), bulat=.02, garis=.006, jenis="toon", induk=None,
          pola=None, nama="kotak"):
    """Kotak bersudut tumpul. pos = titik tengah."""
    x, y, z = [u / 2 for u in uk]
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = mesh(nama, v, f, mat(warna, jenis, pola), bulat > 0, induk)
    if bulat:
        b = ob.modifiers.new("bulat", "BEVEL"); b.width = min(bulat, min(uk) * .45); b.segments = 3
        b.harden_normals = False
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    if garis:
        garis_tepi(ob, garis)
    ob.location = pos; ob.rotation_euler = [rad(r) for r in rot]
    return ob


def putaran(profil, pos=(0, 0, 0), warna="#cccccc", rot=(0, 0, 0), seg=24, garis=.006, jenis="toon", induk=None,
            pola=None, nama="putaran"):
    """Benda bubut: profil [(radius, z), ...] diputar mengelilingi sumbu Z."""
    v, f = [], []
    for r, z in profil:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(profil) - 1):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    f.append(tuple(reversed(range(seg)))); n = (len(profil) - 1) * seg
    f.append(tuple(range(n, n + seg)))
    ob = mesh(nama, v, f, mat(warna, jenis, pola), True, induk)
    e = ob.modifiers.new("tepi", "EDGE_SPLIT"); e.split_angle = rad(50)
    if garis:
        garis_tepi(ob, garis)
    ob.location = pos; ob.rotation_euler = [rad(r) for r in rot]
    return ob


def silinder(r, t, pos=(0, 0, 0), warna="#cccccc", rot=(0, 0, 0), **kw):
    b = min(r, t) * .12
    return putaran([(r - b, -t / 2), (r, -t / 2 + b), (r, t / 2 - b), (r - b, t / 2)], pos, warna, rot, **kw)


def bola(uk, pos=(0, 0, 0), warna="#cccccc", rot=(0, 0, 0), garis=.006, jenis="toon", induk=None, nama="bola", pola=None):
    if isinstance(uk, (int, float)):
        uk = (uk,) * 3
    v, f, n, s = [], [], 12, 20
    for j in range(n + 1):
        p = math.pi * j / n
        for i in range(s):
            a = 2 * math.pi * i / s
            v.append((uk[0] * math.sin(p) * math.cos(a), uk[1] * math.sin(p) * math.sin(a), -uk[2] * math.cos(p)))
    for j in range(n):
        for i in range(s):
            k = (i + 1) % s
            f.append((j * s + i, j * s + k, (j + 1) * s + k, (j + 1) * s + i))
    ob = mesh(nama, v, f, mat(warna, jenis, pola), True, induk)
    w = ob.modifiers.new("las", "WELD"); w.merge_threshold = .0005
    if garis:
        garis_tepi(ob, garis)
    ob.location = pos; ob.rotation_euler = [rad(r) for r in rot]
    return ob


def pipa(titik, r, warna="#333333", garis=0, jenis="toon", induk=None, nama="pipa", halus=True):
    """Tabung mengikuti deretan titik: kabel, tali, gagang, pagar."""
    c = bpy.data.curves.new(nama, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3
    c.use_fill_caps = True
    s = c.splines.new("POLY"); s.points.add(len(titik) - 1)
    for p, q in zip(s.points, titik):
        p.co = (*q, 1)
    s.use_smooth = halus
    c.materials.append(mat(warna, jenis))
    return _tautkan(bpy.data.objects.new(nama, c), induk)


def kabel(a, b, turun=.5, r=.012, warna="#1c2230", induk=None, n=14):
    a, b = Vector(a), Vector(b)
    p = [a.lerp(b, i / n) - Vector((0, 0, turun * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    return pipa(p, r, warna, induk=induk, nama="kabel")


_font = None


def teks(isi, uk=.2, pos=(0, 0, 0), warna="#ffffff", rot=(90, 0, 0), tebal=.004, induk=None, jenis="nyala"):
    """Teks 3D menghadap -Y (rot 90,0,0)."""
    global _font
    if _font is None:
        _font = bpy.data.fonts.load(FONT)
    c = bpy.data.curves.new("teks", "FONT"); c.body = isi; c.size = uk; c.font = _font
    c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = tebal; c.space_line = .85
    c.materials.append(mat(warna, jenis))
    ob = _tautkan(bpy.data.objects.new("teks", c), induk)
    ob.location = pos; ob.rotation_euler = [rad(r) for r in rot]
    return ob


def papan(isi, uk=(1.2, .5), pos=(0, 0, 0), latar="#c8202c", tulis="#ffffff", rot=(0, 0, 0), huruf=None, induk=None,
          bingkai=None):
    """Papan nama/tanda menghadap -Y."""
    g = grup("papan", pos, rot, induk)
    if bingkai:
        kotak((uk[0] + .06, .03, uk[1] + .06), (0, .012, 0), bingkai, induk=g)
    kotak((uk[0], .05, uk[1]), (0, 0, 0), latar, induk=g)
    baris = isi.split("\n")
    h = huruf or min(uk[1] / len(baris) * .72, uk[0] / max(len(b) for b in baris) * 1.35)
    teks(isi, h, (0, -.032, 0), tulis, induk=g)
    return g


# ---------------------------------------------------------------- animasi umum
_last = {}


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]


def anim(ob, jalur, t, nilai, dur=.4, tahan=True):
    """Bergerak dari nilai terakhir ke nilai baru, mulai detik t selama dur."""
    k = (ob.name, jalur); lama = _last.get(k)
    if lama and t < lama - 1e-6:
        t = lama
    if tahan:
        ob.keyframe_insert(jalur, frame=_f(t))
    setattr(ob, jalur, nilai)
    ob.keyframe_insert(jalur, frame=_f(t + dur))
    _last[k] = t + dur
    return ob


def geser(ob, t, pos, dur=.5, lengkung=0):
    """Pindah ke pos. lengkung > 0 membuat lintasan melambung (lempar/lompat)."""
    if not lengkung:
        return anim(ob, "location", t, pos, dur)
    a, b = Vector(ob.location), Vector(pos); n = 8
    ob.keyframe_insert("location", frame=_f(t))
    for i in range(1, n + 1):
        s = i / n
        ob.location = a.lerp(b, s) + Vector((0, 0, lengkung * 4 * s * (1 - s)))
        ob.keyframe_insert("location", frame=_f(t + dur * s))
    _last[(ob.name, "location")] = t + dur
    return ob


def putar(ob, t, rot, dur=.5):
    return anim(ob, "rotation_euler", t, [rad(r) for r in rot], dur)


def skala(ob, t, s, dur=.4, pantul=.12):
    """Ubah ukuran dengan pantulan kecil di akhir."""
    s = Vector((s, s, s)) if isinstance(s, (int, float)) else Vector(s)
    a = Vector(ob.scale)
    if pantul:
        anim(ob, "scale", t, s + (s - a) * pantul, dur * .65)
        anim(ob, "scale", t + dur * .65, s, dur * .35, tahan=False)
    else:
        anim(ob, "scale", t, s, dur)
    return ob


def muncul(ob, t, dur=.32):
    """Benda 'pop' muncul pada detik t. Tidak terlihat sebelumnya."""
    penuh = Vector(ob.scale)
    ob.scale = (1e-4,) * 3; ob.keyframe_insert("scale", frame=0)
    _last[(ob.name, "scale")] = 0
    return skala(ob, t, penuh, dur, .18)


def hilang(ob, t, dur=.18):
    return skala(ob, t, 1e-4, dur, 0)


def goyang(ob, t, dur=1.0, sudut=6, hz=7, sumbu=1):
    """Getar/goyang di tempat, berakhir di posisi semula."""
    dasar = list(ob.rotation_euler); n = max(2, int(dur * hz))
    ob.keyframe_insert("rotation_euler", frame=_f(t))
    for i in range(1, n):
        r = list(dasar); r[sumbu] += rad(sudut) * (1 if i % 2 else -1)
        ob.rotation_euler = r; ob.keyframe_insert("rotation_euler", frame=_f(t + dur * i / n))
    ob.rotation_euler = dasar; ob.keyframe_insert("rotation_euler", frame=_f(t + dur))
    return ob


def debu(t, pos, n=7, sebar=.45, warna="#d9d6d2", seed=1):
    """Kepulan debu saat benda jatuh, mendarat, atau muncul."""
    r = random.Random(seed + int(t * 100))
    for i in range(n):
        a = 2 * math.pi * i / n + r.random()
        o = bola(r.uniform(.05, .10), pos, warna, garis=0, jenis="halus", nama="debu")
        muncul(o, t, .12)
        geser(o, t, Vector(pos) + Vector((math.cos(a) * sebar, math.sin(a) * sebar * .6, r.uniform(.08, .25))), .45)
        hilang(o, t + .3, .25)


_peristiwa = {"sfx": [], "kilat": []}


def bunyi(t, suara, vol=1.0):
    """SFX pada detik t: pop whoosh debuk boing karet jepret ding klik peluit ngorok mesin seret kejut tring,
    atau nama berkas di PROYEK/sfx/."""
    _peristiwa["sfx"].append({"t": round(t, 3), "suara": suara, "vol": vol})


def kilat(t):
    """Kilat putih berpusat di detik t; pasangkan dengan kamera.shot(t, ..., potong=True) untuk kilas balik."""
    _peristiwa["kilat"].append(round(t, 3))


# ---------------------------------------------------------------- tokoh
class _Rakit:
    def __init__(s):
        s.v, s.f, s.mi, s.w, s.mats = [], [], [], [], []

    def m(s, warna, pola=None):
        mm = mat(warna, "toon", pola)
        if mm not in s.mats:
            s.mats.append(mm)
        return s.mats.index(mm)

    def loft(s, cincin, mi, bobot, seg=18):
        """cincin: [(cx, cy, z, rx, ry)] ; bobot(x, y, z) -> {tulang: berat}"""
        o = len(s.v)
        for cx, cy, z, rx, ry in cincin:
            for i in range(seg):
                a = 2 * math.pi * i / seg
                p = (cx + rx * math.cos(a), cy + ry * math.sin(a), z)
                s.v.append(p); s.w.append(bobot(*p))
        up = cincin[-1][2] > cincin[0][2]
        for j in range(len(cincin) - 1):
            for i in range(seg):
                k = (i + 1) % seg
                q = (o + j * seg + i, o + j * seg + k, o + (j + 1) * seg + k, o + (j + 1) * seg + i)
                s.f.append(q if up else q[::-1]); s.mi.append(mi)
        a = tuple(o + i for i in range(seg)); b = tuple(o + (len(cincin) - 1) * seg + i for i in range(seg))
        s.f += [a[::-1] if up else a, b if up else b[::-1]]; s.mi += [mi, mi]

    def elips(s, c, r, mi, tulang, n=10, seg=18, ubah=None, sampai=1.0, rot=None):
        o = len(s.v); w = tulang if callable(tulang) else (lambda *a: {tulang: 1})
        for j in range(n + 1):
            p = math.pi * j / n * sampai
            for i in range(seg):
                a = 2 * math.pi * i / seg
                q = Vector((r[0] * math.sin(p) * math.cos(a), r[1] * math.sin(p) * math.sin(a), r[2] * math.cos(p)))
                if ubah:
                    q = Vector(ubah(q))
                if rot:
                    q = rot @ q
                q = q + Vector(c); s.v.append(tuple(q)); s.w.append(w(*q))
        for j in range(n):
            for i in range(seg):
                k = (i + 1) % seg
                s.f.append((o + (j + 1) * seg + i, o + (j + 1) * seg + k, o + j * seg + k, o + j * seg + i)); s.mi.append(mi)
        if sampai < 1:
            s.f.append(tuple(o + n * seg + i for i in range(seg))[::-1]); s.mi.append(mi)


def _ss(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)


KEPALA = Vector((0, -.005, 1.50)); RK = Vector((.138, .142, .170))


def _ubah_kepala(q):
    z = q.z / RK.z
    k = 1 - .20 * _ss(-z * 1.15) + .03 * _ss(z)        # rahang menyempit
    return (q.x * k, q.y * k, q.z)


def _muka(x, z, maju=.003):
    """Titik di permukaan wajah untuk koordinat (x, z) relatif terhadap pusat kepala."""
    zz = max(-.98, min(.98, z / RK.z)); k = (1 - .20 * _ss(-zz * 1.15) + .03 * _ss(zz)) * math.sqrt(1 - zz * zz)
    xx = max(-.98, min(.98, x / (RK.x * k)))
    return (x, KEPALA.y - RK.y * k * math.sqrt(1 - xx * xx) - maju, KEPALA.z + z)


def _tempel(nama, daftar, arm):
    """daftar: [('isi', titik, warna, maju)] atau [('garis', titik, tebal, warna, maju)] -> satu objek di wajah"""
    v, f, mi, mats = [], [], [], []
    for d in daftar:
        warna, maju = d[-2], d[-1]
        mm = mat(warna, "nyala_wajah" if False else "toon")
        if mm not in mats:
            mats.append(mm)
        idx = mats.index(mm); o = len(v)
        if d[0] == "isi":
            P = d[1]; cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P); n = len(P)
            v.append(_muka(cx, cz, maju))
            for s in (.35, .7, 1):
                v += [_muka(cx + (x - cx) * s, cz + (z - cz) * s, maju) for x, z in P]
            for i in range(n):
                k = (i + 1) % n
                f.append((o, o + 1 + i, o + 1 + k)); mi.append(idx)
                for r in (0, 1):
                    a = o + 1 + r * n; f.append((a + i, a + n + i, a + n + k, a + k)); mi.append(idx)
        else:
            P, tb = d[1], d[2]; n = len(P)
            for i, (x, z) in enumerate(P):
                a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
                dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1
                w = tb / 2 * (.45 + .55 * math.sin(math.pi * (i + .5) / n))
                v += [_muka(x - dz / l * w, z + dx / l * w, maju), _muka(x + dz / l * w, z - dx / l * w, maju)]
            for i in range(n - 1):
                a = o + 2 * i; f.append((a, a + 1, a + 3, a + 2)); mi.append(idx)
    ob = mesh(nama, v, f, mats, True, idx=mi)
    ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = "kepala"
    ob.matrix_parent_inverse = (arm.matrix_world @ arm.data.bones["kepala"].matrix_local
                                @ Matrix.Translation((0, arm.data.bones["kepala"].length, 0))).inverted()
    return ob


def _el(cx, cz, rx, rz, n=20):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _busur(cx, cz, w, h, n=11):
    """h > 0 melengkung ke atas (∩), h < 0 ke bawah (∪)"""
    return [(cx + w * (2 * i / (n - 1) - 1), cz + h * (1 - (2 * i / (n - 1) - 1) ** 2)) for i in range(n)]


def _mata(jenis):
    d = []
    for s in (-1, 1):
        x = s * .050; z = .022
        if jenis == "buka":
            d += [("isi", _el(x, z, .025, .029), "#fdfdf8", .003), ("isi", _el(x + .001, z - .002, .0135, .0185), "#2b1710", .005),
                  ("isi", _el(x - .005, z + .007, .0045, .005, 10), "#ffffff", .007), ("garis", _busur(x, z + .014, .029, .017), .0095, "#1b1012", .006)]
        elif jenis == "belalak":
            d += [("isi", _el(x, z + .004, .034, .040), "#1b1012", .002), ("isi", _el(x, z + .004, .030, .036), "#fdfdf8", .004),
                  ("isi", _el(x, z + .002, .0095, .012), "#2b1710", .006)]
        elif jenis == "tutup":
            d += [("garis", _busur(x, z - .002, .028, -.012), .009, "#1b1012", .004)]
        elif jenis == "senang":
            d += [("garis", _busur(x, z - .004, .028, .020), .010, "#1b1012", .004)]
        elif jenis == "sayu":
            d += [("isi", _el(x, z - .006, .024, .015), "#fdfdf8", .003), ("isi", _el(x, z - .008, .012, .012), "#2b1710", .005),
                  ("garis", _busur(x, z + .004, .029, .006), .012, "#1b1012", .006)]
    return d


def _alis(jenis, warna):
    d = []
    for s in (-1, 1):
        dalam, luar, z = {"datar": (0, 0, .074), "marah": (-.022, .010, .070), "sedih": (.016, -.012, .078),
                          "naik": (.004, .000, .094)}[jenis]
        P = [(s * (.022 + .056 * i / 8), z + dalam + (luar - dalam) * i / 8 + .007 * math.sin(math.pi * i / 8)) for i in range(9)]
        d.append(("garis", P, .015, warna, .005))
    return d


def _mulut(jenis):
    z = -.066
    if jenis == "senyum":
        return [("garis", _busur(0, z + .006, .036, -.016), .008, "#5a1f1c", .004)]
    if jenis == "datar":
        return [("garis", _busur(0, z, .026, .001), .008, "#5a1f1c", .004)]
    if jenis == "sedih":
        return [("garis", _busur(0, z - .008, .032, .016), .008, "#5a1f1c", .004)]
    if jenis == "o":
        return [("isi", _el(0, z - .003, .018, .023), "#3d0d10", .004), ("isi", _el(0, z - .013, .011, .009), "#d8605c", .006)]
    if jenis == "tawa":
        P = [(-.044, z + .014)] + _busur(0, z + .012, .044, .002, 9) + [(.044, z + .014)] + _busur(0, z + .012, .044, -.046, 13)[::-1]
        G = _busur(0, z + .010, .038, .002, 9) + _busur(0, z + .010, .038, -.013, 9)[::-1]
        return [("isi", P, "#3d0d10", .004), ("isi", _el(0, z - .016, .020, .012), "#d8605c", .006), ("isi", G, "#ffffff", .007)]
    if jenis == "teriak":
        P = _busur(0, z - .030, .040, .050, 13) + _busur(0, z - .030, .040, -.012, 13)[::-1]
        G = _busur(0, z + .006, .024, .010, 9) + _busur(0, z + .004, .024, .001, 9)[::-1]
        return [("isi", P, "#3d0d10", .004), ("isi", _el(0, z - .026, .022, .011), "#d8605c", .006), ("isi", G, "#ffffff", .007)]
    return []


WAJAH = {  # nama: (mata, alis, mulut)
    "senyum": ("buka", "datar", "senyum"), "datar": ("buka", "datar", "datar"), "senang": ("senang", "naik", "tawa"),
    "tawa": ("buka", "naik", "tawa"), "kaget": ("belalak", "naik", "o"), "panik": ("belalak", "sedih", "teriak"),
    "marah": ("buka", "marah", "teriak"), "kesal": ("sayu", "marah", "sedih"), "sedih": ("sayu", "sedih", "sedih"),
    "tidur": ("tutup", "datar", "datar"), "capek": ("sayu", "sedih", "o"), "curiga": ("sayu", "marah", "datar"),
    "lega": ("tutup", "naik", "senyum"),
}

_TULANG = [  # nama, induk, pangkal, ujung
    ("pinggul", None, (0, 0, .82), (0, 0, .95)), ("dada", "pinggul", (0, 0, .95), (0, 0, 1.30)),
    ("kepala", "dada", (0, 0, 1.34), (0, 0, 1.60)),
    *[x for s, n in ((-1, "ka"), (1, "ki")) for x in (
        (f"lengan_{n}", "dada", (s * .178, 0, 1.265), (s * .190, 0, 1.00)),
        (f"siku_{n}", f"lengan_{n}", (s * .190, 0, 1.00), (s * .198, 0, .76)),
        (f"tangan_{n}", f"siku_{n}", (s * .198, 0, .76), (s * .198, 0, .66)),
        (f"paha_{n}", "pinggul", (s * .078, 0, .82), (s * .080, 0, .44)),
        (f"lutut_{n}", f"paha_{n}", (s * .080, 0, .44), (s * .080, 0, .08)),
        (f"kaki_{n}", f"lutut_{n}", (s * .080, 0, .08), (s * .080, -.12, .03)))],
]

# Pose. Lengan: (depan, samping, puntir, siku). Kaki: (depan, samping, lutut). Derajat.
# badan: (bungkuk, miring, putar), kepala: (tunduk, miring, toleh), turun: meter pinggul turun, rebah: derajat telentang
_D = dict(ka=(4, 7, 0, 10), ki=(4, 7, 0, 10), kka=(0, 3, 0), kki=(0, 3, 0), badan=(0, 0, 0), kepala=(0, 0, 0), turun=0, rebah=0)
POSE = {k: {**_D, **v} for k, v in {
    "berdiri": {},
    "sapa": dict(ka=(10, 140, 0, 30), kepala=(0, 6, 0)),
    "sorak": dict(ka=(12, 155, 0, 18), ki=(12, 155, 0, 18), kka=(0, 8, 0), kki=(0, 8, 0), kepala=(-10, 0, 0)),
    "bingung": dict(ka=(28, 32, -55, 70), ki=(28, 32, -55, 70), kepala=(0, 12, 0)),
    "garuk": dict(ka=(120, 40, 20, 128), kepala=(6, -10, 0)),
    "tunjuk": dict(ka=(88, 4, 0, 4), kepala=(0, 0, 0), badan=(4, 0, 8)),
    "tunjuk_samping": dict(ka=(12, 88, 0, 4), badan=(0, 4, 0), kepala=(0, 0, -30)),
    "pegang": dict(ka=(42, 6, 14, 62), ki=(42, 6, 14, 62)),
    "lihat_hp": dict(ka=(46, 4, 22, 92), kepala=(16, 0, -6)),
    "dorong": dict(ka=(82, 4, 0, 14), ki=(82, 4, 0, 14), badan=(24, 0, 0), kka=(38, 3, 40), kki=(-24, 3, 8), kepala=(-14, 0, 0), turun=.05),
    "tarik": dict(ka=(72, 2, 8, 20), ki=(60, 2, 8, 34), badan=(-20, 0, 0), kka=(36, 6, 24), kki=(6, 8, 30), kepala=(12, 0, 0), turun=.06),
    "panik": dict(ka=(62, 70, 0, 138), ki=(62, 70, 0, 138), kka=(0, 7, 0), kki=(0, 7, 0), kepala=(-4, 0, 0)),
    "pinggang": dict(ka=(-22, 44, 52, 84), ki=(-22, 44, 52, 84), kka=(0, 7, 0), kki=(0, 7, 0)),
    "silang": dict(ka=(40, 8, 62, 96), ki=(46, 8, 62, 88)),
    "capek": dict(ka=(34, 6, 0, 10), ki=(34, 6, 0, 10), badan=(24, 0, 0), kepala=(-14, 8, 0), kka=(16, 6, 30), kki=(16, 6, 30), turun=.05),
    "duduk": dict(ka=(34, 6, 10, 46), ki=(34, 6, 10, 46), kka=(88, 5, 88), kki=(88, 5, 88), turun=.36),
    "jongkok": dict(ka=(52, 10, 8, 40), ki=(52, 10, 8, 40), kka=(112, 16, 142), kki=(112, 16, 142), badan=(26, 0, 0), turun=.52, kepala=(-10, 0, 0)),
    "tidur": dict(ka=(24, 10, 58, 82), ki=(24, 10, 58, 82), kepala=(4, 0, 0), rebah=90),
    "naik_motor": dict(ka=(80, 9, 0, 22), ki=(80, 9, 0, 22), kka=(66, 14, 78), kki=(66, 14, 78), badan=(12, 0, 0), kepala=(-8, 0, 0), turun=.30),
    "terjatuh": dict(ka=(120, 60, 0, 20), ki=(70, 80, 0, 30), kka=(40, 12, 30), kki=(10, 14, 60), rebah=90, kepala=(-10, 10, 0)),
}.items()}

# Tampilan siap pakai. Ganti warna dan aksesori supaya pemeran punya ciri sendiri.
GAYA = {
    "tokoh_utama": dict(baju="#13a89e", celana="#f2c14e", bawah="pendek", rambut="ikal", kulit="#c98552"),
    "bapak": dict(baju="#6b8f3a", celana="#5b4636", bawah="sarung", rambut="peci", kulit="#a8683c"),
    "ibu": dict(baju="#e0548a", celana="#7a3f8f", bawah="rok", rambut="hijab", warna_rambut="#f4d35e", kulit="#c07f4f"),
    "nenek": dict(baju="#8d6bb8", celana="#c7a16b", bawah="rok", rambut="sanggul", warna_rambut="#cfcfd4", kulit="#b57548"),
    "anak": dict(baju="#ffffff", celana="#d62f3a", bawah="pendek", rambut="pendek", kulit="#c98552", skala=.68, kepala=1.32),
    "pemuda": dict(baju="#3b6fd4", celana="#28324a", bawah="panjang", rambut="pendek", kulit="#b87443"),
    "petugas": dict(baju="#4f6d7a", celana="#2b3440", bawah="panjang", rambut="topi", warna_topi="#2b3440", kulit="#a8683c"),
    "ojek": dict(baju="#2e9e4f", celana="#2b3440", bawah="panjang", rambut="helm", warna_topi="#2e9e4f", kulit="#a8683c"),
}


class Tokoh:
    """Orang kartun ber-rig. Contoh: a = Tokoh('kamu', pos=(0,2,0)); a.pose(1.2,'sapa'); a.wajah(1.2,'senang')"""

    def __init__(s, gaya="tokoh_utama", pos=(0, 0, 0), hadap=0, pose="berdiri", wajah="senyum", sederhana=False, **ubah):
        g = dict(baju="#e76f51", celana="#264653", bawah="panjang", rambut="pendek", warna_rambut="#2a1a16", warna_topi="#333333",
                 kulit="#c98552", skala=1.0, kepala=1.0, alas="sandal", pola_baju=None, pola_celana=None)
        g.update(GAYA.get(gaya, {})); g.update(ubah); s.g = g; s.nama = gaya
        s._t = {}; s._q = {}; s._muka = {}; s._wajah = None
        s._rig(); s._badan(); s._isi_muka(wajah, sederhana)
        s.arm.location = pos; s.arm.rotation_euler = (0, 0, rad(hadap)); s.arm.scale = (g["skala"],) * 3
        s.hadap_ = hadap; s.pos = Vector(pos); s.rebah_ = 0
        s.now = POSE["berdiri"]; s._pasang(POSE[pose], 0); s.now = POSE[pose]

    # -- pembangunan
    def _rig(s):
        a = bpy.data.armatures.new("rig"); ob = _tautkan(bpy.data.objects.new("rig_" + s.nama, a))
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode="EDIT")
        for n, p, h, t in _TULANG:
            b = a.edit_bones.new(n); b.head = h; b.tail = t; b.roll = 0
            if p:
                b.parent = a.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT")
        for pb in ob.pose.bones:
            pb.rotation_mode = "QUATERNION"
        if s.g["kepala"] != 1:
            ob.pose.bones["kepala"].scale = (s.g["kepala"],) * 3
        s.arm = ob; s.rest = {b.name: b.matrix_local.to_3x3() for b in a.bones}

    def _badan(s):
        g, r = s.g, _Rakit(); kul, baju, cel = r.m(g["kulit"]), r.m(g["baju"], g["pola_baju"]), r.m(g["celana"], g["pola_celana"])
        torso = lambda x, y, z: {"dada": _ss((z - .90) / .12), "pinggul": 1 - _ss((z - .90) / .12)}
        r.loft([(0, 0, .825, .135, .096), (0, 0, .83, .155, .112), (0, 0, .87, .150, .108), (0, 0, .96, .136, .098), (0, -.003, 1.06, .146, .102), (0, -.004, 1.17, .164, .106),
                (0, 0, 1.24, .174, .094), (0, 0, 1.285, .128, .076), (0, 0, 1.325, .060, .056)], baju, torso, 24)
        r.loft([(0, 0, 1.27, .046, .046), (0, 0, 1.42, .046, .048)], kul, lambda *a: {"dada": .5, "kepala": .5})
        # pinggul & kaki
        r.loft([(0, 0, .74, .050, .060), (0, 0, .77, .112, .088), (0, 0, .83, .126, .092), (0, 0, .90, .122, .088)], cel, lambda *a: {"pinggul": 1}, 24)
        for sx, n in ((-1, "ka"), (1, "ki")):
            x = sx * .078
            wk = lambda a, b, c, n=n: {f"lutut_{n}": _ss((.49 - c) / .10), f"paha_{n}": 1 - _ss((.49 - c) / .10)}
            r.elips((x, 0, .80), (.068, .076, .07), cel, f"paha_{n}")
            r.loft([(x, 0, .82, .060, .066), (x, 0, .62, .054, .058), (x, 0, .50, .046, .048), (x, 0, .44, .045, .047), (x, 0, .38, .044, .047),
                    (x, .004, .28, .043, .047), (x, 0, .14, .030, .032), (x, 0, .06, .031, .034)], kul, wk)
            if g["bawah"] == "pendek":
                r.loft([(x, 0, .83, .074, .080), (x, 0, .70, .076, .080), (x, 0, .56, .076, .078), (x, 0, .50, .078, .078), (x, 0, .495, .058, .058)], cel, wk)
            elif g["bawah"] == "panjang":
                r.loft([(x, 0, .83, .074, .080), (x, 0, .64, .068, .072), (x, 0, .50, .062, .064), (x, 0, .44, .060, .062), (x, 0, .38, .058, .062),
                        (x, 0, .22, .056, .060), (x, 0, .085, .056, .062), (x, 0, .08, .040, .044)], cel, wk)
            # kaki & alas
            if g["alas"] == "sepatu" or g["bawah"] == "panjang":
                w = r.m("#f4f1ea"); r.elips((x, -.045, .045), (.048, .108, .050), w, f"kaki_{n}", ubah=lambda q: (q.x, q.y, max(q.z, -.030)))
                r.loft([(x, -.045, .0, .050, .112), (x, -.045, .022, .052, .114)], r.m("#8a4b32"), lambda *a, n=n: {f"kaki_{n}": 1}, 20)
            else:
                r.elips((x, -.045, .042), (.040, .096, .034), kul, f"kaki_{n}", ubah=lambda q: (q.x * (1 - q.y * 1.2), q.y, max(q.z, -.020)))
                r.loft([(x, -.045, .0, .050, .112), (x, -.045, .020, .050, .112)], r.m("#2456c7"), lambda *a, n=n: {f"kaki_{n}": 1}, 20)
                r.elips((x, -.075, .058), (.046, .016, .024), r.m("#1d2430"), f"kaki_{n}")
            # lengan
            X = sx * .184
            wl = lambda a, b, c, n=n: {f"siku_{n}": _ss((1.05 - c) / .10), f"lengan_{n}": 1 - _ss((1.05 - c) / .10)}
            r.elips((sx * .170, 0, 1.232), (.052, .056, .052), baju, f"lengan_{n}")
            r.loft([(sx * .174, 0, 1.235, .050, .054), (sx * .182, 0, 1.16, .054, .057), (sx * .189, 0, 1.075, .059, .060), (sx * .189, 0, 1.07, .044, .044)], baju, wl)
            r.loft([(X, 0, 1.17, .034, .036), (X + sx * .004, 0, 1.10, .038, .040), (sx * .190, 0, 1.00, .035, .036), (sx * .192, 0, .94, .036, .037),
                    (sx * .197, 0, .80, .026, .028), (sx * .198, 0, .745, .025, .028)], kul, wl)
            h = f"tangan_{n}"; r.elips((sx * .198, -.004, .715), (.022, .040, .045), kul, h)
            for i, dy in enumerate((-.034, -.013, .009, .029)):
                r.elips((sx * .196, dy, .660 + (.008 if i in (0, 3) else 0)), (.0125, .0125, .034), kul, h, 6, 10)
            r.elips((sx * .190, -.046, .705), (.0125, .014, .032), kul, h, 6, 10, rot=Matrix.Rotation(rad(-28), 3, "X"))
        if g["bawah"] in ("rok", "sarung"):
            def wr(x, y, z):
                b = _ss((.86 - z) / .16); ki = _ss(x / .12 + .5); lu = _ss((.52 - z) / .16)
                return {"pinggul": 1 - b, "paha_ki": b * ki * (1 - lu), "paha_ka": b * (1 - ki) * (1 - lu), "lutut_ki": b * ki * lu, "lutut_ka": b * (1 - ki) * lu}
            lebar = 1.12 if g["bawah"] == "rok" else 1.0
            r.loft([(0, 0, .90, .132, .096), (0, 0, .82, .152, .116), (0, 0, .66, .160 * lebar, .124 * lebar), (0, 0, .46, .162 * lebar, .126 * lebar),
                    (0, 0, .28, .164 * lebar, .128 * lebar), (0, 0, .12, .168 * lebar, .130 * lebar), (0, 0, .115, .12, .09)], cel, wr, 28)
        # kepala
        r.elips(KEPALA, RK, kul, "kepala", 16, 28, _ubah_kepala)
        r.elips((0, KEPALA.y - .140, 1.482), (.017, .020, .022), kul, "kepala", 8, 12)
        if g["rambut"] != "hijab":
            for sx in (-1, 1):
                r.elips((sx * .134, .005, 1.495), (.018, .028, .036), kul, "kepala", 8, 12)
        s._rambut(r)
        ob = mesh("badan_" + s.nama, r.v, r.f, r.mats, True, idx=r.mi)
        for i, w in enumerate(r.w):
            for b, val in w.items():
                if val > 1e-4:
                    (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], val, "REPLACE")
        ob.parent = s.arm; md = ob.modifiers.new("rig", "ARMATURE"); md.object = s.arm
        garis_tepi(ob, .0065); s.badan = ob

    def _rambut(s, r):
        g = s.g; j = g["rambut"]; c = r.m(g["warna_rambut"]); K = KEPALA
        miring = Matrix.Rotation(rad(-36), 3, "X")

        def tudung(sk, sampai=.52, warna=c, rot=miring, naik=.012):
            r.elips(K + Vector((0, .006, naik)), RK * sk, warna, "kepala", 12, 28, sampai=sampai, rot=rot)
        if j == "botak":
            return
        if j in ("pendek", "ikal", "sanggul", "panjang"):
            tudung(1.09, .50, naik=.016)
        if j == "pendek":
            r.elips(K + Vector((.030, -.092, .142)), (.088, .050, .036), c, "kepala", rot=Matrix.Rotation(rad(-14), 3, "Y"))
        if j == "ikal":
            rn = random.Random(4)
            for i in range(46):
                a = 6.283 * i / 18 if i < 18 else rn.uniform(0, 6.28); p = 1.42 if i < 18 else rn.uniform(0, 1.2)
                d = miring @ Vector((math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p)))
                r.elips(K + Vector((d.x * RK.x, d.y * RK.y, d.z * RK.z + .02)) * 1.0, (rn.uniform(.036, .048),) * 3, c, "kepala", 6, 10)
        if j == "sanggul":
            r.elips(K + Vector((0, .155, .06)), (.062, .055, .060), c, "kepala")
        if j == "panjang":
            r.loft([(0, .040, 1.56, .140, .112), (0, .055, 1.42, .146, .100), (0, .060, 1.26, .138, .078), (0, .062, 1.20, .10, .05)], c,
                   lambda x, y, z: {"kepala": _ss((z - 1.2) / .15), "dada": 1 - _ss((z - 1.2) / .15)}, 22)
        if j == "hijab":
            tudung(1.13, .60, rot=Matrix.Rotation(rad(-34), 3, "X"), naik=.006)
            w = lambda x, y, z: {"kepala": _ss((z - 1.28) / .1), "dada": 1 - _ss((z - 1.28) / .1)}
            r.loft([(0, .030, 1.52, .152, .128), (0, .022, 1.42, .146, .132), (0, .0, 1.345, .120, .118), (0, -.004, 1.26, .172, .128), (0, -.006, 1.16, .182, .132), (0, -.006, 1.155, .12, .09)][::-1], c, w, 26)
        if j == "peci":
            tudung(1.05, .46); w = r.m("#15151b")
            r.loft([(0, .004, 1.585, .146, .150), (0, .006, 1.70, .134, .138), (0, .006, 1.706, .12, .125)], w, lambda *a: {"kepala": 1}, 26)
        if j in ("topi", "helm"):
            tudung(1.05, .50); w = r.m(g["warna_topi"])
            if j == "helm":
                tudung(1.22, .56, w, Matrix.Rotation(rad(-34), 3, "X"), .020)
            else:
                r.loft([(0, .006, 1.585, .150, .154), (0, .010, 1.65, .152, .156), (0, .012, 1.70, .122, .126), (0, .012, 1.712, .06, .06)], w, lambda *a: {"kepala": 1}, 26)
            r.elips((0, -.150, 1.615), (.100, .085, .012), w, "kepala", rot=Matrix.Rotation(rad(8), 3, "X"))

    def _isi_muka(s, awal, sederhana):
        s.arm.data.pose_position = "REST"; bpy.context.view_layer.update()
        pakai = [WAJAH[x] for x in {awal, *(sederhana if isinstance(sederhana, (list, tuple)) else ())}] if sederhana else list(WAJAH.values())
        al = "#2a1a16" if s.g["warna_rambut"] != "#cfcfd4" else "#8b8b90"
        for i, (bag, buat) in enumerate((("mata", _mata), ("alis", lambda n: _alis(n, al)), ("mulut", _mulut))):
            for n in sorted({w[i] for w in pakai}):
                s._muka[(bag, n)] = _tempel(f"{bag}_{n}", buat(n), s.arm)
        s.arm.data.pose_position = "POSE"
        s.wajah(0, awal)

    # -- animasi
    def wajah(s, t, nama):
        """Ganti ekspresi seketika (seperti ganti gambar)."""
        m, a, u = WAJAH[nama]; s._wajah = nama
        if not all(k in s._muka for k in (("mata", m), ("alis", a), ("mulut", u))):
            raise ValueError(f"tokoh sederhana tidak punya wajah '{nama}'; daftarkan lewat sederhana=[...] atau warga(wajah=(...))")
        for (bag, n), ob in s._muka.items():
            ob.hide_render = n != {"mata": m, "alis": a, "mulut": u}[bag]
            ob.hide_viewport = ob.hide_render
            ob.keyframe_insert("hide_render", frame=round(_f(t)))
        return s

    def _quat(s, P):
        X = lambda d: Matrix.Rotation(rad(d), 3, "X"); Y = lambda d: Matrix.Rotation(rad(d), 3, "Y"); Z = lambda d: Matrix.Rotation(rad(d), 3, "Z")
        q = {}
        b = P["badan"]; q["dada"] = X(b[0]) @ Y(b[1]) @ Z(b[2]); h = P["kepala"]; q["kepala"] = Z(h[2]) @ X(h[0]) @ Y(h[1])
        for sx, n in ((1, "ka"), (-1, "ki")):
            d, sm, pt, si = P[n]; q["lengan_" + n] = X(-d) @ Y(sx * sm) @ Z(sx * pt); q["siku_" + n] = X(-si)
            q["tangan_" + n] = Matrix.Identity(3)
            d, sm, lu = P["k" + n]; q["paha_" + n] = X(-d) @ Y(sx * sm); q["lutut_" + n] = X(lu)
            q["kaki_" + n] = X(d - lu - P["badan"][0] * 0) if not P["rebah"] else X(0)
        q["pinggul"] = Matrix.Identity(3)
        return {k: (s.rest[k].inverted() @ v @ s.rest[k]).to_quaternion() for k, v in q.items()}

    def _pasang(s, P, t, faktor=1.0, dari=None):
        q = s._quat(P); q0 = s._quat(dari) if dari else None
        for n, v in q.items():
            pb = s.arm.pose.bones[n]
            if q0 and faktor != 1:
                d = q0[n].rotation_difference(v); ax, an = d.to_axis_angle()
                v = q0[n] @ Quaternion(ax, an * faktor)
            if n in s._q and s._q[n].dot(v) < 0:
                v = -v
            s._q[n] = v.copy(); pb.rotation_quaternion = v; pb.keyframe_insert("rotation_quaternion", frame=_f(t))
        pb = s.arm.pose.bones["pinggul"]
        pb.location = s.rest["pinggul"].inverted() @ Vector((0, 0, -P["turun"])); pb.keyframe_insert("location", frame=_f(t))
        if P["rebah"] != s.rebah_ or t == 0:
            s.arm.rotation_euler[0] = rad(-P["rebah"]); s.arm.keyframe_insert("rotation_euler", index=0, frame=_f(t)); s.rebah_ = P["rebah"]

    def pose(s, t, nama, dur=.28, wajah=None, **ubah):
        """Pindah pose: tahan pose lama, lewati sedikit, lalu mapan. ubah: timpa bagian pose, mis. kepala=(0,0,30)."""
        P = {**POSE[nama], **ubah}; t = max(t, s._t.get("pose", 0)); a = s.now
        if P["rebah"] != a["rebah"]:
            s.arm.keyframe_insert("rotation_euler", index=0, frame=_f(t))
        s._pasang(a, t); s._pasang(P, t + dur * .7, 1.10, a); s._pasang(P, t + dur)
        s.now = P; s._t["pose"] = t + dur
        if wajah:
            s.wajah(t, wajah)
        return s

    def ayun(s, t0, t1, nama_a, nama_b, hz=2.5):
        """Bolak-balik antara dua pose (melambai, mengipas, menggedor)."""
        n = max(1, int((t1 - t0) * hz * 2)); A, B = POSE[nama_a] if isinstance(nama_a, str) else nama_a, POSE[nama_b] if isinstance(nama_b, str) else nama_b
        s._pasang(s.now, t0)
        for i in range(1, n + 1):
            s._pasang(B if i % 2 else A, t0 + (t1 - t0) * i / n)
        s.now = B if n % 2 else A; s._t["pose"] = t1
        return s

    def ke(s, t, pos, dur=.4, lengkung=0):
        geser(s.arm, t, pos, dur, lengkung); s.pos = Vector(pos); return s

    def pindah(s, t, pos, hadap=None):
        """Pindah seketika (saat tidak terlihat kamera)."""
        for tt, p in ((t - 1 / FPS, s.arm.location.copy()), (t, Vector(pos))):
            s.arm.location = p; s.arm.keyframe_insert("location", frame=_f(tt))
        _last[(s.arm.name, "location")] = t; s.pos = Vector(pos)
        if hadap is not None:
            s.hadap(t - .03, hadap, .03)
        return s

    def hadap(s, t, ke, dur=.25):
        """ke: derajat (0 = ke kamera, 90 = ke kanan layar, -90 = ke kiri layar, 180 = membelakangi) atau titik (x, y)."""
        if not isinstance(ke, (int, float)):
            d = Vector(ke[:2]) - Vector(s.pos[:2]); ke = math.degrees(math.atan2(d.x, -d.y))
        ke = s.hadap_ + ((ke - s.hadap_ + 180) % 360 - 180); r = s.arm.rotation_euler
        s.arm.keyframe_insert("rotation_euler", index=2, frame=_f(max(t, s._t.get("hadap", 0))))
        r[2] = rad(ke); s.arm.keyframe_insert("rotation_euler", index=2, frame=_f(t + dur)); s.hadap_ = ke; s._t["hadap"] = t + dur
        return s

    def jalan(s, t0, t1, ke, lari=False, akhir="berdiri"):
        """Berjalan dari posisi sekarang ke titik ke, tiba pada t1. Kaki mengikuti jarak."""
        ke = Vector((ke[0], ke[1], ke[2] if len(ke) > 2 else s.pos.z)); jarak = (ke - s.pos).length; sk = s.g["skala"]
        s.hadap(t0, (ke.x, ke.y), .2); geser(s.arm, t0, ke, t1 - t0); s.pos = ke
        n = max(2, round(jarak / ((1.15 if lari else .68) * sk))); amp, sik = (46, 78) if lari else (26, 18)
        s._pasang(s.now, max(t0, s._t.get("pose", 0)))
        for i in range(n * 2):
            t = t0 + (t1 - t0) * (i + .5) / (n * 2); f = i // 2 % 2 * 2 - 1
            if i % 2 == 0:
                P = {**_D, "ka": (-f * amp, 7, 0, sik), "ki": (f * amp, 7, 0, sik), "kka": (f * amp, 2, 6 if f > 0 else 16), "kki": (-f * amp, 2, 16 if f > 0 else 6),
                     "badan": (14 if lari else 4, 0, f * 6), "turun": .03}
            else:
                P = {**_D, "ka": (0, 7, 0, sik), "ki": (0, 7, 0, sik), "kka": (4 if f > 0 else 18, 2, 4 if f > 0 else (84 if lari else 48)),
                     "kki": (18 if f > 0 else 4, 2, (84 if lari else 48) if f > 0 else 4), "badan": (14 if lari else 4, 0, 0)}
            s._pasang(P, t); s.now = P
        s._t["pose"] = t0 + (t1 - t0) * (n * 2 - .5) / (n * 2)
        s.pose(s._t["pose"], akhir, .22)
        return s

    def pegang(s, ob, tangan="ka", geser_=(0, -.03, -.08), rot=(0, 0, 0)):
        """Tempelkan benda ke tangan (permanen; atur tampil/hilang dengan muncul/hilang)."""
        b = s.arm.data.bones["tangan_" + tangan]
        ob.parent = s.arm; ob.parent_type = "BONE"; ob.parent_bone = b.name
        M = b.matrix_local @ Matrix.Translation((0, b.length, 0))
        ob.matrix_parent_inverse = M.inverted()
        ob.location = b.head_local + Vector(geser_); ob.rotation_euler = [rad(r) for r in rot]
        return ob

    def titik(s, atas=0.0):
        """Titik di atas kepala (untuk emote atau target kamera)."""
        return s.pos + Vector((0, 0, (1.72 + atas) * s.g["skala"]))

    def muncul(s, t, dur=.3):
        muncul(s.arm, t, dur); return s

    def hilang(s, t, dur=.18):
        hilang(s.arm, t, dur); return s


# ---------------------------------------------------------------- emote
def emote(t, pos, jenis="seru", dur=1.0, uk=.32):
    """pos: titik (x,y,z) atau Tokoh. Simbol komik yang selalu menghadap kamera: seru, tanya, marah, zzz, hati, keringat, atau teks bebas."""
    if isinstance(pos, Tokoh):       # ikut bergerak bersama tokoh
        g = grup("emote", (.26, -.08, 1.86), induk=pos.arm)
    else:
        g = grup("emote", Vector(pos))
    c = g.constraints.new("COPY_ROTATION"); c.target = kamera().cam
    isi, w = {"seru": ("!", "#ffd23f"), "tanya": ("?", "#ffd23f"), "zzz": ("Z", "#ffffff"), "hati": ("<3", "#ff5d73")}.get(jenis, (jenis, "#ffffff"))
    if jenis == "marah":
        for a in range(4):
            x = grup("m", (0, 0, 0), (0, 0, a * 90), g)
            pipa([(uk * .12, uk * .42, 0), (uk * .14, uk * .20, 0), (uk * .20, uk * .14, 0), (uk * .42, uk * .12, 0)], uk * .055, "#e0243b", induk=x, jenis="nyala")
    elif jenis == "keringat":
        putaran([(.001, uk * .5), (uk * .10, uk * .18), (uk * .16, 0), (uk * .11, -uk * .12), (.001, -uk * .16)], warna="#7fd4ff", rot=(-90, 0, 0), induk=g)
    elif jenis == "zzz":
        n = max(1, int(dur / .55))
        for i in range(n):
            z = grup("z", (0, 0, 0), induk=g); teks("Z", uk * .7, warna="#ffffff", rot=(0, 0, 0), induk=z); teks("Z", uk * .82, (0, 0, -.01), "#27304a", (0, 0, 0), induk=z)
            t0 = t + i * .55; muncul(z, t0, .25); geser(z, t0, (uk * 1.1, uk * 2.2, 0), 1.1); hilang(z, t0 + .85, .25)
        for o in g.children_recursive:
            o.visible_shadow = False
        return g
    else:
        teks(isi, uk, warna=w, rot=(0, 0, 0), tebal=.012, induk=g); b = teks(isi, uk, (0, 0, -.02), "#1b1012", (0, 0, 0), induk=g); b.data.offset = uk * .045
    for o in g.children_recursive:
        o.visible_shadow = False
    muncul(g, t, .25); hilang(g, t + dur, .15)
    return g


# ---------------------------------------------------------------- kamera satu take
class Kamera:
    def __init__(s):
        sc = bpy.context.scene; c = bpy.data.cameras.new("kamera"); s.cam = _tautkan(bpy.data.objects.new("kamera", c)); sc.camera = s.cam
        s.tgt = grup("bidik"); k = s.cam.constraints.new("TRACK_TO"); k.target = s.tgt; k.track_axis = "TRACK_NEGATIVE_Z"; k.up_axis = "UP_Y"
        c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.clip_start = .03; c.clip_end = 400; s.shots = []

    def shot(s, t, pos, lihat, lensa=26, dorong=.07, geser_=(0, 0, 0), masuk=.45, potong=False):
        """Mulai menuju komposisi ini pada detik t, tiba dalam 'masuk' detik, lalu merayap pelan.
        dorong: porsi jarak yang didekati selama shot (negatif = mundur). geser_: pergeseran tambahan selama shot.
        potong=True: loncat seketika (sembunyikan di balik kilat putih atau benda yang lewat)."""
        s.shots.append(dict(t=t, pos=Vector(pos), lihat=Vector(lihat), lensa=lensa, dorong=dorong, geser=Vector(geser_), masuk=masuk, potong=potong)); return s

    def _selesai(s, akhir):
        S = sorted(s.shots, key=lambda x: x["t"])
        if not S:
            s.shot(0, (0, -4, 1.4), (0, 2, 1.1)); S = s.shots
        S[0]["t"] = min(S[0]["t"], 0); S[0]["potong"] = True

        def k(t, p, l, f):
            s.cam.location = p; s.tgt.location = l; s.cam.data.lens = f
            s.cam.keyframe_insert("location", frame=_f(t)); s.tgt.keyframe_insert("location", frame=_f(t)); s.cam.data.keyframe_insert("lens", frame=_f(t))
        for i, a in enumerate(S):
            e = S[i + 1]["t"] if i + 1 < len(S) else akhir
            t0 = a["t"] if a["potong"] else a["t"] + min(a["masuk"], max(.1, (e - a["t"]) * .7))
            k(t0, a["pos"], a["lihat"], a["lensa"])
            if e - 1 / FPS > t0:
                k(e - (1 / FPS if i + 1 < len(S) and S[i + 1]["potong"] else 0), a["pos"] + (a["lihat"] - a["pos"]) * a["dorong"] + a["geser"], a["lihat"] + a["geser"], a["lensa"])


    def periksa(s, akhir, langkah=4):
        """Cari saat kamera menembus/terlalu dekat dengan tokoh atau benda, atau pandangan terhalang."""
        sc = bpy.context.scene; masalah = []
        for f in range(1, round(akhir * FPS), langkah):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); a = s.cam.matrix_world.translation.copy(); arah = (s.tgt.matrix_world.translation - a)
            dekat = None
            for x, y in ((0, 0), (-.28, 0), (.28, 0), (0, .45), (0, -.45)):
                v = s.cam.matrix_world.to_quaternion() @ Vector((x, y, -1)); ok, p, _, _, ob, _ = sc.ray_cast(dg, a, v, distance=.45)
                if ok:
                    dekat = ob.name
            if dekat:
                masalah.append((f / FPS, dekat))
        blok = []
        for t, n in masalah:
            if blok and t - blok[-1][1] < .35:
                blok[-1][1] = t
            else:
                blok.append([t, t, n])
        for x in blok:
            print(f"[kit] PERINGATAN kamera < 0.45 m dari '{x[2]}' pada {x[0]:.2f}-{x[1]:.2f} dtk", flush=True)
        sc.frame_set(1)


_kam = None


def kamera():
    global _kam
    if _kam is None:
        _kam = Kamera()
    return _kam


# ---------------------------------------------------------------- langit & waktu
WAKTU = {"siang": ((1, 1, 1), 0, (54, 0, 16)), "sore": ((1.06, .72, .56), .14, (66, 0, 48)), "malam": ((.30, .36, .74), 1, (42, 0, -26))}
_matahari = None


def langit(awal="siang"):
    global _matahari
    w = bpy.data.worlds.new("langit"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])

    def M(op, a, b=0.0):
        n = N("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, bpy.types.NodeSocket):
                L(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return n.outputs[0]
    zz = M("MAXIMUM", sp.outputs[2], 0.0); d = M("ADD", zz, .12)
    cb = N("ShaderNodeCombineXYZ"); L(M("DIVIDE", sp.outputs[0], d), cb.inputs[0]); L(M("MULTIPLY", M("DIVIDE", sp.outputs[1], d), 1.5), cb.inputs[1])
    no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.25; no.inputs["Detail"].default_value = 7; no.inputs["Roughness"].default_value = .52; L(cb.outputs[0], no.inputs["Vector"])

    def R(x, a, b, c=0.0, e=1.0):
        n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; L(x, n.inputs[0])
        for i, y in enumerate((a, b, c, e)):
            n.inputs[i + 1].default_value = y
        return n.outputs[0]
    awan = M("MULTIPLY", R(no.outputs[0], .55, .635), R(zz, .03, .14)); g = R(zz, .0, .62)
    siang = _mix(nt, awan, _mix(nt, g, lin("#a9dcff"), lin("#1667c9")), _mix(nt, R(no.outputs[0], .60, .74), lin("#c9ddf2"), lin("#ffffff")))
    vo = N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 90; L(tc.outputs["Generated"], vo.inputs["Vector"])
    bint = M("LESS_THAN", vo.outputs["Distance"], .07)
    malam = _mix(nt, M("MULTIPLY", awan, .55), _mix(nt, bint, _mix(nt, g, lin("#2b4391"), lin("#070d3d")), lin("#dfe8ff")), lin("#5a6fb5"))
    gr = N("ShaderNodeGroup"); gr.node_tree = _grup_cahaya(); col = _mix(nt, gr.outputs[1], _mix(nt, 1.0, siang, gr.outputs[0], "MULTIPLY"), malam)
    lp = N("ShaderNodeLightPath"); col = _mix(nt, lp.outputs["Is Camera Ray"], (.26, .26, .26, 1), col)
    bg = N("ShaderNodeBackground"); L(col, bg.inputs[0]); o = N("ShaderNodeOutputWorld"); L(bg.outputs[0], o.inputs[0])
    l = bpy.data.lights.new("matahari", "SUN"); l.energy = 3.0; l.angle = rad(1.2); _matahari = _tautkan(bpy.data.objects.new("matahari", l))
    waktu(0, awal, 0)


_wk = None


def waktu(t, nama, dur=.8):
    """Ganti waktu: siang, sore, malam. Matahari berputar, jendela menyala."""
    global _wk
    g = _grup_cahaya(); T, V = g.nodes["Tint"].outputs[0], g.nodes["Malam"].outputs[0]

    def isi(n, tt):
        c, m, r = WAKTU[n]; T.default_value = (*c, 1); V.default_value = m; _matahari.rotation_euler = [rad(x) for x in r]
        T.keyframe_insert("default_value", frame=_f(tt)); V.keyframe_insert("default_value", frame=_f(tt)); _matahari.keyframe_insert("rotation_euler", frame=_f(tt))
    if _wk:
        isi(_wk, t)
    isi(nama, t + dur); _wk = nama


# ---------------------------------------------------------------- mulai & selesai
def mulai(awal="siang"):
    for b in (bpy.data.objects, bpy.data.meshes, bpy.data.materials):
        for x in list(b):
            b.remove(x)
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_set(1)
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    e = sc.eevee; e.use_shadows = True; e.taa_render_samples = 24
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .32; e.motion_blur_steps = 1
    sc.render.film_transparent = False
    langit(awal); kamera()


class Waktu:
    """Pembaca timeline.json: T.kal(3) = awal kalimat ke-3; T.kata('karet') = saat kata itu diucapkan."""

    def __init__(s, proyek):
        s.d = json.load(open(os.path.join(proyek, "timeline.json"), encoding="utf-8")); s.total = s.d["durasi"]

    def kal(s, n):
        return s.d["kalimat"][n - 1]["t0"]

    def akhir(s, n):
        return s.d["kalimat"][n - 1]["t1"]

    def kata(s, w, kalimat=None, ke=1):
        b = lambda x: "".join(c for c in x.lower() if c.isalnum())
        for k in s.d["kata"]:
            if (kalimat is None or k["kal"] == kalimat) and b(k["w"]).startswith(b(w)):
                ke -= 1
                if ke == 0:
                    return k["t0"]
        raise ValueError(f"kata '{w}' tidak ada di kalimat {kalimat}. Isi: " + " ".join(k["w"] for k in s.d["kata"] if kalimat in (None, k["kal"])))
