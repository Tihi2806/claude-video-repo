"""Where things are. ROOT is the folder that holds waltkit/ (on the Mac: ~/walt). Override with WALT_ROOT, WALT_BUILD, WALT_MODELS."""
import os
ROOT = os.environ.get("WALT_ROOT") or os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FONTS = os.path.join(os.path.dirname(os.path.realpath(__file__)), "assets", "fonts")
MODELS = os.environ.get("WALT_MODELS") or os.path.join(ROOT, "models")
BUILD = os.environ.get("WALT_BUILD") or os.path.join(ROOT, "build")
EPISODES = os.path.join(ROOT, "episodes")
def part_of(path):
    """episodes/<episode>/<part>/scenes.py -> ("<episode>", "<part>")"""
    d = os.path.dirname(os.path.realpath(path)); return os.path.basename(os.path.dirname(d)), os.path.basename(d)
def build_dir(episode, part): return os.path.join(BUILD, episode, part)
def source_dir(episode, part): return os.path.join(EPISODES, episode, part)
