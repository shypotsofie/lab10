from dataclasses import dataclass, field
from .tokens import Token


@dataclass
class Dependency:
    name: str
    token: Token


@dataclass
class IncludeDir:
    path: str
    token: Token


@dataclass
class Target:
    kind: str
    name: str
    name_token: Token
    sources: list[str] = field(default_factory=list)
    include_dirs: list[IncludeDir] = field(default_factory=list)
    dependencies: list[Dependency] = field(default_factory=list)


@dataclass
class Project:
    name: str
    name_token: Token
    cxx_standards: list[tuple[int, Token]] = field(default_factory=list)
    targets: list[Target] = field(default_factory=list)

    @property
    def cxx_standard(self) -> int:
        return self.cxx_standards[0][0]


@dataclass
class Program:
    project: Project


def format_ast(program: Program) -> str:
    project = program.project
    standard = project.cxx_standards[0][0] if project.cxx_standards else "<missing>"
    lines = [
        "Program",
        f'└── Project(name="{project.name}", cxx_standard={standard})',
    ]

    for index, target in enumerate(project.targets):
        is_last_target = index == len(project.targets) - 1
        target_branch = "    └──" if is_last_target else "    ├──"
        child_prefix = "        " if is_last_target else "    │   "
        kind = "LibraryTarget" if target.kind == "library" else "ExecutableTarget"
        lines.append(f'{target_branch} {kind}(name="{target.name}")')

        children: list[str] = []
        children.extend(f'Source(path="{path}")' for path in target.sources)
        children.extend(f'IncludeDir(path="{inc.path}")' for inc in target.include_dirs)
        children.extend(
            f'Dependency(target_name="{dep.name}")' for dep in target.dependencies
        )

        for child_index, child in enumerate(children):
            branch = "└──" if child_index == len(children) - 1 else "├──"
            lines.append(f"{child_prefix}{branch} {child}")

    return "\n".join(lines)
