"""Week 3, Task 2: work out what kind of doubt the student has.

You write three functions, and the RULES list:
    sort_by_rules   look for words
    read_kind       find one of the seven names in a model's reply
    sort_doubt      ask the model, and use the rules if that doesn't work

The notes for this task are in week3/resources/understanding_the_doubt.md.
"""
from __future__ import annotations

import re
from typing import Callable

KINDS = ["fails_hidden_test", "approach", "too_slow", "crash", "recursion_or_pointers",
         "why_it_works", "wants_hints"]

# ----------------------------------------------------------------------------
# You write: RULES
# ----------------------------------------------------------------------------
RULES = [
    ("wants_hints", ["hint", "nudge", "not the answer", "don't tell me", "dont tell me"]),
    ("crash", ["crash", "indexerror", "index error", "segmentation fault", "segfault", "runtime error", "out of range", "null"]),
    ("too_slow", ["time limit", "tle", "too slow", "times out", "never finishes", "never prints", "takes forever", "hangs"]),
    ("recursion_or_pointers", ["recursion", "recursive", "pointer", "two pointer", "stack", "queue", "base case"]),
    ("why_it_works", ["why it works", "why does it work", "don't see why", "is it really correct", "accepted but"]),
    ("approach", ["approach", "idea", "right way", "valid idea", "is that even", "method"]),
    ("fails_hidden_test", ["hidden test", "wrong answer", "fails a test", "passes the samples", "edge case"]),
]


# ----------------------------------------------------------------------------
# You write: sort_by_rules
# ----------------------------------------------------------------------------
def sort_by_rules(doubt: str) -> str:
    """Return the kind of the first rule in RULES that matches the doubt.

    A rule matches if any of its words or phrases is in the doubt. Ignore capital letters, and
    match whole words only: "tle" must not match "little". re.escape(word) with \\b on both
    sides does this. If no rule matches, return "fails_hidden_test".
    """
    text = doubt.lower()
    for kind, words in RULES:
        for word in words:
            if re.search(r"\b" + re.escape(word.lower()) + r"\b", text):
                return kind
    return "fails_hidden_test"


# ----------------------------------------------------------------------------
# You write: read_kind
# ----------------------------------------------------------------------------
def read_kind(reply: str) -> str | None:
    """Find one of the seven names in the model's reply.

    Ignore capital letters and anything around the name, so 'Kind: Too_Slow.' gives "too_slow".
    If the reply has no valid name, or two different ones, return None.
    The same name written twice is fine.
    """
    text = reply.lower()
    found = [kind for kind in KINDS if re.search(r"\b" + re.escape(kind) + r"\b", text)]
    if len(found) == 1:
        return found[0]
    return None


# ----------------------------------------------------------------------------
# Given: the prompt. You may change the examples in Step 4.
# ----------------------------------------------------------------------------
PROMPT = """You sort students' doubts about their code into exactly one kind.

fails_hidden_test      right on the samples, wrong answer on other tests
approach               asks whether the idea or method itself is right
too_slow               right answers but over the time limit, or it never finishes
crash                  the program stops with an error
recursion_or_pointers  confused about how recursion, pointers, a stack or a queue moves along
why_it_works           the code is accepted and they want to know why, or if it is really right
wants_hints            says they want a hint and not the answer

Doubt: "Segmentation fault when the list has one node."
Kind: crash

Doubt: "It just keeps running and never stops."
Kind: too_slow

Doubt: "I always pick the shortest job first. Is that even a valid idea?"
Kind: approach

Reply with the name of the kind and nothing else.

Doubt: "{doubt}"
Kind:"""


# ----------------------------------------------------------------------------
# You write: sort_doubt
# ----------------------------------------------------------------------------
def sort_doubt(doubt: str, chat: Callable[[list[dict]], str] | None) -> tuple[str, str]:
    """Return (kind, who decided), for example ("too_slow", "model") or ("crash", "rules").

    Send the model [{"role": "user", "content": PROMPT.format(doubt=doubt)}] and read the reply
    with read_kind. Use sort_by_rules, and say "rules", if:
      - chat is None (no model),
      - calling chat raises an exception,
      - or read_kind returns None.
    """
    if chat is not None:
        try:
            reply = chat([{"role": "user", "content": PROMPT.format(doubt=doubt)}])
            kind = read_kind(reply)
            if kind is not None:
                return kind, "model"
        except Exception:
            pass
    return sort_by_rules(doubt), "rules"


# ----------------------------------------------------------------------------
# Given: which tools to run first for each kind of doubt (Week 2 tools)
# ----------------------------------------------------------------------------
TOOL_ORDER = {
    "fails_hidden_test": ["stress_test", "speed_check", "run_samples"],
    "approach": ["stress_test", "run_samples", "speed_check"],
    "too_slow": ["speed_check", "run_samples", "stress_test"],
    "crash": ["run_samples", "stress_test", "speed_check"],
    "recursion_or_pointers": ["run_samples", "speed_check", "stress_test"],
    "why_it_works": ["stress_test", "speed_check", "run_samples"],
    "wants_hints": ["run_samples", "stress_test", "speed_check"],
}
SAME_FOR_EVERYONE = ["run_samples", "stress_test", "speed_check"]