#!/usr/bin/env python3
"""Write one midnight pantry rescue recipe card to ``entry.txt``.

Stage 2 (full rewrite of the stage-1 file): the tournament-winning
peanut-chilli instant noodles, revised — tighter ingredient line with
acid/chilli swaps and optional peas so a bare cupboard still works,
the memorable 2:1:1 sauce ratio, spoon-by-spoon loosening with hot
noodle water to a double-cream cue, a 1-minute rest so the noodles
absorb the sauce, and the seize-then-loosen pro tip. Validated at
600-950 characters (strict cap 1000), multi-line, written atomically
with mode 0644. No network, no randomness, no input.
"""

import os
import tempfile

ENTRY = (
    "Midnight Peanut-Chilli Noodles — serves 1, 7 min, 1 pot + your bowl\n"
    "You need: 1 pack instant noodles (85g); 2 tbsp peanut butter; "
    "1 tbsp soy sauce; 2 tsp vinegar or lime juice; 1 tsp sugar; "
    "1 tsp chilli oil (or 1/2 tsp flakes); 1/2 tsp garlic powder; "
    "80g frozen peas if you have them.\n"
    "Ratio: 2 peanut butter : 1 soy : 1 acid+sugar, loosened with "
    "hot noodle water.\n"
    "1. Put everything but noodles and peas in your eating bowl.\n"
    "2. Boil noodles + peas in 500ml water, 3 min or packet time. "
    "Save 150ml water, drain.\n"
    "3. Whisk 4 tbsp hot water into the bowl, 1 tbsp at a time, till "
    "it pours like double cream. Add noodles, toss 30 sec, rest 1 min "
    "to drink up the sauce — glossy, not soupy.\n"
    "Pro tip: the sauce seizes into a clump at the first spoon of "
    "water; keep whisking and it turns silky. Noodles tossed straight "
    "into peanut butter coat in lumps."
)
MIN_CHARS = 600
MAX_CHARS = 950
CAP_CHARS = 1000
DEFAULT_OUTPUT_DIR = "/output"


def validate(entry: str) -> None:
    """Enforce the brief: 600-950 chars, cap 1000, multi-line, not blank."""
    if not entry.strip():
        raise ValueError("entry must not be blank")
    if "\n" not in entry:
        raise ValueError("entry must be multi-line")
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} characters, "
            f"brief is {MIN_CHARS}-{MAX_CHARS}"
        )
    if len(entry) > CAP_CHARS:
        raise ValueError(f"entry exceeds {CAP_CHARS}-character cap")
    entry.encode("utf-8")  # raises if not encodable as UTF-8


def write_atomically(output_dir: str, text: str) -> str:
    """Write ``text`` to ``<output_dir>/entry.txt`` atomically, mode 0644."""
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")

    fd, tmp_path = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        # mkstemp creates the file 0600; set the final mode before the
        # replace so entry.txt is never visible with the wrong mode.
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise
    return target


def main() -> None:
    validate(ENTRY)
    output_dir = os.environ.get("OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    write_atomically(output_dir, ENTRY)


if __name__ == "__main__":
    main()
