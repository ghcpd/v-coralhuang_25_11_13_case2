"""
Additional test utilities and conftest for test environment setup.
"""
import pytest
import sys
import os


@pytest.fixture(scope="session", autouse=True)
def setup_python_path():
    """Ensure project modules can be imported."""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
