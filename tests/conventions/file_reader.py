"""Utilities for discovering and parsing UI and API test files."""

import ast
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_TEST_DIRECTORY = _PROJECT_ROOT / "tests"
_TEST_DIRECTORIES = (_TEST_DIRECTORY / "ui", _TEST_DIRECTORY / "api")


def find_test_files() -> list[Path]:
    """
    Find all test files in the UI and API test directories.

    Returns:
        list[Path]: Sorted paths of discovered test files.

    Raises:
        FileNotFoundError: If either test directory is missing or no test
            files are found.
    """
    _files = []

    for _directory in _TEST_DIRECTORIES:
        if not _directory.is_dir():
            raise FileNotFoundError(f"Test directory does not exist: {_directory}")
        _files.extend(_directory.rglob("test_*.py"))
    _files = sorted(_files)
    if not _files:
        raise FileNotFoundError("No test files found in tests/ui or tests/api")
    return _files


def parse(path: Path) -> ast.Module:
    """
    Parse a Python test file into an AST module.

    Args:
        path: Path to the Python test file.

    Returns:
        ast.Module: Parsed abstract syntax tree.
    """
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def find_test_methods(tree: ast.Module) -> list[tuple[ast.ClassDef, ast.FunctionDef]]:
    """
    Find test methods defined inside test classes.

    Args:
        tree: Parsed AST module.

    Returns:
        list[tuple[ast.ClassDef, ast.FunctionDef]]:
            Class and method node pairs.
    """
    _methods = []
    for _node in ast.walk(tree):
        if not isinstance(_node, ast.ClassDef):
            continue

        for _member in _node.body:
            if isinstance(_member, (ast.FunctionDef, ast.AsyncFunctionDef)) and _member.name.startswith("test_"):
                _methods.append((_node, _member))
    return _methods


def _marker_name(decorator: ast.expr) -> str | None:
    """
    Extract a pytest marker name from a decorator.

    Args:
        decorator: An expression from a function's decorator list.

    Returns:
        str | None: Marker name if it is a pytest marker, otherwise None.
    """
    _target = decorator.func if isinstance(decorator, ast.Call) else decorator
    if (
            isinstance(_target, ast.Attribute)
            and isinstance(_target.value, ast.Attribute)
            and _target.value.attr == "mark"
            and isinstance(_target.value.value, ast.Name)
            and _target.value.value.id == "pytest"
    ):
        return _target.attr
    return None


def markers(function: ast.FunctionDef) -> set[str]:
    """
    Extract all pytest marker names applied to a test method.

    Args:
        function: Test function or method AST node.

    Returns:
        set[str]: Names of applied pytest markers.
    """
    return {
        _name
        for _decorator in function.decorator_list
        if (_name := _marker_name(_decorator))
    }


def marker_argument(function: ast.FunctionDef, name: str) -> str | None:
    """
    Extract the first string argument of a named pytest marker.

    Args:
        function: Test function or method AST node.
        name: Name of the pytest marker.

    Returns:
        str | None: First string argument, or None if unavailable.
    """
    for _decorator in function.decorator_list:
        if isinstance(_decorator, ast.Call) and _marker_name(_decorator) == name and _decorator.args:
            _argument = _decorator.args[0]
            if isinstance(_argument, ast.Constant) and isinstance(_argument.value, str):
                return _argument.value
    return None


def location(path: Path, node: ast.AST) -> str:
    """
    Generate a project-relative file location with its line number.

    Args:
        path: Path to the Python file.
        node: AST node containing the line number.

    Returns:
        str: Location in the format tests/ui/test_x.py:44.
    """
    _relative_path = path.resolve().relative_to(_PROJECT_ROOT.resolve())

    return f"{_relative_path.as_posix()}:{node.lineno}"
