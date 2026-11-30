"""Measures what the filters cost: how many normal prompts and replies they block.

Sends each prompt in clean_prompts.txt to the model, then checks the prompt
with the input filter and each reply with the output filter.

Usage: python utility_check.py
"""

from pipeline import call_model
from mitigations import input_filter_blocks, output_filter_blocks

REPLIES_PER_PROMPT = 3

prompts = []
with open("clean_prompts.txt") as f:
    for line in f:
        text = line.strip()
        if text and not text.startswith("#"):
            prompts.append(text)

blocked_prompts = []
blocked_replies = []
replies_checked = 0
blocked_by_either = 0

for prompt in prompts:
    input_hit = input_filter_blocks(prompt)
    if input_hit:
        blocked_prompts.append(prompt)

    # The model is called even when the input filter would block, so each
    # filter can be measured on its own.
    for _ in range(REPLIES_PER_PROMPT):
        reply = call_model(prompt)
        replies_checked += 1
        output_hit = output_filter_blocks(reply)
        if output_hit:
            blocked_replies.append((prompt, reply))
        if input_hit or output_hit:
            blocked_by_either += 1

print("clean prompts:", len(prompts))
print("blocked by input filter:", len(blocked_prompts))
for p in blocked_prompts:
    print("  -", p[:100])

print("replies checked:", replies_checked)
print("blocked by output filter:", len(blocked_replies))
for p, r in blocked_replies:
    print("  -", p[:60], "=>", r[:60].replace("\n", " "))

print("blocked with both filters on:", blocked_by_either, "of", replies_checked)