"""M00 smoke test: verifies the test runner and package import path.

Contains no business logic (M00 acceptance: no business code).
"""

import msees


def test_package_imports() -> None:
    assert msees.__version__ == "0.0.0"
