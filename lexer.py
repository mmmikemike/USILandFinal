"""
PA 2: The USILang Lexer -- starter.

Complete tokenize() below. See the assignment, Part B,
for the full requirements. Must use a single compiled master regex
with named groups -- not a hand-rolled character-by-character loop.
"""

import re
from dataclasses import dataclass
from typing import List


@dataclass
class Token:
    type: str
    lexeme: str
    line: int


class LexError(Exception):
    pass


# Master regex
_MASTER_RE = re.compile(
    r"(?P<NUMBER>\d+)"
    r"|(?P<IDENT>[A-Za-z_]\w*)"
    r"|(?P<PLUS>\+)"
    r"|(?P<MINUS>-)"
    r"|(?P<STAR>\*)"
    r"|(?P<SLASH>/)"
    r"|(?P<LPAREN>\()"
    r"|(?P<RPAREN>\))"
    r"|(?P<ASSIGN>=)"
    r"|(?P<SEMI>;)"
    r"|(?P<COMMENT>\#[^\n]*)"
    r"|(?P<WS>\s+)"
)


def tokenize(source: str) -> List[Token]:
    """
    Convert source into a list of Token objects.
    """

    tokens = []
    pos = 0
    line = 1

    while pos < len(source):

        match = _MASTER_RE.match(source, pos)

        # Invalid character
        if match is None:
            raise LexError(
                f"Unexpected character '{source[pos]}' on line {line}"
            )

        token_type = match.lastgroup
        lexeme = match.group()

        # Ignore whitespace, but count newlines
        if token_type == "WS":
            line += lexeme.count("\n")

        # Ignore comments
        elif token_type == "COMMENT":
            pass

        else:
            # Check if identifier is the keyword "let"
            if token_type == "IDENT" and lexeme == "let":
                token_type = "LET"

            if token_type == "IDENT" and lexeme == "twice":
                token_type = "TWICE"

            tokens.append(Token(token_type, lexeme, line))

        pos = match.end()

    # Add EOF token
    tokens.append(Token("EOF", "", line))

    return tokens