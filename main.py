#!/usr/bin/env python3
"""Snooze-text entry: the clock resigns as alarm, stays as accomplice.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 139 characters,
      not only white space.
    * The entry is one line: the text an alarm clock sends
      its owner after the fifth snooze.

How the judge ranks snooze texts, most important first:
    1. A funny single-line text an alarm clock would send
       after the fifth snooze; off-subject loses outright.
    2. Genuinely funny, not merely a mild recognition of
       a wake-up joke.
    3. Specific: a real morning detail — the blanket,
       the cold floor, the meeting about to be missed,
       the promises made last night.
    4. Relatable: a morning moment the owner recognises
       as true to their own struggle to get up.
    5. Alarm-clock-like: the clock's own response after
       a fifth snooze, not a generic reminder.

Candidate adjudication against those five criteria:
    * Inventory draft: "Fifth snooze. Last night you
      promised me 6:30 and a run. The blanket is warm,
      the floor is cold, and your 9:00 meeting just got
      closer." Every named detail is present (criterion
      3), but it reads as a checklist of details rather
      than one joke (criterion 2), and the clock sounds
      like a narrator, not a participant (criterion 5).
    * Negotiation draft: "You set me for 6:30, promised
      yourself a run, and have now negotiated five
      times with a blanket. The floor is cold. The
      meeting isn't." The blanket negotiation is funny
      and the cold-meeting turn is neat, yet the clock
      stays a commentator on the owner's failure, which
      is the generic wake-up posture criterion 5 warns
      against.
    * Accomplice draft, the winner: after five snoozes
      the clock stops claiming to be an alarm and admits
      it has become the owner's accomplice. The role
      change is the clock's own response to the fifth
      snooze (criterion 5), the blanket-versus-floor
      standoff is the recognisable morning moment
      (criteria 3 and 4), and the closing line — the
      9:00 meeting has questions — makes the meeting an
      investigator the two of them now face together,
      which is the turn criterion 2 rewards.

Why the winner's exact wording is locked:
    * "Fifth snooze:" stamps the exact moment the brief
      asks for, in the clock's own log voice.
    * "I'm no longer your alarm, I'm your accomplice"
      is a resignation and a promotion in one clause.
    * "The blanket wins, the floor is cold" keeps the
      two physical facts every snoozer is weighing.
    * "your 9:00 meeting has questions" ends on the
      consequence, with the clock and owner jointly
      implicated.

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
SNOOZE_OPENING = "Fifth snooze:"
ACCOMPLICE_TURN = "I'm no longer your alarm, I'm your accomplice"
BLANKET_DETAIL = "The blanket wins, the floor is cold"
PUNCHLINE_ENDING = "your 9:00 meeting has questions."

ENTRY = (
    "Fifth snooze: I'm no longer your alarm, I'm your accomplice. "
    "The blanket wins, the floor is cold, "
    "and your 9:00 meeting has questions."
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
    # Criteria 1 and 5: stamped at the fifth snooze, in
    # the clock's own voice, role changed.
    assert text.startswith(SNOOZE_OPENING)
    assert ACCOMPLICE_TURN in text
    # Criteria 3 and 4: blanket, cold floor, the meeting.
    assert BLANKET_DETAIL in text
    assert text.endswith(PUNCHLINE_ENDING)
    assert text.index(ACCOMPLICE_TURN) < text.index(BLANKET_DETAIL)
    assert text.index(BLANKET_DETAIL) < text.index(PUNCHLINE_ENDING)
    # Criterion 2: the accomplice turn is stated, not
    # implied; no motivational filler.
    assert "accomplice" in text
    assert "you can do it" not in text.lower()
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the clock must never order the owner up — an
    # accomplice does not give wake-up commands — and the
    # 9:00 meeting must stay the only clock time named,
    # so the consequence stays singular.
    assert "wake up" not in text.lower()
    assert "get up" not in text.lower()
    assert text.count("9:00") == 1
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
