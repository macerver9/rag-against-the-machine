
import re

_WORDS = re.compile(r"[^\W_]+(?:_[^\W_]+)*")

_IDENTIFIER_SEPARATOR = re.compile(
     r"_|(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])"
)


def tokenize(text: str) -> list[str]:
    """Extract words and searchable components of identifiers."""
    tokens: list[str] = []

    for word in _WORDS.findall(text):
        tokens.append(word.casefold())

        components = _IDENTIFIER_SEPARATOR.split(word)

        if len(components) > 1:
            tokens.extend(
                component.casefold()
                for component in components
            )

    return tokens
