"""Old name, kept while parts move to waltkit (Phase 1): `import waltlib` gives waltkit.draw itself (the same module object)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__))); import _root; sys.path.pop(0)
import waltkit.draw as _m
sys.modules[__name__] = _m
