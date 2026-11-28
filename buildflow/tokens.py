from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


class TokenType(Enum):
    PROJECT = auto()
    CXX_STANDARD = auto()
    LIBRARY = auto()
    EXECUTABLE = auto()
    SOURCE = auto()
    DEPENDS = auto()
    INCLUDE_DIR = auto()

    IDENTIFIER = auto()
    INTEGER = auto()
    STRING = auto()

    LBRACE = auto()
    RBRACE = auto()
    SEMICOLON = auto()
    EOF = auto()


KEYWORDS = {
    "project": TokenType.PROJECT,
    "cxx_standard": TokenType.CXX_STANDARD,
    "library": TokenType.LIBRARY,
    "executable": TokenType.EXECUTABLE,
    "source": TokenType.SOURCE,
    "depends": TokenType.DEPENDS,
    "include_dir": TokenType.INCLUDE_DIR,
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int
