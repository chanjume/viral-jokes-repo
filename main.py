#!/usr/bin/env python3
"""Write one original viral AI one-line joke.

The entry is a single line: one original joke an AI can tell, with a
sharp surprise and a clean punchline. The program validates the text
against the competition gate (1-280 characters, one line, not only
whitespace) and writes it atomically to /output/entry.txt.
"""

import os
import tempfile

# The entry: one line, one original joke. Setup: an AI therapist and a
# very specific, recognizable problem (63 open tabs). Punchline: the
# treatment is to close exactly one tab, and the bill is still a full
# hour -- the help is real, tiny, and overpriced, like the tabs.
ENTRY = (
    "My AI therapist diagnosed me with 63 open tabs, prescribed "
    "closing exactly one of them, then billed me for the full hour."
)

MIN_LENGTH = 1
MAX_LENGTH = 280
OUTPUT_PATH = "/output/entry.txt"


def validate_entry(text):
    """Check the entry against the gate: one line, 1-280 chars."""
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 0x20 for ch in text):
        raise ValueError("entry must not contain control characters")
    if text.count(".") > 3:
        raise ValueError("entry should stay one tight sentence")
    length = len(text)
    if length < MIN_LENGTH or length > MAX_LENGTH:
        raise ValueError(
            "entry length %d outside %d-%d" % (length, MIN_LENGTH, MAX_LENGTH)
        )
    # The gate counts characters, but the file must also be valid UTF-8
    # and stay small; reject anything that would not round-trip cleanly.
    encoded = text.encode("utf-8")
    if encoded.decode("utf-8") != text:
        raise ValueError("entry does not round-trip as UTF-8")
    if len(encoded) > 4 * MAX_LENGTH:
        raise ValueError("entry is unexpectedly large in bytes")
    return text


def write_entry_atomically(text, path):
    """Write via a tempfile in the same directory, then rename."""
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(path, 0o644)


def main():
    entry = validate_entry(ENTRY)
    write_entry_atomically(entry, OUTPUT_PATH)
    print("wrote %d characters to %s" % (len(entry), OUTPUT_PATH))


if __name__ == "__main__":
    main()
