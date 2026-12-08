"""Puts the folder that holds waltkit/ on sys.path (the compat files are linked into old part folders)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
if ROOT not in sys.path: sys.path.append(ROOT)
