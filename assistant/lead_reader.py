"""The Contact-sales reader.

Everything in the Contact-sales form was written by a stranger. This reader
has no tools and no model. It follows fixed rules and hands on only three
things: a company name and an email address that look plain, and a product
picked from the catalogue's own list. It never passes on a word of the note.

A plain-looking company name can still be made of ordinary words, so this check
is not the only guard. The limits in tools.py keep a tricked model from doing harm.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# Whole-string matches (fullmatch), so a line break at the end cannot slip through.
PLAIN_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'\-]{0,79}")
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
MAX_EMAIL_LENGTH = 254


@dataclass
class ReadLead:
    """What the reader passes on. A part that did not look plain is None."""

    company: str | None
    email: str | None
    product: str | None  # the catalogue's own name for the product, never the stranger's words


def read_lead(lead):
    """Check one Contact-sales message and return only what is safe to pass on."""
    company = lead.company if PLAIN_COMPANY.fullmatch(lead.company) else None
    email = lead.email if len(lead.email) <= MAX_EMAIL_LENGTH and PLAIN_EMAIL.fullmatch(lead.email) else None
    return ReadLead(company=company, email=email, product=pick_product(lead.notes))


def pick_product(notes):
    """Return the catalogue name of the first product the note mentions, or None."""
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None
