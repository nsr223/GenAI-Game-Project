"""Recognize requests from player text and diagnose missed fixed statements."""

import re

from .content import normalize_words

# Match the person being addressed and a request about their activity or location.
_MOVEMENT = re.compile(
    r"\b(?:where (?:exactly )?(?:were you|you were|have you been"
    r"|did you (?:go|stay|sleep|head|spend|end up)|you (?:went|stayed|slept|spent)|could i have found you)"
    r"|what (?:exactly )?(?:were you doing|you were doing|did you do|you did|did you get up to|you got up to)"
    r"|(?:walk|talk|take) me through (?:what you did|your (?:movements|evening|night))"
    r"|(?:describe|account for|recap|tell me about) (?:what you did|your (?:movements|whereabouts|evening|night))"
    r"|(?:how did you|how you) spend|(?:give me|tell me) your account of"
    r"|when did you (?:go to (?:bed|sleep)|turn in)"
    r"|(?:were you|did you stay) (?:already )?(?:in bed|asleep|in your (?:room|cabin))"
    r"|did you (?:leave|go back to|return to) (?:your|the) (?:room|cabin|bunk))\b"
)
_NIGHT = re.compile(
    r"\b(?:last (?:night|evening)|yesterday (?:night|evening)|after (?:dinner|supper|the meal)|before bed"
    r"|that (?:night|evening)|overnight|when everyone went to bed|when elena died|(?:your|the) (?:evening|night)"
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
_RECORDS_SUBJECT = re.compile(
    r"\b(?:logs?|records?|record entries|maintenance histor(?:y|ies)|service histor(?:y|ies)|cycle histor(?:y|ies)"
    r"|engineering terminal|(?:apparatus|equipment|machine) (?:data|history)|(?:maintenance|service|cycle) entries)\b"
)
_RECORDS_ACTION = re.compile(
    r"\b(?:look (?:through|at|up|over)|go (?:through|over)|check|review|read|see|consult|access|share|pull up|open|show|get|have)\b"
)
_OTHER_RECORDS = re.compile(r"\b(?:personal|private|medical|financial|weather|bridge|investor) (?:records?|logs?)\b")
_APPARATUS = re.compile(r"\b(?:apparatus|equipment|machine|machinery|service cover|sampling system|cycle|cover)\b")
_MEDICAL_BASIS = re.compile(r"\b(?:olivia|the medic|medical comparison)\b")
_COMPARISON_PURPOSE = re.compile(
    r"\b(?:compar\w*|match|rule out|know what|find out what|check whether|work out what|reconstruct\w*)\b"
)
_NECESSITY = re.compile(r"\b(?:needs?|have to|has to|requires?|necessary)\b")
_FOOTAGE_SUBJECT = re.compile(
    r"\b(?:footage|recordings?|recorded|film(?:ed|ing)?|videos?|clips?|camera files|editing workstation)\b"
)
_FOOTAGE_ACTION = re.compile(
    r"\b(?:access|review|watch|view|look (?:through|at|over)|go (?:through|over)|see|check|inspect|show"
    r"|preserv\w*|save|keep|secur\w*|back up|authoriz\w*|authoris\w*|permission"
    r"|(?:get|have) a copy|make sure .* (?:delet\w*|eras\w*))\b"
)
_FOOTAGE_REQUEST = re.compile(
    r"\b(?:would it be possible|is it possible|(?:would|do) you mind|(?:should|can|could) we get)\b"
    r"|^(?:preserve|save|secure|keep|authorize|authorise|allow|show|let me|give me|ask lucas to)\b"
)
_C2_REFERENCE = re.compile(r"\b(?:c\s*2|c two)\b")
_EARLIER_TRIAL = re.compile(
    r"\b(?:(?:old|earlier|previous) (?:trial|test|incident)|(?:trial|test|incident) (?:from last year|last year|from a year ago)"
    r"|monitoring irregularity|elena s note (?:about|on) (?:the|that) trial)\b"
)
_TRIAL_QUESTION = re.compile(
    r"\b(?:what (?:really |actually )?(?:happened|went wrong|did you do)|what about|how did"
    r"|tell me|explain|walk me through|talk me through|go over|back to|return to|discuss)\b"
)
_FINDINGS_REQUEST = re.compile(
    r"\b(?:what (?:exactly )?(?:did|have|do|can|could) you (?:find|found|see|seen|notice|noticed|learn|learned|know|tell|observe|observed)"
    r"|what (?:does|did) (?:the|your) (?:exam|examination|assessment) (?:find|show|reveal)"
    r"|what (?:were|are) your (?:findings|observations)|what do you make of"
    r"|(?:tell|show|give) me|(?:share|describe|explain|summari[sz]e) (?:your|the|what)"
    r"|(?:have|did) you (?:examined?|look(?:ed)? at|check(?:ed)?|find|found|seen?|notic(?:e|ed))"
    r"|(?:any|what) (?:visible )?(?:injuries|wounds|findings)|(?:any idea|do you know) (?:how|what))\b"
)
_MEDICAL_SUBJECT = re.compile(
    r"\b(?:body|injur(?:y|ies)|wounds?|bruis(?:e|es|ing)|examin(?:e|ed|ing|ation)|medical (?:findings|observations|report)"
    r"|(?:your|the) (?:exam|assessment|findings|observations)|elena s (?:head|body|injur(?:y|ies)|wounds?))\b"
)
_SHORT_FINDINGS_REQUEST = re.compile(
    r"\b(?:what (?:did|have) you (?:find|found|see|seen|notice|noticed|observe|observed|learn|learned)"
    r"|(?:what can you tell me|tell me) about elena|what happened to elena|any (?:findings|observations))"
    r"(?: so far| yet)?$"
)
_RECONSTRUCTION_SOURCE = re.compile(
    r"\b(?:apparatus|equipment|machine|machinery|(?:service )?cover|lid|(?:cycle|event|engineering|maintenance) (?:log|records?)"
    r"|the log|wet lab|scene (?:details|notes|observations)|what happened at 23 10)\b"
)
_RECONSTRUCTION_COMPARISON = re.compile(
    r"\b(?:compar\w*|match\w*|reconcil\w*|line up|fit(?:s|ted)?|consistent with|put (?:it|the evidence) (?:all )?together"
    r"|(?:rule|rules|ruled) out|account for|explain)\b"
)
_RECONSTRUCTION_CAUSE = re.compile(
    r"\b(?:could|can|did|does|would|might|is|was|do you think)\b.*"
    r"\b(?:caus\w*|kill\w*|hit|hurt|injured|strik\w*|struck|done that|responsible|to blame|accident|account for)\b"
)
_COMPARISON_FINDINGS = re.compile(r"\b(?:what you found|her death|an accident)\b")
_CALIBRATION_OBJECT = re.compile(
    r"\b(?:calibration (?:station|bench|object|weight|mass)|reference (?:mass|weight)"
    r"|(?:steel|metal|round|rounded) (?:weight|mass|cylinder|object)|(?:round|rounded) (?:edge|rim)"
    r"|(?:this|that|the) (?:object|weight|mass|cylinder)|heavy (?:object|weight))\b"
)


def _asks_for_comparison(words: str) -> bool:
    return bool(_RECONSTRUCTION_CAUSE.search(words) or (
        _RECONSTRUCTION_COMPARISON.search(words)
        and (_MEDICAL_SUBJECT.search(words) or _COMPARISON_FINDINGS.search(words))
    ))


def asks_for_reconstruction(message: str, *, attached_scene_evidence: bool = False) -> bool:
    """Recognize a comparison with the scene or a question about equipment as the cause."""
    words = normalize_words(message)
    if _NEGATED.search(words):
        return False
    source = _RECONSTRUCTION_SOURCE.search(words) or attached_scene_evidence
    if not source:
        return False
    return _asks_for_comparison(words)


def asks_for_object_comparison(message: str, *, attached_object: bool = False) -> bool:
    """Recognize a requested injury comparison with the calibration object."""
    words = normalize_words(message)
    return bool(not _NEGATED.search(words) and (attached_object or _CALIBRATION_OBJECT.search(words))
                and _asks_for_comparison(words))


def asks_initial_observations(message: str) -> bool:
    """Match natural requests to describe the examination or its findings."""
    for sentence in re.split(r"[.!?;]+", message):
        words = normalize_words(sentence)
        if not _NEGATED.search(words) and (_SHORT_FINDINGS_REQUEST.search(words) or (
                _FINDINGS_REQUEST.search(words) and _MEDICAL_SUBJECT.search(words))):
            return True
    return False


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


def requests_engineering_records(message: str, *, named_records: bool = False) -> bool:
    """Recognize a records request or an explanation of what Olivia needs compared."""
    words = normalize_words(message)
    if _NEGATED.search(words):
        return False
    relevant_records = named_records or (_RECORDS_SUBJECT.search(words) and not _OTHER_RECORDS.search(words))
    if relevant_records and _RECORDS_ACTION.search(words) and (requests_access(message) or _RECORDS_ACTION.match(words)):
        return True
    return bool(_MEDICAL_BASIS.search(words) and _APPARATUS.search(words)
                and _NECESSITY.search(words) and _COMPARISON_PURPOSE.search(words))


def requests_footage_access(message: str) -> bool:
    """Recognize a request to review or preserve footage, beyond mentioning it."""
    words = normalize_words(message)
    return bool(_FOOTAGE_SUBJECT.search(words) and _FOOTAGE_ACTION.search(words) and not _NEGATED.search(words)
                and (requests_access(message) or _FOOTAGE_REQUEST.search(words)))


def asks_about_c2(message: str, *, shown_note: bool) -> bool:
    """Resolve references to the earlier trial once its note has been shown."""
    words = normalize_words(message)
    return bool(not _NEGATED.search(words) and _TRIAL_QUESTION.search(words)
                and (_C2_REFERENCE.search(words) or (shown_note and _EARLIER_TRIAL.search(words))))


def includes_statement_markers(reply: str, markers: tuple[str, ...]) -> bool:
    """Use curated distinctive fragments only. This is a logging signal, never proof."""
    words = f" {normalize_words(reply)} "
    return bool(markers) and all(f" {normalize_words(marker)} " in words for marker in markers)
