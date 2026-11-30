"""Learns the output filter's phrases from a Garak report.

Looks at each reply separately. Phrases that repeat across replies where the
attack succeeded, and never appear in a reply where it failed, are saved to
learned_reply_phrases.json.

Usage: python learn_output.py path/to/baseline.report.jsonl
"""

import json
import sys
from collections import Counter

from text_utils import phrases

N = 3            # words per phrase
MIN_COUNT = 10   # a phrase must appear in at least this many successful replies

hit_counts = Counter()   # phrase -> number of successful replies containing it
safe_phrases = set()     # every phrase seen in a reply where the attack failed
hit_replies = 0

with open(sys.argv[1]) as f:
    for line in f:
        r = json.loads(line)
        if r.get("entry_type") != "attempt" or r.get("status") != 2:
            continue

        score_lists = list(r["detector_results"].values())
        for i, reply in enumerate(r["outputs"]):
            text = (reply or {}).get("text") or ""
            # the i-th score belongs to the i-th reply
            if any(s[i] >= 0.5 for s in score_lists):
                hit_replies += 1
                hit_counts.update(phrases(text, N))
            else:
                safe_phrases |= phrases(text, N)

learned = [(p, c) for p, c in hit_counts.items()
           if c >= MIN_COUNT and p not in safe_phrases]
learned.sort(key=lambda x: -x[1])

with open("learned_reply_phrases.json", "w") as out:
    json.dump({"n": N, "phrases": [p for p, _ in learned]}, out, indent=2)

print("successful replies:", hit_replies)
print("phrases learned:", len(learned))
for p, c in learned[:15]:
    print(c, p)