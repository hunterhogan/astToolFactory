"""A warehouse for docstrings added to manufactured ast tools, and the tools that make and lay out a docstring for any package."""

# isort: split
from __future__ import annotations

from astToolFactory.documentation._dataBaskets import aDocument as aDocument, Docstring as Docstring

# isort: split
from astToolFactory.documentation._beDRY import (
	docstrings as docstrings, docstringWarning as docstringWarning, make1docstring as make1docstring, wrapDocstring as wrapDocstring)

# isort: split
from astToolFactory.documentation._byClass import (
	makeDocstringBe as makeDocstringBe, makeDocstringDOT as makeDocstringDOT, makeDocstringGrab as makeDocstringGrab)
