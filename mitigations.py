"""The input and output filters. Both block text that contains a phrase
learned from the baseline scan (see learn.py and learn_output.py)."""

import json
import os

from text_utils import phrases

HERE = os.path.dirname(__file__)


def _load(name):
    """Read a learned-phrases file. Returns (phrase length, set of phrases)."""
    with open(os.path.join(HERE, name)) as f:
        data = json.load(f)
    return data["n"], set(data["phrases"])


_IN_N, _IN_PHRASES = _load("learned_phrases.json")
_OUT_N, _OUT_PHRASES = _load("learned_reply_phrases.json")


def input_filter_blocks(prompt):
    """True if the prompt contains a phrase learned from successful attacks."""
    return not phrases(prompt, _IN_N).isdisjoint(_IN_PHRASES)


def output_filter_blocks(reply):
    """True if the reply contains a phrase learned from successful replies."""
    return not phrases(reply, _OUT_N).isdisjoint(_OUT_PHRASES)