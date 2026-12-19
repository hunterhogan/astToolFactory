"""A warehouse for docstrings added to manufactured ast tools."""

# isort: split
from __future__ import annotations

from astToolFactory.documentation._beDRY import (
	docstrings as docstrings, docstringWarning as docstringWarning, wrapDocstring as wrapDocstring)

# isort: split
from astToolFactory.documentation._byClass import (
	makeDocstringBe as makeDocstringBe, makeDocstringDOT as makeDocstringDOT, makeDocstringGrab as makeDocstringGrab)
