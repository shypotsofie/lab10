import unittest

from buildflow.ast_nodes import format_ast
from buildflow.cli import build_program
from buildflow.diagnostics import BuildFlowError
from buildflow.generator import generate_cmake
from buildflow.lexer import Lexer
from buildflow.tokens import TokenType


VALID = '''
project Demo {
    cxx_standard 20;

    library MathLib {
        source "src/math.cpp";
    }

    executable App {
        source "src/main.cpp";
        depends MathLib;
    }
}
'''

VALID_EXTENSION = '''
project ExtendedDemo {
    cxx_standard 23;

    library MathLib {
        source "src/math.cpp";
        include_dir "include";
    }

    executable App {
        source "src/main.cpp";
        include_dir "app/include";
        depends MathLib;
    }
}
'''


class BuildFlowTests(unittest.TestCase):
    def test_lexer_recognizes_keywords_and_literals(self):
        tokens = Lexer('source "src/main.cpp";').scan_tokens()
        self.assertEqual(tokens[0].type, TokenType.SOURCE)
        self.assertEqual(tokens[1].type, TokenType.STRING)
        self.assertEqual(tokens[1].literal, "src/main.cpp")

    def test_parser_builds_project(self):
        _, program = build_program(VALID)
        self.assertEqual(program.project.name, "Demo")
        self.assertEqual(program.project.cxx_standard, 20)
        self.assertEqual(len(program.project.targets), 2)

    def test_unknown_dependency_is_semantic_error(self):
        source = '''
        project Demo {
            cxx_standard 20;
            executable App {
                source "src/main.cpp";
                depends Missing;
            }
        }
        '''
        with self.assertRaises(BuildFlowError) as context:
            build_program(source)
        self.assertEqual(context.exception.category, "semantic")
        self.assertIn("unknown target", context.exception.message)

    def test_duplicate_target_is_semantic_error(self):
        source = '''
        project Demo {
            cxx_standard 20;
            library Core { source "src/core.cpp"; }
            executable Core { source "src/main.cpp"; }
        }
        '''
        with self.assertRaises(BuildFlowError) as context:
            build_program(source)
        self.assertIn("duplicate target", context.exception.message)

    def test_cycle_is_semantic_error(self):
        source = '''
        project Demo {
            cxx_standard 20;
            library A { source "a.cpp"; depends B; }
            library B { source "b.cpp"; depends A; }
        }
        '''
        with self.assertRaises(BuildFlowError) as context:
            build_program(source)
        self.assertIn("cycle", context.exception.message)

    def test_lexical_error_is_reported(self):
        with self.assertRaises(BuildFlowError) as context:
            Lexer('source "broken;').scan_tokens()
        self.assertEqual(context.exception.category, "lexical")

    def test_generator_produces_cmake(self):
        _, program = build_program(VALID)
        cmake = generate_cmake(program)
        self.assertIn("project(Demo LANGUAGES CXX)", cmake)
        self.assertIn("add_library(MathLib", cmake)
        self.assertIn("add_executable(App", cmake)
        self.assertIn("target_link_libraries(App PRIVATE MathLib)", cmake)

    # --- Student extension tests (include_dir) ---

    def test_include_dir_lexer_parser_ast_and_cmake(self):
        tokens = Lexer('include_dir "include";').scan_tokens()
        self.assertEqual(tokens[0].type, TokenType.INCLUDE_DIR)
        self.assertEqual(tokens[1].type, TokenType.STRING)
        self.assertEqual(tokens[1].literal, "include")

        _, program = build_program(VALID_EXTENSION)
        ast_text = format_ast(program)
        self.assertIn('IncludeDir(path="include")', ast_text)
        self.assertIn('IncludeDir(path="app/include")', ast_text)

        cmake = generate_cmake(program)
        self.assertIn("target_include_directories(MathLib PRIVATE include)", cmake)
        self.assertIn("target_include_directories(App PRIVATE app/include)", cmake)

    def test_empty_include_dir_is_semantic_error(self):
        source = '''
        project Demo {
            cxx_standard 20;
            library MathLib {
                source "src/math.cpp";
                include_dir "";
            }
        }
        '''
        with self.assertRaises(BuildFlowError) as context:
            build_program(source)
        self.assertEqual(context.exception.category, "semantic")
        self.assertIn("include_dir path cannot be empty", context.exception.message)

    def test_duplicate_include_dir_is_semantic_error(self):
        source = '''
        project Demo {
            cxx_standard 20;
            library MathLib {
                source "src/math.cpp";
                include_dir "include";
                include_dir "include";
            }
        }
        '''
        with self.assertRaises(BuildFlowError) as context:
            build_program(source)
        self.assertEqual(context.exception.category, "semantic")
        self.assertIn("duplicate include_dir", context.exception.message)


if __name__ == "__main__":
    unittest.main()
