"""What chapters 2-8 take from chapter 1: they import chapter 1 as a library (K): wipe, pencil_part, leader, plate_sheet, numdot, strip, tgt,
P2S, the 22 board constants and K.TEND (a moment in chapter 1's voice). So chapter 1 is built first (part.json "after": ["ch1"]).
Phase 1 moves code only; turning these into components is later work (Phase 3b, when Walt #2 needs them)."""
from episodes.paycheck.ch1 import scenes as ch1
