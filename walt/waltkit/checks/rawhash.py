"""Hash of every 10th raw frame (the RGBA array that goes into x264), one line "<frame> <md5>" per frame. Shows whether the drawing changed,
independent of the encoder. A target is a part of an episode ("paycheck/ch6": episodes/paycheck/ch6/scenes.py) or an old-style film file
(paycheck/b/ch6/ch6.py, run in its own folder).
usage: python3 -m waltkit.checks.rawhash <target> <out.txt> [processes, default 2] [step, default 10]"""
import hashlib, importlib, importlib.util, os, subprocess, sys

def load(target):
    from waltkit import paths
    if target.endswith(".py"):
        target = os.path.abspath(target); d = os.path.dirname(target); os.chdir(d); sys.path.insert(0, d); sys.argv = [target]
        spec = importlib.util.spec_from_file_location("film_under_test", os.path.abspath(target)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
    ep, part = target.strip("/").split("/")
    if paths.ROOT not in sys.path: sys.path.insert(0, paths.ROOT)
    return importlib.import_module(f"episodes.{ep}.{part}.scenes")

def worker(target, i, n, step, out):
    m = load(target); N = round(m.DUR * m.FPS); qs = list(range(0, N, step))[i::n]
    with open(out, "w") as fo:
        for q in qs: fo.write(f"{q} {hashlib.md5(m.frame(q / m.FPS).tobytes()).hexdigest()}\n")

if __name__ == "__main__":
    if sys.argv[1] == "--worker": worker(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]); sys.exit()
    target, out = sys.argv[1], os.path.abspath(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 2; step = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))), os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep))
    import tempfile; tmp = tempfile.mkdtemp(prefix="rawhash-")                    # worker files outside the project (the Mac folder allows no delete)
    ps = [subprocess.Popen([sys.executable, "-m", "waltkit.checks.rawhash", "--worker", target, str(i), str(n), str(step), f"{tmp}/{i}.txt"], env=env) for i in range(n)]
    assert all(p.wait() == 0 for p in ps), "a worker failed"
    rows = sorted((int(l.split()[0]), l) for i in range(n) for l in open(f"{tmp}/{i}.txt")); open(out, "w").write("".join(l for _, l in rows))
    for i in range(n): os.remove(f"{tmp}/{i}.txt")
    os.rmdir(tmp)
    print(len(rows), "frames", hashlib.md5(open(out, "rb").read()).hexdigest(), out)
