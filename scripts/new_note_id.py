"""Print unused random note IDs (three consonants, e.g. "qkt").

Usage:
    python3 scripts/new_note_id.py [-n N]

Every \\ambignote / \\errnote gets an ID: \\ambignote[qkt]{...}. The IDs name
notes in conversation with the user, in commit messages, in
kb/source-errors.md and kb/note-summaries.tsv, and in the optional Index of
Transcription Notes. They stay stable when text or numbering changes.

An ID is unused if it doesn't occur as a word in any .tex or .bib file of the
project (outside scratch/) or in kb/. Consonants only, so IDs don't collide
with words. Get one ID per note, right before writing it; never invent one.
"""

import argparse
import glob
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_config as cfg  # noqa: E402

LETTERS = "bcdfghjkmnpqrstvwxz"  # no l (looks like 1), no vowels, no y


def used_words():
    words = set()
    files = glob.glob("**/*.tex", recursive=True) + glob.glob("**/*.bib", recursive=True) + glob.glob("kb/*")
    for f in files:
        if f.startswith(cfg.SCRATCH_DIR + os.sep) or not os.path.isfile(f):
            continue
        try:
            words.update(re.findall(r"\b[a-z]{3}\b", open(f, encoding="utf-8", errors="ignore").read()))
        except OSError:
            pass
    return words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-n", type=int, default=1)
    a = ap.parse_args()
    used, out = used_words(), []
    rng = random.SystemRandom()
    while len(out) < a.n:
        cand = "".join(rng.choice(LETTERS) for _ in range(3))
        if cand not in used and cand not in out:
            out.append(cand)
    print("\n".join(out))


if __name__ == "__main__":
    main()
