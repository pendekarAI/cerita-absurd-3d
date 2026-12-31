"""Dijalankan di dalam Blender oleh studio.py:
blender -b --factory-startup -P jalankan.py -- --proyek DIR --skrip cerita.py --mode cek|render --skala 0.33 ..."""
import sys, os, argparse, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kit

p = argparse.ArgumentParser()
p.add_argument("--proyek", required=True); p.add_argument("--skrip", default="cerita.py")
p.add_argument("--mode", default="cek"); p.add_argument("--waktu", default="")
p.add_argument("--skala", type=float, default=1.0); p.add_argument("--langkah", type=int, default=1)
p.add_argument("--dari", type=int, default=0); p.add_argument("--sampai", type=int, default=0)
p.add_argument("--sampel", type=int, default=24); p.add_argument("--keluar", required=True)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])

try:
    proyek = os.path.abspath(a.proyek); sys.path.insert(0, proyek)
    ns = {"__file__": os.path.join(proyek, a.skrip), "__name__": "cerita", "PROYEK": proyek}
    src = open(ns["__file__"], encoding="utf-8").read()
    t0 = time.time(); exec(compile(src, ns["__file__"], "exec"), ns)
    sc = bpy.context.scene; total = ns.get("DURASI") or (kit.Waktu(proyek).total if os.path.exists(os.path.join(proyek, "timeline.json")) else 5)
    kit.kamera()._selesai(total)
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, round(a.skala * 100)
    sc.eevee.taa_render_samples = a.sampel
    r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95
    sc.frame_start, sc.frame_end = 1, round(total * kit.FPS)
    print(f"[kit] adegan siap {time.time()-t0:.1f}s, {len(bpy.data.objects)} objek, {sc.frame_end} frame", flush=True)
    os.makedirs(a.keluar, exist_ok=True)
    if a.skrip == "cerita.py":
        import json
        json.dump(kit._peristiwa, open(os.path.join(proyek, "peristiwa.json"), "w"))
    if a.mode == "cek" and a.skrip == "cerita.py":
        kit.kamera().periksa(total)
    if a.mode == "blend":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.keluar, "adegan.blend"))
    else:
        if a.mode == "cek":
            fr = [max(1, min(sc.frame_end, round(float(x) * kit.FPS) + 1)) for x in a.waktu.split(",") if x]
        else:
            fr = range(a.dari or 1, (a.sampai or sc.frame_end) + 1, a.langkah)
        n = 0
        for f in fr:
            out = os.path.join(a.keluar, f"f{f:05d}.jpg")
            if a.mode != "cek":
                # penanda 'x' supaya beberapa proses bisa berbagi pekerjaan dan render bisa dilanjutkan
                try:
                    os.close(os.open(out + ".x", os.O_CREAT | os.O_EXCL))
                except FileExistsError:
                    continue
            sc.frame_set(f); r.filepath = out[:-4] + ".tmp.jpg"; bpy.ops.render.render(write_still=True)
            os.replace(out[:-4] + ".tmp.jpg", out); n += 1
            if n % 30 == 0:
                print(f"[kit] {f}/{sc.frame_end}  {(time.time()-t0)/n:.2f}s/frame", flush=True)
        print(f"[kit] selesai {n} frame dalam {time.time()-t0:.1f}s", flush=True)
except Exception:
    traceback.print_exc(); print("[kit] GAGAL", flush=True); os._exit(3)
os._exit(0)
