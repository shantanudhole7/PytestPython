def get_test_type(item) -> str:
    """
    Return "Convention", "API" or "UI" for a test: from its marker, or from its folder when it has none.
    A test with neither counts as "UI".

    Args:
        item: pytest test item.

    Returns:
        str: "Convention", "API" or "UI".
    """
    if item.get_closest_marker("convention"):
        return "Convention"
    if item.get_closest_marker("api"):
        return "API"
    if item.get_closest_marker("ui"):
        return "UI"
    _path = item.nodeid.replace("\\", "/")
    if "tests/conventions/" in _path:
        return "Convention"
    if "tests/api/" in _path:
        return "API"
    return "UI"
