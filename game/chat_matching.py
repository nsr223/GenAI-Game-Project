"""Recognize whereabouts requests from player text and diagnose missed fixed statements."""

import re

from .content import normalize_words

# Match the person being addressed and a request about their activity or location.
_MOVEMENT = re.compile(
    r"\b(?:where (?:exactly )?(?:were you|did you (?:go|stay|sleep|head|spend)|could i have found you)"
    r"|what (?:exactly )?(?:were you doing|did you do|did you get up to)"
    r"|(?:walk|talk|take) me through (?:what you did|your (?:movements|evening|night))"
    r"|(?:describe|account for|recap|tell me about) (?:what you did|your (?:movements|whereabouts|evening|night))"
    r"|when did you (?:go to (?:bed|sleep)|turn in)|did you leave your (?:room|bunk))\b"
)
_NIGHT = re.compile(
    r"\b(?:last (?:night|evening)|yesterday evening|after (?:dinner|the meal)|before bed"
    r"|that (?:night|evening)|overnight|when everyone went to bed|(?:your|the) (?:evening|night)"
    r"|(?:at|around|about|between|after|before) (?:half past |quarter (?:past|to) )?"
    r"(?:nine|ten|eleven|midnight|(?:9|10|11) (?:[0-5]\d|p ?m)|2[1-3](?:[0-5]\d| [0-5]\d)?))\b"
)
_EXPLICIT = re.compile(r"\b(?:your (?:alibi|whereabouts)|(?:an|any) alibi|when did you go to bed|did you leave your room)\b")
_NEGATED = re.compile(r"\b(?:don t|do not|never) (?:tell|ask|say|describe)\b")
_ACCESS_REQUEST = re.compile(
    r"\b(?:(?:can|could|may|might|would|will) (?:i|we|you)|please|let me|i need|we need"
    r"|i d like|i want|permission to|request access)\b"
    r"|^(?:show|share|let|give|allow|authorize|grant|preserve|secure)\b"
)


def asks_whereabouts(message: str) -> bool:
    for sentence in re.split(r"[.!?;]+", message):
        words = normalize_words(sentence)
        if not _NEGATED.search(words) and (_EXPLICIT.search(words) or (
                _MOVEMENT.search(words) and _NIGHT.search(words))):
            return True
    return False


def requests_access(message: str) -> bool:
    """Keep mentions that reveal a topic separate from requests that resolve it."""
    words = normalize_words(message)
    return bool(_ACCESS_REQUEST.search(words)) and not _NEGATED.search(words)


def includes_statement_markers(reply: str, markers: tuple[str, ...]) -> bool:
    """Use curated distinctive fragments only. This is a logging signal, never proof."""
    words = f" {normalize_words(reply)} "
    return bool(markers) and all(f" {normalize_words(marker)} " in words for marker in markers)
