from __future__ import annotations

from astToolkit import Make
from collections import defaultdict
from typing import TYPE_CHECKING
import inflect

if TYPE_CHECKING:
	import ast

docstrings: dict[str, dict[str, ast.Expr]] = defaultdict(lambda: defaultdict(lambda: Make.Expr(Make.Constant(''))))

docstringWarning: ast.Expr = Make.Expr(Make.Constant("""Automatically generated file, so changes may be overwritten."""))

inflectEngine: inflect.engine = inflect.engine()
"""I use `inflectEngine.join` to join a list of words in an English series, such as 'a, b, and c'."""
