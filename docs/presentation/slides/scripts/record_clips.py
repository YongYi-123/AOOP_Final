import sys
import importlib
names = sys.argv[1:]
mods = [importlib.import_module(m) for m in ("clips_hub", "clips_games")]
for n in names:
    for m in mods:
        if hasattr(m, n):
            print("== recording", n, flush=True)
            getattr(m, n)()
            break
    else:
        print("unknown clip", n)
