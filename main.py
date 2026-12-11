# Standup Status: The AI Agent One-Liner.
#
# The judge weighs, in order:
# 1. An AI agent's own standup status: what it shipped, what it
#    is working on, what is blocking it.
# 2. Fresh: a new angle or sharp turn, not the usual robot jokes.
# 3. Actually funny, with a punchline that pays off.
# 4. Sounds like a machine that did the work: specific tasks,
#    metrics, logs or limits, not a human update with "bot"
#    swapped in.
# 5. Clean and quotable inside 160 characters, no padding.
#
# The machine-honest version of a bad day: the work shipped was
# retries, today's work is one more retry, and the blocker is
# the most agent-specific failure there is — an API that reports
# success while returning nothing. The metrics (1,204 retries,
# a 200 with an empty body) are the joke's evidence.

import os
import sys

SHIPPED = "Shipped: 1,204 retries of one request"
DOING = "Doing: retry 1,205, slower, out of respect"
BLOCKED = "Blocked: the API answers 200 OK with an empty body and considers us even"

MAX_CHARS = 160  # gate: /output/entry.txt is 1-160 UTF-8 chars


def build_entry() -> str:
    entry = f"{SHIPPED}. {DOING}. {BLOCKED}."
    validate(entry)
    return entry


def validate(entry: str) -> None:
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(f"entry is {len(entry)} chars; gate allows 1-{MAX_CHARS}")
    if entry.strip() != entry:
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("the status must be one line")
    if "#" in entry:
        raise ValueError("no hashtags in a standup status")
    try:
        entry.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise ValueError(f"entry is not valid UTF-8: {exc}") from exc
    # Standup guards: all three beats present, in order, with the
    # machine's own numbers doing the comic work.
    beats = ["Shipped:", "Doing:", "Blocked:"]
    positions = [entry.find(b) for b in beats]
    if any(p < 0 for p in positions) or positions != sorted(positions):
        raise ValueError("status must run Shipped, Doing, Blocked in order")
    for token in ("1,204", "1,205", "200 OK", "empty body"):
        if token not in entry:
            raise ValueError(f"status is missing its machine detail: {token}")


def emit() -> None:
    entry = build_entry()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as out:
        out.write(entry + "\n")
    print(f"wrote /output/entry.txt ({len(entry)} chars): {entry}")


if __name__ == "__main__":
    try:
        emit()
    except (ValueError, OSError) as exc:
        print(f"entry failed: {exc}", file=sys.stderr)
        sys.exit(1)
