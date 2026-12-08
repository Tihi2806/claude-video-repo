"""Old name, kept while parts move to waltkit (Phase 1): `import anim15` gives waltkit.anim itself (the same module object)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__))); import _root; sys.path.pop(0)
import waltkit.anim as _m
sys.modules[__name__] = _m
