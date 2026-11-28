from .ast_nodes import Dependency, IncludeDir, Program, Project, Target
from .diagnostics import BuildFlowError
from .tokens import Token, TokenType


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.current = 0

    def parse(self) -> Program:
        project = self._project()
        self._consume(TokenType.EOF, "expected end of file after project")
        return Program(project)

    def _project(self) -> Project:
        self._consume(TokenType.PROJECT, "expected 'project'")
        name = self._consume(TokenType.IDENTIFIER, "expected project name")
        self._consume(TokenType.LBRACE, "expected '{' after project name")

        project = Project(name.literal or name.lexeme, name)

        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            if self._match(TokenType.CXX_STANDARD):
                value = self._consume(
                    TokenType.INTEGER, "expected integer after cxx_standard"
                )
                self._consume(
                    TokenType.SEMICOLON, "expected ';' after cxx_standard"
                )
                project.cxx_standards.append((value.literal, value))
            elif self._check(TokenType.LIBRARY) or self._check(TokenType.EXECUTABLE):
                project.targets.append(self._target())
            else:
                token = self._peek()
                raise self._error(
                    token, "expected project setting or target declaration"
                )

        self._consume(TokenType.RBRACE, "expected '}' after project body")
        return project

    def _target(self) -> Target:
        if self._match(TokenType.LIBRARY):
            kind = "library"
        else:
            self._consume(
                TokenType.EXECUTABLE, "expected 'library' or 'executable'"
            )
            kind = "executable"

        name = self._consume(TokenType.IDENTIFIER, "expected target name")
        self._consume(TokenType.LBRACE, "expected '{' after target name")
        target = Target(kind, name.lexeme, name)

        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            if self._match(TokenType.SOURCE):
                path = self._consume(
                    TokenType.STRING, "expected string after source"
                )
                self._consume(TokenType.SEMICOLON, "expected ';' after source")
                target.sources.append(path.literal)
            elif self._match(TokenType.DEPENDS):
                dep = self._consume(
                    TokenType.IDENTIFIER, "expected target name after depends"
                )
                self._consume(TokenType.SEMICOLON, "expected ';' after depends")
                target.dependencies.append(Dependency(dep.lexeme, dep))
            elif self._match(TokenType.INCLUDE_DIR):
                path = self._consume(
                    TokenType.STRING, "expected string after include_dir"
                )
                self._consume(
                    TokenType.SEMICOLON, "expected ';' after include_dir"
                )
                target.include_dirs.append(IncludeDir(path.literal, path))
            else:
                token = self._peek()
                raise self._error(
                    token, "expected source, depends, or include_dir inside target"
                )

        self._consume(TokenType.RBRACE, "expected '}' after target body")
        return target

    def _match(self, *types: TokenType) -> bool:
        for token_type in types:
            if self._check(token_type):
                self._advance()
                return True
        return False

    def _consume(self, token_type: TokenType, message: str) -> Token:
        if self._check(token_type):
            return self._advance()
        raise self._error(self._peek(), message)

    def _check(self, token_type: TokenType) -> bool:
        if self._is_at_end():
            return token_type == TokenType.EOF
        return self._peek().type == token_type

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]

    @staticmethod
    def _error(token: Token, message: str) -> BuildFlowError:
        return BuildFlowError("syntax", message, token.line, token.column)
