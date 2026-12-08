"""What a part imports: `from waltkit.scene import *` gives the same names as the old `from anim15 import *` (Walt v1.5, the motion engine,
the drawing kit) plus Film. The marks a part uses it still imports by name from waltkit.marks, as it did from identity."""
from .anim import *
from .film import Film
