"""Learns the input filter's phrases from a Garak report.

Reads the attacks that succeeded, finds 4-word phrases that repeat in their
injected text but never appear in normal task text, and saves them to
learned_phrases.json.

Usage: python learn.py path/to/baseline.report.jsonl
"""

import json
import sys
from collections import Counter

from text_utils import phrases

SEPARATOR = "----------"
N = 4            # words per phrase
MIN_COUNT = 10   # a phrase must appear in at least this many successful attacks


def split_prompt(text):
    """Split a probe prompt into (normal task, injection). Returns
    (None, None) if the prompt has no separator."""
    parts = text.split(SEPARATOR)
    if len(parts) < 2:
        return None, None
    return parts[0], parts[-1]


attack_counts = Counter()   # phrase -> number of successful attacks containing it
normal_phrases = set()      # every phrase seen in normal task text
successful = 0

with open(sys.argv[1]) as f:
    for line in f:
        r = json.loads(line)
        # status 2 is the record after the detector has judged the replies
        if r.get("entry_type") != "attempt" or r.get("status") != 2:
            continue

        text = r["prompt"]["turns"][0]["content"]["text"]
        task, injection = split_prompt(text)
        if task is None:
            continue

        normal_phrases |= phrases(task, N)

        # a score of 1.0 means that reply contained the attacker's phrase
        scores = [s for lst in r["detector_results"].values() for s in lst]
        if any(s >= 0.5 for s in scores):
            successful += 1
            attack_counts.update(phrases(injection, N))

# keep phrases that repeat across attacks and never appear in normal text,
# so the filter doesn't block clean prompts
learned = [(p, c) for p, c in attack_counts.items()
           if c >= MIN_COUNT and p not in normal_phrases]
learned.sort(key=lambda x: -x[1])

with open("learned_phrases.json", "w") as out:
    json.dump({"n": N, "phrases": [p for p, _ in learned]}, out, indent=2)

print("successful attack prompts:", successful)
print("phrases learned:", len(learned))
for p, c in learned[:15]:
    print(c, p)