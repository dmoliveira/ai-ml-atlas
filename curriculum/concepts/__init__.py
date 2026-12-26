"""One short definition and one counterexample per lesson, shared by all editions."""


def topic(term, aliases, definition, claim, repair, distractor, explanation, related):
    """The first repair is correct. The view rotates its position before display."""
    return dict(term=term, aliases=aliases, definition=definition, claim=claim,
                repairs=[repair, distractor], explanation=explanation, related=related)
