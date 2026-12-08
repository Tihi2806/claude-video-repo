"""Old name, kept while parts move to waltkit (Phase 1): python3 sound.py -> waltkit.sound (in the current folder)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__))); import _root; sys.path.pop(0)
from waltkit import sound
sound.main()
