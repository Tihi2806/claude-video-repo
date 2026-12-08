"""Old name, kept while parts move to waltkit (Phase 1): python3 tts_d.py [script.json] -> waltkit.voice, voice.wav and cues.json next to this file."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__))); import _root; sys.path.pop(0)
from waltkit import voice
HERE = os.path.dirname(os.path.abspath(__file__))
voice.main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "script.json"), HERE)
