"""Render the film frame by frame and add the music. Needs: playwright, imageio-ffmpeg, a Chromium. Add times to get still frames instead."""
import base64, glob, os, subprocess, sys
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
import music

ROOT = Path(__file__).parent.parent
out = ROOT / "dist/sopan-sans-demo.mp4"
exe = sorted(glob.glob(os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))[-1]
with sync_playwright() as p:
    page = p.chromium.launch(executable_path=exe).new_page()
    page.on("pageerror", lambda e: sys.exit(f"film error: {e}"))
    page.goto(f"file://{ROOT}/build/film.html#render")
    page.evaluate("d3Motion.ready")
    page.evaluate("() => { window.c = document.createElement('canvas'); c.width = d3Motion.width; c.height = d3Motion.height; }")
    fps, n = page.evaluate("[d3Motion.fps, Math.round(d3Motion.duration * d3Motion.fps)]")
    music.save(ROOT / "build/music.wav", n / fps, [m[0] for m in page.evaluate("d3Motion.moments.morphs")])
    if sys.argv[1:]:
        times = [float(x) for x in sys.argv[1:]]
        png = page.evaluate("""ts => { const s = document.createElement('canvas'), k = 3, w = 640, h = 213; s.width = w * k; s.height = (h + 6) * Math.ceil(ts.length / k);
            const x = s.getContext('2d'); ts.forEach((t, i) => { x.drawImage(d3Motion.renderAt(t, c), i % k * w, Math.floor(i / k) * (h + 6), w - 6, h); }); return s.toDataURL(); }""", times)
        (ROOT / "build/sheet.png").write_bytes(base64.b64decode(png.split(",")[1]))
        print("seconds", n / fps, page.evaluate("d3Motion.moments"))
        sys.exit()
    assert page.evaluate("() => { const at = f => d3Motion.renderAt(f / 60, c).toDataURL(); const a = at(301); at(1080); return a === at(301); }"), "a frame must not depend on the frame before it"
    ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps),
                           "-i", "-", "-i", str(ROOT / "build/music.wav"), "-c:a", "aac", "-b:a", "192k", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(0, n, 30):
        for f in page.evaluate("([a, b]) => { const r = []; for (let f = a; f < b; f++) r.push(d3Motion.renderAt(f / 60, c).toDataURL('image/jpeg', .98).slice(23)); return r; }", [i, min(i + 30, n)]):
            ff.stdin.write(base64.b64decode(f))
    ff.stdin.close()
    assert ff.wait() == 0
frames, seconds = imageio_ffmpeg.count_frames_and_secs(str(out))
assert frames == n
print(out.name, f"{frames} frames, {seconds:.2f} s, {out.stat().st_size / 1e6:.1f} MB")
