"""Safe arithmetic evaluator for the Python Calculator.

The GUI never uses ``eval``. Expressions are tokenised and parsed with a
small recursive-descent parser that only understands numbers and the
operators a calculator needs:

    +  -  *  /  ^  % (percent)  ( )  and unary minus

Anything else raises :class:`CalculatorError` with a message that is safe
to show to the user.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass


class CalculatorError(ValueError):
    """Raised when an expression cannot be calculated."""


_TOKEN_RE = re.compile(
    r"""
    \s*(?:
        (?P<number>\d+(?:\.\d*)?|\.\d+)
      | (?P<op>[+\-*/^%()])
    )
    """,
    re.VERBOSE,
)


@dataclass(frozen=True)
class _Token:
    kind: str  # "number" or the operator itself
    value: float | None = None


def _tokenise(expression: str) -> list[_Token]:
    tokens: list[_Token] = []
    pos = 0
    text = expression.replace("×", "*").replace("÷", "/").replace("−", "-")
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        match = _TOKEN_RE.match(text, pos)
        if not match:
            raise CalculatorError(f"Invalid character: {text[pos]!r}")
        pos = match.end()
        if match.group("number") is not None:
            tokens.append(_Token("number", float(match.group("number"))))
        else:
            tokens.append(_Token(match.group("op")))
    if not tokens:
        raise CalculatorError("Nothing to calculate")
    return tokens


class _Parser:
    """Grammar (lowest to highest precedence):

    expression := term (('+' | '-') term)*
    term       := factor (('*' | '/') factor)*
    factor     := ('-' | '+') factor | power
    power      := postfix ('^' factor)?          # right-associative
    postfix    := primary ('%')*                # percent: 50% -> 0.5
    primary    := number | '(' expression ')'
    """

    def __init__(self, tokens: list[_Token]) -> None:
        self._tokens = tokens
        self._index = 0

    def parse(self) -> float:
        value = self._expression()
        if self._index != len(self._tokens):
            raise CalculatorError("Invalid expression")
        return value

    def _peek(self) -> str | None:
        if self._index < len(self._tokens):
            return self._tokens[self._index].kind
        return None

    def _take(self, kind: str | None = None) -> _Token:
        token = self._tokens[self._index]
        if kind is not None and token.kind != kind:
            raise CalculatorError("Invalid expression")
        self._index += 1
        return token

    def _expression(self) -> float:
        value = self._term()
        while self._peek() in ("+", "-"):
            op = self._take().kind
            right = self._term()
            value = value + right if op == "+" else value - right
        return value

    def _term(self) -> float:
        value = self._factor()
        while self._peek() in ("*", "/"):
            op = self._take().kind
            right = self._factor()
            if op == "*":
                value *= right
            else:
                if right == 0:
                    raise CalculatorError("Cannot divide by zero")
                value /= right
        return value

    def _factor(self) -> float:
        if self._peek() == "-":
            self._take("-")
            return -self._factor()
        if self._peek() == "+":
            self._take("+")
            return self._factor()
        return self._power()

    def _power(self) -> float:
        base = self._postfix()
        if self._peek() == "^":
            self._take("^")
            exponent = self._factor()
            try:
                return math.pow(base, exponent)
            except (OverflowError, ValueError):
                raise CalculatorError("Result is too large") from None
        return base

    def _postfix(self) -> float:
        value = self._primary()
        while self._peek() == "%":
            self._take("%")
            value /= 100
        return value

    def _primary(self) -> float:
        kind = self._peek()
        if kind == "number":
            token = self._take("number")
            assert token.value is not None
            return token.value
        if kind == "(":
            self._take("(")
            value = self._expression()
            if self._peek() != ")":
                raise CalculatorError("Missing closing bracket")
            self._take(")")
            return value
        raise CalculatorError("Invalid expression")


def evaluate(expression: str) -> float:
    """Evaluate a calculator expression and return the numeric result."""
    result = _Parser(_tokenise(expression)).parse()
    if math.isnan(result) or math.isinf(result):
        raise CalculatorError("Result is too large")
    return result


def format_result(value: float) -> str:
    """Format a result the way a calculator display should show it.

    Whole numbers show without a decimal point, long decimals are trimmed
    to 10 significant decimal places, and float noise such as
    0.30000000000000004 is cleaned up to 0.3.
    """
    if value == 0:
        return "0"
    rounded = round(value, 10)
    if rounded == int(rounded) and abs(rounded) < 1e15:
        return str(int(rounded))
    text = f"{rounded:.10f}".rstrip("0").rstrip(".")
    return text if text not in ("-0", "") else "0"
