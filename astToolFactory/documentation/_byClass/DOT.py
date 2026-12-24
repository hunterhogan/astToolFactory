"""A warehouse for docstrings added to manufactured ast tools."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstrings
from astToolFactory.documentation._beDRY import inflectEngine
from astToolFactory.documentation._lookups import dictionary_astClasses
from astToolkit import Make
from itertools import starmap
from typing import TYPE_CHECKING
from Z0Z_tools.documentation import aDocument, Docstring, make1docstring

if TYPE_CHECKING:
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

def _describeFieldType(attributeType: str, boxOfClasses: list[str]) -> str:
	return f"For {inflectEngine.join(list(map('`ast.{}`'.format, boxOfClasses)))}, the method returns `{attributeType}`."

def _describeSubclasses(identifierClass: str) -> str:
	return f"The subclasses of `ast.{identifierClass}` are {inflectEngine.join(list(map('`ast.{}`'.format, dictionary_astClasses[identifierClass]['subclasses'])))}."

def makeDocstringDOT(attribute: str, boxOfFieldTypes: list[tuple[str, list[str]]], boxOfSuperclasses: list[str]) -> ast.Expr:
	"""I use this function to make the docstring of the method of `DOT` for the field `attribute`."""
	return Make.Expr(Make.Constant(make1docstring(Docstring(f"{identifierToolClass}.{attribute}"
		, aDocument(f"Read the `{attribute}` field of an AST `class`.", AIgenerated=False)
		, aDocument('\n\n'.join([*starmap(_describeFieldType, boxOfFieldTypes), *map(_describeSubclasses, boxOfSuperclasses)]), AIgenerated=False)
	), settingsManufacturing)))
