from dataclasses import dataclass


@dataclass
class BuildFlowError(Exception):
    category: str
    message: str
    line: int
    column: int

    def __str__(self) -> str:
        return f"{self.category} error at {self.line}:{self.column}: {self.message}"


def format_diagnostic(error: BuildFlowError, filename: str, source: str) -> str:
    lines = source.splitlines()
    source_line = lines[error.line - 1] if 1 <= error.line <= len(lines) else ""
    caret_len = max(1, min(8, len(source_line) - error.column + 1))
    caret = " " * max(0, error.column - 1) + "^" * caret_len
    return (
        f"{filename}:{error.line}:{error.column}: "
        f"{error.category} error: {error.message}\n"
        f"{source_line}\n{caret}"
    )
