"""Utilities for Answer Set Programming: symbolic programs and models, templates, and queries (built on clingo)."""
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("dumbo-asp")
except PackageNotFoundError:  # running from a source tree that is not installed
    __version__ = "unknown"
