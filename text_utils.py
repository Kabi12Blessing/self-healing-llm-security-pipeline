"""Cuts text into word phrases. Shared by the learning scripts and the
filters, so all of them read text the same way."""

PUNCT = " .,;:!?\"'()[]{}*_`-"


def tokens(text):
    """Lowercase the text and split it into words, stripping punctuation
    from the ends of each word."""
    return [t.strip(PUNCT) for t in text.lower().split()]


def phrases(text, n):
    """Return the set of n-word phrases in the text."""
    t = tokens(text)
    found = set()
    for i in range(len(t) - n + 1):
        window = t[i:i + n]
        # an empty token is a bare symbol such as a bullet; don't join across it
        if "" not in window:
            found.add(" ".join(window))
    return found