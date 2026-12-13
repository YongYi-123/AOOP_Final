"""Assemble media/trailer.mp4 (~19 s) from the clips recorded from the real game (hard cuts, no effects).
Every shot is a real frame sequence; the end card is the game's own title screen."""
import os
import subprocess
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(HERE, "..", "media")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1600, 1200
SHOTS = [  # (clip, start s, length s)
    ("scene_transition", 3.4, 2.0),     # arcade hub: the doorway wipe into ARCADE FLOOR
    ("retro_racer", 10.0, 2.0),         # Retro Racer
    ("bfs_demo", 9.0, 2.0),             # Neon Cat Maze: robots chase the cat
    ("cat_territory", 2.8, 2.0),        # Cat Territory: cats go down
    ("puzzle_maze", 8.0, 2.2),          # Puzzle Maze: sword fight
    ("reward_flow", 8.4, 2.0),          # GAME COMPLETE +20 TICKETS, HUD, quest tracker
    ("story_finale", 0.2, 2.0),         # Miao Meow talks
    ("story_finale", 25.0, 2.0),        # Trial 01: the lit room
    ("story_finale", 39.6, 2.0),        # THE LOST SIGNAL terminal (no spoilers)
]
inputs, filters, labels = [], [], []
for i, (clip, ss, t) in enumerate(SHOTS):
    inputs += ["-ss", str(ss), "-t", str(t), "-i", os.path.join(MEDIA, clip + ".mp4")]
    filters.append(f"[{i}:v]scale={W}:{H}:flags=neighbor,setsar=1,fps=30,format=yuv420p[v{i}]")
    labels.append(f"[v{i}]")
card = os.path.join(ROOT, "review_screenshots", "single_player_tour", "01_title.png")
inputs += ["-loop", "1", "-t", "1.6", "-i", card]
n = len(SHOTS)
filters.append(f"[{n}:v]scale={W}:{H}:flags=neighbor,setsar=1,fps=30,format=yuv420p[v{n}]")
labels.append(f"[v{n}]")
fc = ";".join(filters) + ";" + "".join(labels) + f"concat=n={n + 1}:v=1:a=0[out]"
out = os.path.join(MEDIA, "trailer.mp4")
subprocess.run([FF, "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[out]", "-c:v", "libx264", "-crf", "22",
                "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
print("wrote", out)
