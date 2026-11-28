from .diagnostics import BuildFlowError
from .tokens import KEYWORDS, Token, TokenType


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.start_line = 1
        self.start_column = 1
        self.tokens: list[Token] = []

    def scan_tokens(self) -> list[Token]:
        while not self._is_at_end():
            self.start = self.current
            self.start_line = self.line
            self.start_column = self.column
            self._scan_token()

        self.tokens.append(Token(TokenType.EOF, "", None, self.line, self.column))
        return self.tokens

    def _scan_token(self) -> None:
        c = self._advance()
        if c in " \r\t":
            return
        if c == "\n":
            return
        if c == "{":
            self._add_token(TokenType.LBRACE)
            return
        if c == "}":
            self._add_token(TokenType.RBRACE)
            return
        if c == ";":
            self._add_token(TokenType.SEMICOLON)
            return
        if c == "/" and self._match("/"):
            while self._peek() != "\n" and not self._is_at_end():
                self._advance()
            return
        if c == '"':
            self._string()
            return
        if c.isdigit():
            self._number()
            return
        if c.isalpha() or c == "_":
            self._identifier()
            return

        raise BuildFlowError(
            "lexical",
            f"unexpected character {c!r}",
            self.start_line,
            self.start_column,
        )

    def _identifier(self) -> None:
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        text = self.source[self.start:self.current]
        token_type = KEYWORDS.get(text, TokenType.IDENTIFIER)
        self._add_token(token_type)

    def _number(self) -> None:
        while self._peek().isdigit():
            self._advance()
        text = self.source[self.start:self.current]
        self._add_token(TokenType.INTEGER, int(text))

    def _string(self) -> None:
        while not self._is_at_end() and self._peek() != '"' and self._peek() != "\n":
            self._advance()

        if self._is_at_end() or self._peek() == "\n":
            raise BuildFlowError(
                "lexical",
                "unterminated string literal",
                self.start_line,
                self.start_column,
            )

        self._advance()  # closing quote
        value = self.source[self.start + 1:self.current - 1]
        self._add_token(TokenType.STRING, value)

    def _advance(self) -> str:
        c = self.source[self.current]
        self.current += 1
        if c == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return c

    def _match(self, expected: str) -> bool:
        if self._is_at_end() or self.source[self.current] != expected:
            return False
        self._advance()
        return True

    def _peek(self) -> str:
        if self._is_at_end():
            return "\0"
        return self.source[self.current]

    def _is_at_end(self) -> bool:
        return self.current >= len(self.source)

    def _add_token(self, token_type: TokenType, literal=None) -> None:
        text = self.source[self.start:self.current]
        self.tokens.append(
            Token(token_type, text, literal, self.start_line, self.start_column)
        )
