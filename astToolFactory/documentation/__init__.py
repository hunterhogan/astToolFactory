"""A warehouse for docstrings added to manufactured ast tools."""

# isort: split
from __future__ import annotations

from astToolFactory.documentation._beDRY import (
	docstrings as docstrings, docstringWarning as docstringWarning, indentDocstring as indentDocstring)

# isort: split
from astToolFactory.documentation._byClass import makeDocstringBe as makeDocstringBe, makeDocstringGrab as makeDocstringGrab
