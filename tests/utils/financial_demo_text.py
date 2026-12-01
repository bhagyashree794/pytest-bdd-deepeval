"""Texts of the Financial Demo chat: customer phrasings, approved reply templates and chat labels.

The texts come from the "FinancialDemoText" sheet of docs/testdata.xlsx. A template placeholder in braces
(for example {amount}) is filled with a known value, or matches any text when no value is given, so the
same template both checks a reply and reads values out of it.
"""
import re
from decimal import Decimal

from tests.utils.testdata import load_table

TEXT_SHEET = "FinancialDemoText"
LIST_SEPARATOR = "|"
_PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")
_ELLIPSIS = "…"


def normalise(text: str) -> str:
    """Single ellipsis character as three dots, no trailing spaces on any line, no outer whitespace."""
    lines = text.replace(_ELLIPSIS, "...").splitlines()
    return "\n".join(line.rstrip() for line in lines).strip()


def money(value: Decimal) -> str:
    """Amount as the bot writes it after the currency sign: two decimals, no thousands separator."""
    return f"{value:.2f}"


class FinancialDemoTexts:
    def __init__(self) -> None:
        self._rows = load_table(TEXT_SHEET, "Key")

    def text(self, key: str) -> str:
        try:
            return self._rows[key]["Text"]
        except KeyError:
            raise LookupError(f"No text '{key}' in sheet '{TEXT_SHEET}'") from None

    def items(self, key: str) -> list[str]:
        return self.text(key).split(LIST_SEPARATOR)

    def pattern(self, key: str, **values: object) -> re.Pattern[str]:
        """The template as a regular expression. Placeholders without a value become named groups."""
        template = normalise(self.text(key))
        parts: list[str] = []
        position = 0
        for match in _PLACEHOLDER.finditer(template):
            parts.append(_literal(template[position:match.start()]))
            name = match.group(1)
            value = values.get(name)
            parts.append(re.escape(str(value)) if value is not None else f"(?P<{name}>.+?)")
            position = match.end()
        parts.append(_literal(template[position:]))
        return re.compile("".join(parts), re.DOTALL)

    def match(self, key: str, reply: str, **values: object) -> re.Match[str] | None:
        return self.pattern(key, **values).fullmatch(normalise(reply))

    def matches_any(self, key: str, replies: list[str], **values: object) -> bool:
        return any(self.match(key, reply, **values) for reply in replies)

    def ui_pattern(self, key: str) -> re.Pattern[str]:
        """A chat label as an exact regular expression ("..." also matches the ellipsis character)."""
        return re.compile(f"^{_literal(self.text(key))}$")


def _literal(text: str) -> str:
    """Escapes literal template text. "..." matches the ellipsis character too, and a space before "(" is optional
    because the approved rules quote the payment type text "(your current balance)" without fixing its spacing."""
    escaped = re.escape(text)
    return escaped.replace(r"\.\.\.", rf"(?:\.\.\.|{_ELLIPSIS})").replace(r"\ \(", r"\ ?\(")
