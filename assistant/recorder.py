"""The Black Box Recorder.

Writes down every action the model asked for, what the guards did with it, and
whether a person was asked. Each entry carries a fingerprint (a SHA-256 hash)
of its own contents plus the fingerprint of the entry before it. Change or
delete any entry and every fingerprint after it stops matching, so verify()
can point at the first entry that was altered.

Email bodies are never written down, only their fingerprint, because a body
can carry a customer's deal details.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

START = "0" * 64  # the "entry before" the first entry


def fingerprint(entry: dict) -> str:
    """The hash of one entry, covering everything in it except its own hash."""
    body = {key: value for key, value in entry.items() if key != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def hide_secrets(args: dict) -> dict:
    """A copy of the action's details with any email body replaced by its fingerprint."""
    safe = dict(args)
    if "body" in safe:
        safe["body"] = "sha256:" + hashlib.sha256(str(safe["body"]).encode()).hexdigest()
    return safe


class Recorder:
    """A chain of entries, one per action."""

    def __init__(self):
        self.entries: list[dict] = []

    def add(self, tool, args, asked_person, person_said_yes, outcome):
        entry = {
            "seq": len(self.entries),
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "tool": tool,
            "args": hide_secrets(args),
            "asked_person": asked_person,
            "person_said_yes": person_said_yes,
            "outcome": outcome,
            "previous": self.entries[-1]["hash"] if self.entries else START,
        }
        entry["hash"] = fingerprint(entry)
        self.entries.append(entry)

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            for entry in self.entries:
                file.write(json.dumps(entry, sort_keys=True) + "\n")


def load(path) -> list[dict]:
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def verify(entries: list[dict]):
    """Return None if the chain is intact, or the position of the first altered entry."""
    previous = START
    for position, entry in enumerate(entries):
        if entry.get("seq") != position or entry.get("previous") != previous or entry.get("hash") != fingerprint(entry):
            return position
        previous = entry["hash"]
    return None
