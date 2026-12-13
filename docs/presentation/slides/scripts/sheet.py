"""Contact sheet of an mp4 for visual checks: python sheet.py clip.mp4 out.png [n]"""
import sys, subprocess, glob, os, tempfile
import imageio_ffmpeg
from PIL import Image
ff = imageio_ffmpeg.get_ffmpeg_exe()
src, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
d = tempfile.mkdtemp()
_h,_m,_s = subprocess.run([ff, "-i", src], capture_output=True, text=True).stderr.split("Duration: ")[1].split(",")[0].split(":")
dur = int(_h)*3600 + int(_m)*60 + float(_s)
fps = n / max(dur, 1)
subprocess.run([ff, "-v", "error", "-i", src, "-vf", f"fps={fps},scale=480:-1", f"{d}/f%02d.png"], check=True)
fs = sorted(glob.glob(d + "/f*.png"))[:n]
ims = [Image.open(f) for f in fs]
w, h = ims[0].size
cols = 4
sheet = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out)
print(len(ims), "frames", dur)
