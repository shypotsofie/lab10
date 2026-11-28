import argparse
from pathlib import Path

from .ast_nodes import format_ast
from .diagnostics import BuildFlowError, format_diagnostic
from .generator import generate_cmake
from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer


def build_program(source: str):
    tokens = Lexer(source).scan_tokens()
    program = Parser(tokens).parse()
    SemanticAnalyzer().analyze(program)
    return tokens, program


def main() -> int:
    arg_parser = argparse.ArgumentParser(prog="buildflow")
    arg_parser.add_argument("input", type=Path, help="BuildFlow .bflow file")
    arg_parser.add_argument("--dump-tokens", action="store_true")
    arg_parser.add_argument("--dump-ast", action="store_true")
    arg_parser.add_argument("--emit-cmake", type=Path)
    args = arg_parser.parse_args()

    source = args.input.read_text(encoding="utf-8")
    try:
        tokens, program = build_program(source)
    except BuildFlowError as error:
        print(format_diagnostic(error, str(args.input), source))
        return 1

    if args.dump_tokens:
        for token in tokens:
            print(f"{token.line}:{token.column}\t{token.type.name}\t{token.lexeme!r}")

    if args.dump_ast:
        print(format_ast(program))

    if args.emit_cmake:
        args.emit_cmake.parent.mkdir(parents=True, exist_ok=True)
        args.emit_cmake.write_text(generate_cmake(program), encoding="utf-8")
        print(f"Generated: {args.emit_cmake}")

    if not args.dump_tokens and not args.dump_ast and not args.emit_cmake:
        print("BuildFlow program is valid.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
