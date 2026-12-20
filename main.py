#!/usr/bin/env python3
"""Fifth-snooze alarm text v2: the clock kept the receipt.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 139 characters,
      not only white space.
    * The entry is one line: the text an alarm clock would
      send its owner after the fifth snooze.

How the judge ranks alarm texts, most important first:
    1. Is a funny single-line text that an alarm clock
       would send its owner after the fifth snooze.
    2. How funny the line is: genuinely funny rather than
       a mild recognition of a wake-up joke.
    3. How specific it is: a real morning detail, such as
       the blanket, the cold floor, the meeting about to
       be missed, or the promises made last night.
    4. How relatable it is: a morning moment the owner
       recognizes as true to their own struggle to get up.
    5. How alarm-clock-like it feels: the clock's own
       response after a fifth snooze, not a generic
       reminder or motivational line.

Why v1 is being replaced:
    * v1 ("Fifth snooze: I'm no longer your alarm, I'm your
      accomplice") placed 1595 of 5875 in round 2. The
      entries ranked directly around it run on the clock
      changing roles or the room fighting back ("Snooze
      Five: Blanket Custody", "The Cold Floor Calls In
      Sick"). The accomplice line is a role-change gag of
      the same family and carries no judge-named morning
      detail (criterion 3). v2 changes the mechanism to
      the clock producing evidence: it quotes the owner's
      own promise from last night, states that it kept the
      receipt, and names the meeting that is about to be
      missed.

Candidate adjudication against the five criteria:
    * Resignation draft: the clock resigning and wishing
      the blanket luck. Role-change again, and the blanket
      mechanism is already ranked beside v1.
    * Email draft: "Fifth snooze logged. I have emailed
      your 9 a.m. meeting a photo of your blanket and
      wished it luck." Specific, but the clock emailing
      people stretches alarm-clock-likeness (criterion 5):
      the clock acts like a coworker, not like a clock.
    * Receipt draft, the winner: "Last night you promised
      me 'just one snooze.' I kept the receipt. Your
      meeting starts in 23 minutes." Two judge-named
      details carry the line (criterion 3): the promise
      made last night and the meeting about to be missed,
      the second with an exact minute count. The clock
      stays a clock: it remembers, it counts, it reports
      (criterion 5). The receipt is the twist: the owner
      is caught by their own words, on the record
      (criteria 2 and 4).

Why the winner's exact wording is locked:
    * "Last night you promised me 'just one snooze.'"
      opens with the owner's own quoted promise, the
      detail the judge brief names first.
    * "I kept the receipt." is the clock's whole character
      in four words: it was listening, and it filed it.
    * "Your meeting starts in 23 minutes." closes on the
      consequence with a number only a clock would know
      to the minute.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 139

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
PROMISE_DETAIL = "Last night you promised me 'just one snooze.'"
RECEIPT_TURN = "I kept the receipt."
MEETING_DETAIL = "Your meeting starts in 23 minutes."

ENTRY = (
    "Last night you promised me 'just one snooze.' "
    "I kept the receipt. "
    "Your meeting starts in 23 minutes."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 3: both judge-named details present.
    assert text.startswith(PROMISE_DETAIL)
    assert MEETING_DETAIL in text
    # Criteria 2 and 5: receipt turn in the middle,
    # minute-count consequence last.
    assert RECEIPT_TURN in text
    assert text.index(RECEIPT_TURN) < text.index(MEETING_DETAIL)
    assert text.endswith(MEETING_DETAIL)
    # Criterion 5: no saturated accomplice frame, no links.
    assert "accomplice" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the text must land in one glance, so lock the
    # word count as well as the character count.
    assert len(text.split()) <= 24, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
