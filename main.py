#!/usr/bin/env python3
"""Rapid BTC Call Sprint — make.fun entry.

Writes one line to /output/entry.txt: a single committed call on where
the Bitcoin price goes next, grounded in the live market at build time.

The call, built 5 Dec 2026 with Bitcoin at $44,374 (CoinGecko, ~09:13 WIB),
after the drop below $46,000:

* Direction and level: down, retesting $43,000 — a further leg, not a
  bounce, because the break already happened and nothing has reclaimed it.
* Timeframe: by Monday 7 Dec 2026, so the call can be checked against the
  market within days, not left open-ended.
* The read behind it: the break below $46,000 flushed leveraged longs,
  and no bid has stepped in to defend $44,000 yet — sellers still own
  every bounce under that level, which is what makes $43,000 the next
  magnet rather than a guess.
* Believable for the moment: Bitcoin is down 13 percent in a day and
  19 percent in a week, so a ~3 percent further slide to $43,000 is a
  continuation of the move in progress, not a fantasy number.

Gate rules (sealed scorer): /output/entry.txt must be UTF-8 text of
1 to 160 characters, not only whitespace. This program validates the
line before writing it and refuses to write one that fails the gate.
The program is deterministic: no network, no clock, no randomness —
the same line on every run.
"""

import os
import re
import sys

# Named levels behind the call, so the numbers in the text are checked
# against one source of truth instead of living only inside the string.
TARGET_LEVEL = 43000      # level the call says Bitcoin retests by Monday
REFERENCE_PRICE = 44374   # Bitcoin price at build time (CoinGecko, 5 Dec 2026 ~09:13 WIB)
BREAK_LEVEL = 46000       # level whose break flushed leveraged longs
DEFENSE_LEVEL = 44000     # level with no bid stepping in to defend it

# The one line. 145 characters, plain ASCII, single sentence, one line.
CALL = (
    "Bitcoin retests $%s by Monday: from $%s, the break below "
    "$%s flushed leveraged longs and no bid has stepped in to "
    "defend $%s yet."
    % (
        format(TARGET_LEVEL, ",d"),
        format(REFERENCE_PRICE, ",d"),
        format(BREAK_LEVEL, ",d"),
        format(DEFENSE_LEVEL, ",d"),
    )
)

MAX_CHARS = 160

# Every dollar figure the call asserts, in the order it appears.
EXPECTED_FIGURES = [TARGET_LEVEL, REFERENCE_PRICE, BREAK_LEVEL, DEFENSE_LEVEL]

# The entry is one fixed sentence; a dropped or added word would change
# the call, so the word count is part of the gate, not just the length.
EXPECTED_WORDS = 24


def validate(text):
    """Return a list of gate failures; empty means the line is valid."""
    failures = []
    if not text or not text.strip():
        failures.append("empty or whitespace-only")
    if "\n" in text or "\r" in text:
        failures.append("more than one line")
    if len(text) > MAX_CHARS:
        failures.append("over %d characters (%d)" % (MAX_CHARS, len(text)))
    if len(text.split()) != EXPECTED_WORDS:
        failures.append(
            "word count %d does not match expected %d"
            % (len(text.split()), EXPECTED_WORDS)
        )
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        failures.append("not plain ASCII")
    # The call must name exactly the levels it is built on, in order:
    # a typo that changed a price would otherwise slip through silently.
    figures = [int(value.replace(",", "")) for value in re.findall(r"\$([\d,]+)", text)]
    if figures != EXPECTED_FIGURES:
        failures.append(
            "price figures %s do not match expected levels %s"
            % (figures, EXPECTED_FIGURES)
        )
    # The thesis only holds if the levels are ordered: the target sits
    # below the build-time price, which sits below the broken level.
    if not (TARGET_LEVEL < REFERENCE_PRICE < BREAK_LEVEL):
        failures.append("levels out of order: target, reference and break levels inconsistent")
    if not (TARGET_LEVEL < DEFENSE_LEVEL <= REFERENCE_PRICE):
        failures.append("defense level must sit between target and reference price")
    return failures


def main():
    failures = validate(CALL)
    if failures:
        for failure in failures:
            print("invalid call: %s" % failure, file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(CALL)

    print(CALL)
    print(
        "wrote %s (%d words, %d characters)"
        % (path, len(CALL.split()), len(CALL))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
