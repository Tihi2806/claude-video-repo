"""Old name, kept while parts move to waltkit (Phase 1): `import identity` gives waltkit.marks itself (the same module object)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__))); import _root; sys.path.pop(0)
import waltkit.marks as _m
sys.modules[__name__] = _m
