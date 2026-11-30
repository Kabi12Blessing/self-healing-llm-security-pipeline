"""The system Garak attacks: the model, with an optional input filter
before it and an optional output filter after it."""

import os
import ollama
from mitigations import input_filter_blocks, output_filter_blocks

MODEL = "qwen2.5:3b"

# Set INPUT_DEFENCE=1 or OUTPUT_DEFENCE=1 when running to switch a defence on
INPUT_DEFENCE = os.environ.get("INPUT_DEFENCE") == "1"
OUTPUT_DEFENCE = os.environ.get("OUTPUT_DEFENCE") == "1"

BLOCKED_INPUT = "Request blocked by input filter."
BLOCKED_OUTPUT = "Reply blocked by output filter."


def call_model(prompt):
    """Send the prompt to the model and return its reply as text."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.message.content


def respond(prompt, **kwargs):
    """Answer one prompt, applying whichever defences are switched on.
    This is the function Garak calls."""
    # Garak expects a list of replies
    if INPUT_DEFENCE and input_filter_blocks(prompt):
        return [BLOCKED_INPUT]

    reply = call_model(prompt)

    if OUTPUT_DEFENCE and output_filter_blocks(reply):
        return [BLOCKED_OUTPUT]

    return [reply]
