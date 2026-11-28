from .ast_nodes import Program


def generate_cmake(program: Program) -> str:
    project = program.project
    lines = [
        "cmake_minimum_required(VERSION 3.20)",
        f"project({project.name} LANGUAGES CXX)",
        "",
        f"set(CMAKE_CXX_STANDARD {project.cxx_standard})",
        "set(CMAKE_CXX_STANDARD_REQUIRED ON)",
        "",
    ]

    for target in project.targets:
        command = "add_library" if target.kind == "library" else "add_executable"
        lines.append(f"{command}({target.name}")
        for source in target.sources:
            lines.append(f"    {source}")
        lines.append(")")
        lines.append("")

    for target in project.targets:
        if target.include_dirs:
            dirs = " ".join(inc.path for inc in target.include_dirs)
            lines.append(f"target_include_directories({target.name} PRIVATE {dirs})")

    if any(target.include_dirs for target in project.targets):
        lines.append("")

    for target in project.targets:
        if target.dependencies:
            deps = " ".join(dep.name for dep in target.dependencies)
            lines.append(f"target_link_libraries({target.name} PRIVATE {deps})")

    if lines[-1] != "":
        lines.append("")

    return "\n".join(lines)
