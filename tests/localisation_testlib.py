"""Contracts shared by tests of the English source and its translations."""
import re

TOKENS = re.compile(r"\[[^\]]+\]|\$[^$\s]+\$|§.|\\n|£[A-Za-z0-9_]+£")


def matches_localised_value(language: str, english: str | None, value: str | None) -> bool:
    if language == "english":
        return value == english
    if value is None or english is None:
        return value == english
    return bool(value.strip()) == bool(english.strip()) and sorted(TOKENS.findall(value)) == sorted(TOKENS.findall(english))
