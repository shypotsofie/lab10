from .ast_nodes import Program, Target
from .diagnostics import BuildFlowError


class SemanticAnalyzer:
    ALLOWED_STANDARDS = {17, 20, 23}

    def analyze(self, program: Program) -> None:
        project = program.project

        # I1: Implementation rule derived from the Lab 9 domain model.
        if len(project.cxx_standards) != 1:
            token = project.name_token
            raise BuildFlowError(
                "semantic",
                "project must contain exactly one cxx_standard setting",
                token.line,
                token.column,
            )

        # S2: cxx_standard must be 17, 20, or 23.
        standard, standard_token = project.cxx_standards[0]
        if standard not in self.ALLOWED_STANDARDS:
            raise BuildFlowError(
                "semantic",
                "cxx_standard must be one of: 17, 20, 23",
                standard_token.line,
                standard_token.column,
            )

        targets: dict[str, Target] = {}
        for target in project.targets:
            # S3: Target names must be unique within a project.
            if target.name in targets:
                raise BuildFlowError(
                    "semantic",
                    f"duplicate target name '{target.name}'",
                    target.name_token.line,
                    target.name_token.column,
                )
            targets[target.name] = target

            # S4: Every target must have at least one source file.
            if not target.sources:
                raise BuildFlowError(
                    "semantic",
                    f"target '{target.name}' must contain at least one source",
                    target.name_token.line,
                    target.name_token.column,
                )

            # S9 & S10 (extension): include_dir must be non-empty and unique per target.
            seen_includes: set[str] = set()
            for inc in target.include_dirs:
                if not inc.path.strip():
                    raise BuildFlowError(
                        "semantic",
                        "include_dir path cannot be empty",
                        inc.token.line,
                        inc.token.column,
                    )
                if inc.path in seen_includes:
                    raise BuildFlowError(
                        "semantic",
                        f"duplicate include_dir '{inc.path}' in target '{target.name}'",
                        inc.token.line,
                        inc.token.column,
                    )
                seen_includes.add(inc.path)

        # S5, S6, S7: Dependency validation.
        for target in project.targets:
            for dependency in target.dependencies:
                if dependency.name not in targets:
                    raise BuildFlowError(
                        "semantic",
                        f"unknown target '{dependency.name}'",
                        dependency.token.line,
                        dependency.token.column,
                    )
                if dependency.name == target.name:
                    raise BuildFlowError(
                        "semantic",
                        f"target '{target.name}' cannot depend on itself",
                        dependency.token.line,
                        dependency.token.column,
                    )
                if targets[dependency.name].kind == "executable":
                    raise BuildFlowError(
                        "semantic",
                        f"executable target '{dependency.name}' cannot be used as a dependency",
                        dependency.token.line,
                        dependency.token.column,
                    )

        # S8: Acyclic dependency graph.
        self._check_cycles(targets)

    def _check_cycles(self, targets: dict[str, Target]) -> None:
        state: dict[str, int] = {name: 0 for name in targets}  # 0=new, 1=visiting, 2=done

        def visit(name: str) -> None:
            state[name] = 1
            for dep in targets[name].dependencies:
                if state[dep.name] == 1:
                    raise BuildFlowError(
                        "semantic",
                        f"dependency cycle detected through '{dep.name}'",
                        dep.token.line,
                        dep.token.column,
                    )
                if state[dep.name] == 0:
                    visit(dep.name)
            state[name] = 2

        for name in targets:
            if state[name] == 0:
                visit(name)
