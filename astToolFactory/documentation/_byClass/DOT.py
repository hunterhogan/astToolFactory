"""A warehouse for docstrings added to manufactured ast tools."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstrings
from astToolFactory.documentation._beDRY import inflectEngine
from astToolFactory.documentation._lookups import dictionary_astClasses
from astToolkit import Be, DOT, IfThis, Make, NodeTourist, Then
from itertools import starmap
from operator import itemgetter
from Z0Z_tools.documentation import aDocument, Docstring, make1docstring
import ast

identifierToolClass: str = settingsManufacturing.identifiers['DOT']

docstrings[identifierToolClass][identifierToolClass] = Make.Expr(Make.Constant(make1docstring(Docstring(identifierToolClass
	, aDocument("Access attributes and sub-nodes of AST elements via consistent accessor methods.", AIgenerated=False)
	, aDocument("The `DOT` class provides static methods to access specific attributes of different types of AST nodes in a "
		"consistent way. This simplifies attribute access across various node types and improves code readability by "
		"abstracting the underlying AST structure details."
		"\n\n"
		"`DOT` is designed for safe, read-only access to node properties, unlike the `Grab` class, which is designed for "
		"modifying node attributes.", AIgenerated=False)
), settingsManufacturing)))

def _hasSubclasses(identifierClass: str) -> bool:
	return bool(dictionary_astClasses[identifierClass]['subclasses'])

def _describeSubclasses(identifierClass: str) -> str:
	return f"`ast.{identifierClass}` includes {inflectEngine.join(list(map('`ast.{}`'.format, dictionary_astClasses[identifierClass]['subclasses'])))}."

def _describeReturns(ast_exprReturns: ast.expr, boxOf_ast_exprClass: list[ast.expr]) -> str:
	return (f"For {inflectEngine.join(list(map('`{}`'.format, map(ast.unparse, boxOf_ast_exprClass))))}, the method returns "
		f"`{ast.unparse(ast_exprReturns)}`.")

def makeDocstringDOT(attribute: str, boxOfReturns: list[tuple[ast.expr, list[ast.expr]]], *, overloaded: bool) -> ast.Expr:
	"""I use this function to make the docstring of the method of `DOT` for the field `attribute`.

	The docstring says which classes have the field. If the method has overloads, because the field has more than one type,
	the docstring of each overload and of the implementation also says which classes each `ast` class in the returned types
	includes.

	Parameters
	----------
	attribute : str
		The field that the method reads.
	boxOfReturns : list[tuple[ast.expr, list[ast.expr]]]
		Each type that the method returns, paired with the classes whose field has that type. An overload has one pair.
	overloaded : bool
		Whether the method has overloads.
	"""
	boxOfParagraphs: list[str] = list(starmap(_describeReturns, boxOfReturns))
	if overloaded:
		boxOf_astAttribute: list[ast.Attribute] = []
		NodeTourist(Be.Attribute.valueIs(IfThis.isNameIdentifier('ast')), Then.appendTo(boxOf_astAttribute)
			).visit(Make.Tuple(list(map(itemgetter(0), boxOfReturns))))
		boxOfParagraphs.extend(map(_describeSubclasses, filter(_hasSubclasses, dict.fromkeys(map(DOT.attr, boxOf_astAttribute)))))
	return Make.Expr(Make.Constant(make1docstring(Docstring(f"{identifierToolClass}.{attribute}"
		, aDocument(f"Read the `{attribute}` field of an AST node.")
		, aDocument('\n\n'.join(boxOfParagraphs))
	), settingsManufacturing)))
