"""studio.py - pengendali produksi. Pakai Python yang punya numpy, pillow, edge-tts (faster-whisper bila memakai rekaman sendiri).

python studio.py siap                          cek alat
python studio.py suara  PROYEK [--rekaman vo.mp3] [--suara id-ID-ArdiNeural] [--laju +18%]
python studio.py cek    PROYEK [--waktu 1,2.5 | --rapat 12 15]   lembar gambar diam (cepat)
python studio.py pratinjau PROYEK              video kecil 10 fps lengkap dengan suara dan caption
python studio.py final  PROYEK [--proses 2]    render penuh 1080x1920 30 fps, bisa dilanjutkan
python studio.py rakit  PROYEK                 gabung ulang tanpa render (ganti musik/caption/handle)
python studio.py verifikasi PROYEK
PROYEK berisi naskah.txt, cerita.py, dan opsional pengaturan.json
"""
import sys, os, json, subprocess, argparse, hashlib, glob, shutil, re, difflib, asyncio, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SINI = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(SINI, "..", "assets", "fonts", "montserrat-tebal.ttf")
SR = 48000; FPS = 30; W, H = 1080, 1920
BAWAAN = {"handle": "", "suara": "id-ID-ArdiNeural", "laju": "+18%", "nada": "+0Hz", "jeda": 0.16, "kata_per_caption": 2, "musik": "", "vol_musik": 0.16,
          "vol_sfx": 0.5, "ekor": 0.5, "bloom": 0.30}


def atur(p):
    f = os.path.join(p, "pengaturan.json"); return {**BAWAAN, **(json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {})}


def blender():
    c = [os.environ.get("BLENDER", ""), shutil.which("blender") or ""] + sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"), reverse=True) + ["/Applications/Blender.app/Contents/MacOS/Blender"]
    for x in c:
        if x and os.path.exists(x):
            return x
    sys.exit("Blender tidak ditemukan. Pasang Blender 4.5+ dari blender.org atau set variabel BLENDER.")


def ff(*a, **k):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, a)], capture_output=True, **k)
    if r.returncode:
        sys.exit("ffmpeg gagal:\n" + r.stderr.decode("utf-8", "replace")[-1500:])


def baca(f):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def tulis(f, a):
    w = wave.open(f, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


# ------------------------------------------------------------ naskah & suara
def naskah(p):
    """Satu baris = satu kalimat. '#' = komentar. [tampil|ucap] memisahkan teks caption dan pelafalan."""
    L = []
    for b in open(os.path.join(p, "naskah.txt"), encoding="utf-8"):
        b = b.strip()
        if b and not b.startswith("#"):
            tok = []
            for m in re.finditer(r"\[([^|\]]+)\|([^\]]+)\](\S*)|(\S+)", b):
                tok.append((m[1] + (m[3] or ""), m[2] + (m[3] or "")) if m[1] else (m[4], m[4]))
            L.append(tok)
    return L


async def _tts(teks, f, c):
    import edge_tts
    k = {"boundary": "WordBoundary"} if "boundary" in edge_tts.Communicate.__init__.__code__.co_varnames else {}
    W_ = []
    with open(f, "wb") as o:
        async for x in edge_tts.Communicate(teks, c["suara"], rate=c["laju"], pitch=c["nada"], **k).stream():
            if x["type"] == "audio":
                o.write(x["data"])
            elif x["type"] == "WordBoundary":
                W_.append((x["offset"] / 1e7, (x["offset"] + x["duration"]) / 1e7, x["text"]))
    json.dump(W_, open(f + ".json", "w"))


def _bagi(tok, t0, t1):
    n = [len(a) + 1.5 for a, _ in tok]; s = sum(n); r = []; t = t0
    for x in n:
        r.append((t, t + (t1 - t0) * x / s)); t = r[-1][1]
    return r


def suara(p, rekaman=None):
    c = atur(p); L = naskah(p); os.makedirs(os.path.join(p, "suara"), exist_ok=True); kal, kata = [], []
    if rekaman:
        a = baca(rekaman); from faster_whisper import WhisperModel
        import scipy.signal as ss
        seg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(ss.resample_poly(a, 1, 3).astype(np.float32), language="id", word_timestamps=True)
        D = [(w.start, w.end, w.word) for s in seg for w in s.words]; b = lambda x: re.sub(r"\W", "", x.lower())
        T = [(i, d) for i, tok in enumerate(L) for d, _ in tok]; waktu_ = [None] * len(T)
        for m in difflib.SequenceMatcher(None, [b(x[1]) for x in T], [b(x[2]) for x in D], False).get_matching_blocks():
            for k in range(m.size):
                waktu_[m.a + k] = D[m.b + k][:2]
        cocok = sum(x is not None for x in waktu_) / len(T); i = 0
        while i < len(T):
            if waktu_[i] is None:
                j = i
                while j < len(T) and waktu_[j] is None:
                    j += 1
                t0 = waktu_[i - 1][1] if i else 0.0; t1 = waktu_[j][0] if j < len(T) else len(a) / SR
                for k, r in enumerate(_bagi([(x[1], "") for x in T[i:j]], t0, max(t1, t0 + .05))):
                    waktu_[i + k] = r
                i = j
            else:
                i += 1
        for (i, d), (x, y) in zip(T, waktu_):
            kata.append({"w": d, "t0": round(x, 3), "t1": round(y, 3), "kal": i + 1})
        for i, tok in enumerate(L):
            K = [k for k in kata if k["kal"] == i + 1]; kal.append({"n": i + 1, "t0": K[0]["t0"], "t1": K[-1]["t1"], "teks": " ".join(d for d, _ in tok)})
        out = a; print(f"Kata naskah yang cocok dengan rekaman: {cocok:.0%}")
    else:
        t = 0.0; P = []
        for i, tok in enumerate(L):
            u = " ".join(x for _, x in tok); h = hashlib.md5(f"{u}{c['suara']}{c['laju']}{c['nada']}".encode()).hexdigest()[:10]; f = os.path.join(p, "suara", h + ".mp3")
            if not os.path.exists(f + ".json"):
                for coba in range(4):
                    try:
                        asyncio.run(_tts(u, f, c)); break
                    except Exception as e:
                        if coba == 3:
                            sys.exit(f"Suara gagal dibuat: {e}")
                        time.sleep(2)
            a = baca(f); B = json.load(open(f + ".json")); keras = np.where(np.abs(a) > .012)[0]; s0 = max(0, keras[0] - int(.02 * SR)); s1 = min(len(a), keras[-1] + int(.05 * SR)); a = a[s0:s1]; o = t - s0 / SR
            n = [len(x.split()) for _, x in tok]
            if sum(n) == len(B):
                j = 0; R = []
                for m in n:
                    R.append((B[j][0] + o, B[j + m - 1][1] + o)); j += m
            else:
                R = _bagi(tok, B[0][0] + o, B[-1][1] + o)
            kata += [{"w": d, "t0": round(max(t, x), 3), "t1": round(y, 3), "kal": i + 1} for (d, _), (x, y) in zip(tok, R)]
            kal.append({"n": i + 1, "t0": round(t, 3), "t1": round(t + len(a) / SR, 3), "teks": " ".join(d for d, _ in tok)}); P.append(a); j = np.zeros(int(c["jeda"] * SR), np.float32); P.append(j); t += (len(a) + len(j)) / SR
        out = np.concatenate(P)
    tulis(os.path.join(p, "suara", "vo.wav"), out / (np.abs(out).max() + 1e-6) * .9)
    dur = round((kal[-1]["t1"] + c["ekor"]) * FPS) / FPS
    json.dump({"durasi": dur, "kalimat": kal, "kata": kata}, open(os.path.join(p, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k in kal:
        print(f"{k['n']:>3}  {k['t0']:6.2f}-{k['t1']:6.2f}  {k['teks']}")
    print(f"Durasi {dur:.2f} dtk, {len(kata)} kata, {len(kata) / dur:.2f} kata/dtk")


# ------------------------------------------------------------ SFX & musik sintetis
def _env(n, a=.005, d=.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)


def _saring(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (lo / (f + 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))


def _sapu(f0, f1, n, k=1.0):
    s = np.linspace(0, 1, n) ** k; return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** s) / SR)


def sfx(nama):
    r = np.random.default_rng(len(nama) * 7 + ord(nama[0])); N = lambda d: int(d * SR); z = lambda d: r.standard_normal(N(d))
    if nama == "pop":
        n = N(.11); x = _sapu(320, 980, n) * _env(n, .002, .035)
    elif nama == "whoosh":
        n = N(.42); s = np.linspace(0, 1, n); x = _saring(z(.42), 350, 3800) * np.sin(np.pi * s ** .8) ** 2 * .9
    elif nama == "debuk":
        n = N(.35); x = _sapu(150, 45, n, .5) * _env(n, .002, .09) + _saring(z(.35), 60, 900) * _env(n, .001, .04) * .5
    elif nama == "boing":
        n = N(.6); t = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(210 + 120 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 4) + 90 * t) / SR) * _env(n, .003, .2)
    elif nama == "karet":
        n = N(.7); t = np.arange(n) / SR; x = np.sign(_sapu(170, 520, n)) * (.6 + .4 * np.sin(2 * np.pi * 34 * t)); x = _saring(x, 250, 2600) * np.sin(np.pi * t / .7) ** .7 * .35
    elif nama == "jepret":
        n = N(.25); x = _saring(z(.25), 900, 9000) * _env(n, .0005, .018) + _sapu(900, 120, n, .3) * _env(n, .001, .05) * .7
    elif nama == "ding":
        n = N(1.0); t = np.arange(n) / SR; x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, .6, 4), (2637, .3, 6), (3955, .12, 9)))
    elif nama == "klik":
        n = N(.05); x = _saring(z(.05), 1500, 8000) * _env(n, .0005, .006)
    elif nama == "peluit":
        n = N(.55); t = np.arange(n) / SR; x = np.sin(2 * np.pi * 2350 * t + 6 * np.sin(2 * np.pi * 32 * t)) * np.minimum(1, np.minimum(t / .02, (.55 - t) / .05)) * .4
    elif nama == "ngorok":
        n = N(1.0); t = np.arange(n) / SR; x = _saring(np.sign(np.sin(2 * np.pi * (52 + 8 * t) * t)) + z(1.0) * .5, 90, 750) * np.sin(np.pi * t) ** 1.5 * .8
    elif nama == "mesin":
        n = N(1.2); t = np.arange(n) / SR; x = _saring(np.sign(_sapu(70, 170, n)) + z(1.2) * .25, 70, 1400) * np.sin(np.pi * t / 1.2) * .6
    elif nama == "seret":
        n = N(.8); t = np.arange(n) / SR; x = _saring(z(.8), 200, 1500) * (.6 + .4 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * t / .8) * .7
    elif nama == "kejut":
        n = N(.7); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) for f in (311, 370, 466)) * _env(n, .004, .22) * .3
    elif nama == "tring":
        x = np.zeros(N(1.0))
        for i, f in enumerate((1046, 1318, 1568, 2093)):
            n = N(.7); t = np.arange(n) / SR; o = N(i * .07); x[o:o + n] += (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * .4)[: len(x) - o]
    else:
        sys.exit(f"SFX '{nama}' tidak dikenal")
    return x / (np.abs(x).max() + 1e-9) * .8


def musik(dur, bpm=108):
    """Alunan petik ceria, tipis, tanpa vokal. Dibangkitkan sendiri sehingga bebas klaim."""
    n = int((dur + 2) * SR); m = np.zeros(n); b = 60 / bpm; r = np.random.default_rng(11)

    def nada(t, f, d, v, h=(1, .35, .12)):
        o = int(t * SR); k = min(int(d * 4 * SR), n - o)
        if k > 0:
            x = np.arange(k) / SR; m[o:o + k] += v * sum(a * np.sin(2 * np.pi * f * (i + 1) * x) * np.exp(-x / d * (1 + i * .8)) for i, a in enumerate(h)) * np.minimum(1, x / .004)
    A = [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)]; hz = lambda s: 261.63 * 2 ** (s / 12); t = 0.0; i = 0
    while t < dur:
        k = A[(i // 8) % 4]; q = i % 8
        if q in (0, 4):
            nada(t, hz(k[0] - 24 + (7 if q == 4 else 0)), .28, .50, (1, .5, .2))
        if q in (2, 6):
            for s in k:
                nada(t, hz(s - 12), .10, .17)
        if r.random() < .62:
            nada(t, hz(k[r.integers(3)] + 12), .13, .20, (1, .1, .25))
        o = int(t * SR); w = min(int(.03 * SR), n - o); m[o:o + w] += r.standard_normal(w) * np.exp(-np.arange(w) / SR / .008) * (.05 if q % 2 else .025)
        t += b / 2; i += 1
    return m / np.abs(m).max() * .8


def campur(p, dur):
    c = atur(p); n = int(dur * SR); vo = baca(os.path.join(p, "suara", "vo.wav")); v = np.zeros(n); v[:min(n, len(vo))] = vo[:n]
    ev = json.load(open(os.path.join(p, "peristiwa.json"), encoding="utf-8")) if os.path.exists(os.path.join(p, "peristiwa.json")) else {"sfx": []}; S = np.zeros(n)
    for e in ev["sfx"]:
        f = os.path.join(p, "sfx", e["suara"]); x = baca(f) if "." in e["suara"] and os.path.exists(f) else sfx(e["suara"]); o = int(max(0, e["t"]) * SR); k = min(len(x), n - o)
        if k > 0:
            S[o:o + k] += x[:k] * e.get("vol", 1)
    if c["musik"]:
        M = baca(os.path.join(p, c["musik"])); M = np.tile(M, int(np.ceil(n / len(M))))[:n]; M = M / (np.abs(M).max() + 1e-9) * .8
    else:
        M = musik(dur)[:n]
    e = np.convolve(np.abs(v[::480]), np.ones(25) / 25, "same"); g = np.interp(np.arange(n), np.arange(len(e)) * 480, 1 - .45 * np.clip(e / .08, 0, 1)); k = int(.4 * SR); M = M * g; M[-k:] *= np.linspace(1, 0, k)
    tulis(os.path.join(p, "suara", "campur.wav"), np.tanh((v + S * c["vol_sfx"] + M * c["vol_musik"]) * .8))


# ------------------------------------------------------------ caption
def potongan(p):
    c = atur(p); K = json.load(open(os.path.join(p, "timeline.json"), encoding="utf-8")); G = []
    for k in K["kata"]:
        g = G[-1] if G else None; bersih = re.sub(r"^[^\w]+|[^\w]+$", "", k["w"]).upper()
        if not bersih:
            continue
        if g and g["kal"] == k["kal"] and len(g["w"]) < c["kata_per_caption"] and not g["henti"] and len(" ".join(g["w"] + [bersih])) <= 16:
            g["w"].append(bersih)
        else:
            G.append({"t0": k["t0"], "w": [bersih], "kal": k["kal"]}); g = G[-1]
        g["henti"] = k["w"][-1] in ".,?!:;"
    for a, b in zip(G, G[1:]):
        a["t1"] = b["t0"]
    G[-1]["t1"] = K["durasi"]; G[0]["t0"] = 0
    return G, K["durasi"]


def _gbr(t, uk=76):
    i = Image.new("RGBA", (W, 200)); d = ImageDraw.Draw(i); f = ImageFont.truetype(FONT, uk)
    while d.textlength(t, f) > W * .78:
        uk -= 2; f = ImageFont.truetype(FONT, uk)
    d.text((W / 2, 104), t, (0, 0, 0, 90), f, "mm", stroke_width=9, stroke_fill=(0, 0, 0, 90)); d.text((W / 2, 100), t, "#f7f7f5", f, "mm", stroke_width=7, stroke_fill="#101014"); return i


def rakit(p, dir_, keluar, langkah=1, kecil=False):
    c = atur(p); G, dur = potongan(p); campur(p, dur); tot = round(dur * FPS); tmp = os.path.join(p, "kerja"); os.makedirs(tmp, exist_ok=True); cap = os.path.join(tmp, "caption.mov")
    P = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x200", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", cap], stdin=subprocess.PIPE)
    simpan = {}; j = 0
    for i in range(tot):
        t = i / FPS
        while j + 1 < len(G) and G[j + 1]["t0"] <= t + 1e-6:
            j += 1
        if j not in simpan:
            simpan = {j: _gbr(" ".join(G[j]["w"])).tobytes()}
        P.stdin.write(simpan[j])
    P.stdin.close(); P.wait()
    wm = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(wm)
    if c["handle"]:
        d.text((52, 92), c["handle"], (255, 255, 255, 150), ImageFont.truetype(FONT, 38), "lm")
    wm.save(os.path.join(tmp, "handle.png")); berkas = sorted(glob.glob(os.path.join(dir_, "f[0-9]*[0-9].jpg"))); harus = len(range(1, tot + 1, langkah))
    if len(berkas) != harus:
        sys.exit(f"Frame belum lengkap: {len(berkas)} dari {harus}. Jalankan lagi perintah render.")
    daftar = os.path.join(tmp, "frame.txt"); open(daftar, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(x)}'\nduration {langkah / FPS:.6f}\n".replace("\\", "/") for x in berkas))
    ev = json.load(open(os.path.join(p, "peristiwa.json"), encoding="utf-8")) if os.path.exists(os.path.join(p, "peristiwa.json")) else {}
    kil = "".join(f",fade=t=in:st={max(0, t):.3f}:d=0.35:color=white:enable='between(t,{t:.3f},{t + .35:.3f})',fade=t=out:st={max(0, t - .3):.3f}:d=0.3:color=white:enable='between(t,{t - .3:.3f},{t:.3f})'" for t in ev.get("kilat", []))
    fl = (f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=gbrp{kil},split[a][b];[b]scale=iw/4:-2,curves=all='0/0 0.62/0 1/1',gblur=sigma=9,scale={W}:{H}[c];"
          f"[a][c]blend=all_mode=screen:all_opacity={c['bloom']},eq=saturation=1.08:contrast=1.03,vignette=angle=PI/14[v];[v][1:v]overlay=0:{round(H * .7227) - 100}[w];[w][2:v]overlay=0:0" + (",scale=540:960" if kecil else "") + ",format=yuv420p[o]")
    ff("-f", "concat", "-safe", "0", "-i", daftar, "-i", cap, "-loop", "1", "-i", os.path.join(tmp, "handle.png"), "-i", os.path.join(p, "suara", "campur.wav"), "-filter_complex", fl, "-map", "[o]", "-map", "3:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
       "-c:v", "libx264", "-preset", "veryfast" if kecil else "slow", "-crf", "24" if kecil else "17", "-profile:v", "high", "-r", FPS, "-frames:v", tot, "-t", f"{dur:.4f}", "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-movflags", "+faststart", keluar)
    print("Jadi:", keluar)


# ------------------------------------------------------------ render
def _sidik(p):
    h = hashlib.md5()
    for f in [os.path.join(p, "cerita.py"), os.path.join(p, "timeline.json"), os.path.join(SINI, "kit.py"), os.path.join(SINI, "lokasi.py")]:
        if os.path.exists(f):
            h.update(open(f, "rb").read())
    return h.hexdigest()


def render(p, dir_, arg, proses=1):
    s = os.path.join(dir_, "sidik.txt"); sd = _sidik(p)
    if os.path.isdir(dir_) and (not os.path.exists(s) or open(s).read() != sd):
        shutil.rmtree(dir_)          # adegan berubah: frame lama tidak berlaku
    os.makedirs(dir_, exist_ok=True); open(s, "w").write(sd)
    for x in glob.glob(os.path.join(dir_, "*.x")):
        if not os.path.exists(x[:-2]):
            os.remove(x)             # sisa proses yang terhenti
    P = []
    for i in range(proses):
        log = open(os.path.join(dir_, f"log{i}.txt"), "w", encoding="utf-8")
        P.append(subprocess.Popen([blender(), "-b", "--factory-startup", "-P", os.path.join(SINI, "jalankan.py"), "--", "--proyek", p, "--keluar", dir_, *map(str, arg)], stdout=log, stderr=subprocess.STDOUT))
    kode = [x.wait() for x in P]
    for b in open(os.path.join(dir_, 'log0.txt'), encoding='utf-8', errors='replace'):
        if 'PERINGATAN' in b:
            print(b.strip())
    if any(kode):
        t = open(os.path.join(dir_, f"log{[bool(k) for k in kode].index(True)}.txt"), encoding="utf-8", errors="replace").read(); i = t.find("Traceback"); sys.exit("Render gagal:\n" + t[i if i >= 0 else -2500:][:3500])


def lembar(gbr, label, keluar, kolom=6, lebar=270):
    t = round(lebar * 16 / 9); b = (len(gbr) + kolom - 1) // kolom; S = Image.new("RGB", (kolom * lebar, b * (t + 44)), "#111"); d = ImageDraw.Draw(S); f = ImageFont.truetype(FONT, 14)
    for i, (g, l) in enumerate(zip(gbr, label)):
        x, y = i % kolom * lebar, i // kolom * (t + 44); S.paste(Image.open(g).resize((lebar, t)), (x, y)); d.text((x + 5, y + t + 4), l, "#ffe27a", f)
    S.save(keluar, quality=88); print("Lembar:", keluar)


def cek(p, waktu=None, rapat=None):
    T = json.load(open(os.path.join(p, "timeline.json"), encoding="utf-8")); dur = T["durasi"]
    if rapat:
        W_ = list(np.linspace(rapat[0], rapat[1], 18))
    elif waktu:
        W_ = [float(x) for x in waktu.split(",")]
    else:
        W_ = [k["t0"] + (k["t1"] - k["t0"]) * s for k in T["kalimat"] for s in (.12, .5, .9)]
    W_ = [max(0, min(dur - .04, x)) for x in W_]; d = os.path.join(p, "kerja", "cek"); shutil.rmtree(d, ignore_errors=True)
    render(p, d, ["--mode", "cek", "--waktu", ",".join(f"{x:.3f}" for x in W_), "--skala", .4, "--sampel", 12]); F, L = [], []
    for x in W_:
        F.append(os.path.join(d, f"f{round(x * FPS) + 1:05d}.jpg")); k = [q["w"] for q in T["kata"] if q["t0"] - .5 <= x <= q["t1"] + .5]; L.append(f"{x:.2f}s\n" + " ".join(k)[:32])
    n = 1
    for i in range(0, len(F), 18):
        lembar(F[i:i + 18], L[i:i + 18], os.path.join(p, f"cek{n}.jpg")); n += 1


def verifikasi(p, f):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration,size", "-of", "json", f], capture_output=True).stdout)
    v = r["streams"][0]; T = json.load(open(os.path.join(p, "timeline.json"), encoding="utf-8")); harap = round(T["durasi"] * FPS)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.0006:d=1.2", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True).stderr.decode("utf-8", "replace"); I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e); pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    print(f"Video   {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} fps, {v['nb_read_frames']} frame (target {harap}) {'OK' if int(v['nb_read_frames']) == harap else 'BEDA'}")
    print(f"Durasi  {float(r['format']['duration']):.2f} dtk, {int(r['format']['size']) / 1e6:.1f} MB; audio {r['streams'][1]['codec_name']}")
    print(f"Suara   {I[-1]} LUFS (target -14), puncak {pk[-1] if pk else '?'} dBFS"); print("Hitam  ", re.findall(r"black_start:\S+ black_end:\S+", e) or "tidak ada"); print("Beku   ", re.findall(r"freeze_start: \S+", e) or "tidak ada")
    d = os.path.join(p, "kerja", "v"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); dur = float(r["format"]["duration"]); F = []
    for i in range(18):
        t = dur * (i + .5) / 18; g = os.path.join(d, f"{i:02d}.jpg"); ff("-ss", f"{t:.3f}", "-i", f, "-frames:v", 1, g); F.append((g, f"{t:.2f}s"))
    lembar([x[0] for x in F], [x[1] for x in F], os.path.join(p, "verifikasi.jpg"))


def siap():
    print("Python ", sys.version.split()[0], sys.executable); print("Blender", blender())
    for x in ("ffmpeg", "ffprobe"):
        print(x, shutil.which(x) or "TIDAK ADA")
    for m in ("edge_tts", "scipy", "faster_whisper"):
        try:
            __import__(m); print(m, "ada")
        except Exception:
            print(m, "TIDAK ADA", "(wajib untuk suara otomatis)" if m == "edge_tts" else "(hanya untuk rekaman sendiri)")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("aksi"); a.add_argument("proyek", nargs="?"); a.add_argument("--rekaman"); a.add_argument("--waktu"); a.add_argument("--rapat", nargs=2, type=float); a.add_argument("--proses", type=int, default=2); x = a.parse_args(); p = os.path.abspath(x.proyek) if x.proyek else None; nama = os.path.basename(p) if p else ""; kr = os.path.join(p, "kerja") if p else ""
    if x.aksi == "siap":
        siap()
    elif x.aksi == "suara":
        suara(p, x.rekaman)
    elif x.aksi == "cek":
        cek(p, x.waktu, x.rapat)
    elif x.aksi == "pratinjau":
        d = os.path.join(kr, "pratinjau"); render(p, d, ["--mode", "render", "--skala", .4, "--langkah", 3, "--sampel", 8], x.proses); rakit(p, d, os.path.join(p, nama + "_pratinjau.mp4"), 3, True)
    elif x.aksi == "final":
        t = time.time(); d = os.path.join(kr, "final"); render(p, d, ["--mode", "render", "--sampel", 24], x.proses); print(f"Render {time.time() - t:.0f} dtk"); f = os.path.join(p, nama + ".mp4"); rakit(p, d, f); verifikasi(p, f)
    elif x.aksi == "rakit":
        f = os.path.join(p, nama + ".mp4"); rakit(p, os.path.join(kr, "final"), f); verifikasi(p, f)
    elif x.aksi == "verifikasi":
        verifikasi(p, os.path.join(p, nama + ".mp4"))
    else:
        sys.exit(__doc__)
