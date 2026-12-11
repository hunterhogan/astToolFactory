"""CPython AST `__match_args__` and `_attributes` extraction across Python versions.

This module provides access to functionality for extracting `__match_args__` and `_attributes` tuples
from Python.asdl files across multiple Python versions.

"""
from __future__ import annotations

from astToolFactory.cpython._read_asdl import read_asdl as read_asdl
