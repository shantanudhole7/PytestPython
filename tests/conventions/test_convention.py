"""
Convention tests for UI and API test files: every test follows the project's rules.
Reads the files with ast; runs no test, opens no browser, calls no API.
"""

import ast
import re
import pytest
from tests.base_test import assert_no_violations, BaseTest
from tests.conventions.file_reader import find_test_files, location, marker_argument, markers, parse, find_all_tests, \
    assigned_names, find_python_files, relative_path

LAYER_MARKERS = {"ui", "api"}
SEVERITY_MARKERS = {"blocker", "critical", "major", "minor", "trivial"}


@pytest.mark.no_retry
class TestConvention(BaseTest):

    @pytest.mark.description("Verify every test has a description, exactly one layer and one severity marker.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_every_test_has_its_markers(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = []

        for _path, _class, _method in find_all_tests():
            _location = location(_path, _method)
            _test_name = _method.name
            _method_markers = markers(_method)
            _description = marker_argument(_method, "description")

            if not _description or not _description.startswith("Verify"):
                _violations.append(
                    f"{_location} {_test_name}: missing @pytest.mark.description starting with 'Verify'")
            _layer_markers = _method_markers & LAYER_MARKERS
            if len(_layer_markers) != 1:
                _violations.append(f"{_location} {_test_name}: has {len(_layer_markers)} "
                                   f"layer markers ({_layer_markers}); expected exactly 1 "
                                   f"from {LAYER_MARKERS}"
                                   )
            _severity_markers = _method_markers & SEVERITY_MARKERS
            if len(_severity_markers) != 1:
                _violations.append(
                    f"{_location} {_test_name}: has {len(_severity_markers)} "
                    f"severity markers ({_severity_markers}); expected exactly 1 "
                    f"from {SEVERITY_MARKERS}"
                )
        assert_no_violations(
            "Verify every test has Verify description, exactly one layer marker and exactly one severity marker.",
            _violations
        )

    @pytest.mark.description("Verify every test has the required reporting docstring.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_every_test_has_the_reporting_docstring(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = []
        _pattern = re.compile(r"@priority P[1-5] @owner \S+ @feature \S+")
        for _path, _class, _method in find_all_tests():
            _docstring = ast.get_docstring(_method)
            if not _docstring or not _pattern.fullmatch(_docstring):
                _violations.append(
                    f"{location(_path, _method)} {_method.name}: "
                    f"reporting docstring is {_docstring!r}; expected "
                    "'@priority P[1-5] @owner <owner> @feature <feature>'"
                )
        assert_no_violations("Verify every test has the required reporting docstring.", _violations)

    @pytest.mark.description("Verify no test uses bare assert statements instead of framework helpers.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_no_bare_assert(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = [
            f"{location(_path, _node)} {_method.name}: bare assert; "
            "use the tests.base_test helpers"
            for _path, _class, _method in find_all_tests()
            for _node in ast.walk(_method)
            if isinstance(_node, ast.Assert)
        ]

        assert_no_violations("Verify no test uses a bare assert.", _violations)

    @pytest.mark.description("Verify no test uses hard waits such as sleep or wait_for_timeout.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_no_hard_waits(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = []
        _forbidden_methods = {"sleep", "wait_for_timeout"}
        for _path, _class, _method in find_all_tests():
            for _node in ast.walk(_method):
                if not isinstance(_node, ast.Call):
                    continue
                _called = _node.func.attr if isinstance(_node.func, ast.Attribute) else getattr(_node.func, "id", "")
                if _called in _forbidden_methods:
                    _violations.append(
                        f"{location(_path, _node)} {_method.name}: "
                        f"uses hard wait '{_called}'; "
                        "use Playwright auto-waiting or explicit conditions"
                    )

        assert_no_violations("Verify no test uses hard waits.", _violations)

    @pytest.mark.description("Verify locator definitions and direct selector queries stay outside test methods.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_no_locators_in_tests(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = []
        _forbidden_methods = {"locator", "query_selector", "query_selector_all"}
        for _path, _class, _method in find_all_tests():
            for _node in ast.walk(_method):
                if not isinstance(_node, ast.Call):
                    continue
                _method_name = getattr(_node.func, "attr", "")
                if _method_name in _forbidden_methods or _method_name.startswith("get_by_"):
                    _violations.append(
                        f"{location(_path, _node)} {_method.name}: "
                        f"uses locator method '{_method_name}'; "
                        "move locator definitions to the page object"
                    )
        assert_no_violations("Verify no test defines or queries locators directly.", _violations)

    @pytest.mark.description("Verify local variables in test methods start with an underscore.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_local_variables_start_with_underscore(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = []
        for _path, _class, _method in find_all_tests():
            for _node in ast.walk(_method):
                if isinstance(_node, ast.Assign):
                    _targets = _node.targets
                elif isinstance(_node, (ast.AnnAssign, ast.NamedExpr, ast.For, ast.AsyncFor, ast.comprehension)):
                    _targets = [_node.target]
                elif isinstance(_node, (ast.With, ast.AsyncWith)):
                    _targets = [_item.optional_vars for _item in _node.items if _item.optional_vars]
                else:
                    continue
                for _target in _targets:
                    for _name in assigned_names(_target):
                        if not _name.id.startswith("_"):
                            _violations.append(f"{location(_path, _name)} {_method.name}: variable '{_name.id}' "
                                               f"does not start with an underscore; expected '_{_name.id}'")
        assert_no_violations("Verify every local variable in a test method starts with an underscore.", _violations)

    @pytest.mark.description(
        "Verify every Python file is named test_*.py, and every test class starts with Test and inherits BaseTest.")
    @pytest.mark.convention
    @pytest.mark.major
    def test_files_and_classes_follow_the_pattern(self):
        """@priority P1 @owner Shantanu @feature Convention"""
        _violations = []
        for _path in find_python_files():
            if not _path.name.startswith("test_"):
                _violations.append(f"{relative_path(_path)}: not named test_*.py, "
                                   "so pytest never runs it and no convention is checked")
        for _path in find_test_files():
            for _node in ast.walk(parse(_path)):
                if not isinstance(_node, ast.ClassDef):
                    continue
                _location = location(_path, _node)
                if not _node.name.startswith("Test"):
                    _violations.append(f"{_location} {_node.name}: class name must start with 'Test'")
                if not any(isinstance(_base, ast.Name) and _base.id == "BaseTest" for _base in _node.bases):
                    _violations.append(f"{_location} {_node.name}: does not inherit from BaseTest")
        assert_no_violations("Verify every Python file is named test_*.py, and every test class starts with Test "
                             "and inherits BaseTest.", _violations)
