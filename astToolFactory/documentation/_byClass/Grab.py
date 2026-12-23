# pyright: basic
"""A warehouse for docstrings added to manufactured ast tools."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstrings
from astToolFactory.documentation._beDRY import inflectEngine
from astToolkit import Make
from itertools import starmap
from Z0Z_tools.documentation import aDocument, Docstring, make1docstring
import ast

identifierToolClass: str = settingsManufacturing.identifiers['Grab']

docstrings[identifierToolClass][identifierToolClass] = Make.Expr(Make.Constant(make1docstring(Docstring(identifierToolClass
	, aDocument("Modify specific attributes of AST nodes while preserving the node structure.", AIgenerated=False)
	, aDocument("The `Grab` class provides static methods that create transformation functions to modify specific attributes of "
		"AST nodes. Unlike `DOT`, which provides read-only access, `Grab` allows for targeted modifications of node attributes "
		"without replacing the entire node."
		"\n\n"
		"Each method returns a function that takes a node, applies a transformation to a specific attribute of that node, and "
		"returns the modified node. This enables fine-grained control when transforming AST structures.", AIgenerated=False)
), settingsManufacturing)))

def _describeFieldType(attributeType: str, boxOfClasses: list[str]) -> str:
	return f"The field has type `{attributeType}` on {inflectEngine.join(list(map('`ast.{}`'.format, boxOfClasses)))}."

def makeDocstringGrab(attribute: str, ast_exprReturns: ast.expr, boxOfFieldTypes: list[tuple[str, list[str]]]) -> ast.Expr:
	"""I use this function to make the docstring of the method of `Grab` for the field `attribute`."""
	return Make.Expr(Make.Constant(make1docstring(Docstring(attribute
		, aDocument(f"Apply `action` to the `{attribute}` field of an AST node.")
		, aDocument('\n\n'.join(starmap(_describeFieldType, boxOfFieldTypes)))
		, {"action": aDocument("A function that takes the field's current value and returns a replacement of the same type."
			, subtitle='Callable')}
		, {"workhorse": aDocument(f"A function that updates the node's `{attribute}` field in place and returns the same node."
			, subtitle=ast.unparse(ast_exprReturns))}
	), settingsManufacturing)))
