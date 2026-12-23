"""A warehouse for docstrings added to manufactured ast tools."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstrings
from astToolFactory.documentation._beDRY import inflectEngine
from astToolFactory.documentation._lookups import (
	dictionary_astClasses, diminutive2etymology, lookupPythonDelimiters, lookupPythonKeywords, lookupPythonOperators)
from astToolkit import Make
from itertools import starmap
from typing import TYPE_CHECKING
from Z0Z_tools.documentation import aDocument, Docstring, make1docstring
import ast

if TYPE_CHECKING:
	from astToolFactory.documentation._theTypes import astClassData
	from collections.abc import Sequence

identifierToolClass: str = settingsManufacturing.identifiers['Be']

docstrings[identifierToolClass][identifierToolClass] = Make.Expr(Make.Constant(make1docstring(Docstring(identifierToolClass
	, aDocument("A comprehensive suite of functions for AST class identification and type narrowing.", AIgenerated=False)
	, aDocument(f"`class` `{identifierToolClass}` has a method for each `ast.AST` subclass, also called \"node type\", to perform "
		"type checking while enabling compile-time type narrowing through `TypeIs` annotations. This tool forms the foundation of "
		"type-safe AST analysis and transformation throughout astToolkit."
		"\n\n"
		"Each method takes an `ast.AST` node and returns a `TypeIs` that confirms both runtime type safety and enables static type "
		"checkers to narrow the node type in conditional contexts. This eliminates the need for unsafe casting while providing "
		"comprehensive coverage of Python's AST node hierarchy."
		"\n\n"
		"Methods correspond directly to Python AST node types, following the naming convention of the AST classes themselves. "
		"Coverage includes expression nodes (`Add`, `Call`, `Name`), statement nodes (`Assign`, `FunctionDef`, `Return`), operator "
		"nodes (`And`, `Or`, `Not`), and structural nodes (`Module`, `arguments`, `keyword`)."
		"\n\n"
		"The `class` is the primary type-checker in the antecedent-action pattern, where predicates identify target nodes and "
		"actions, uh... act on nodes and their attributes. Type guards from this class are commonly used as building blocks in "
		"`IfThis` predicates and directly as `findThis` parameters in visitor classes.", AIgenerated=False)
	, {'node': aDocument("AST node to test for specific type membership", 'ast.AST', AIgenerated=False)}
	, {'typeIs': aDocument("`TypeIs` enabling both runtime validation and static type narrowing", 'TypeIs', AIgenerated=False)}
	, {'Examples': aDocument("Type-safe node processing with automatic type narrowing:\n"
		"\n"
		"    ```python\n"
		f"    if {identifierToolClass}.FunctionDef(node):\n"
		"        functionName = node.name  # Type-safe access to name attribute\n"
		"        parameterCount = len(node.args.args)\n"
		"    ```\n"
		"\n"
		"Using type guards in visitor patterns:\n"
		"\n"
		"    ```python\n"
		f"    NodeTourist({identifierToolClass}.Return, Then.extractIt(DOT.value)).visit(functionNode)\n"
		"    ```\n"
		"\n"
		"Type-safe access to attributes of specific node types:\n"
		"\n"
		"    ```python\n"
		f"    if {identifierToolClass}.Call(node) and {identifierToolClass}.Name(node.func):\n"
		"        callableName = node.func.id  # Type-safe access to function name\n"
		"    ```", AIgenerated=False)}
), settingsManufacturing)))

def _describeField(attribute: str, annotation: ast.expr, _versionMinorMinimum: int) -> str:
	return f"`{attribute} : {ast.unparse(annotation)}`"

def _describeFields(listTupleAttributes: Sequence[tuple[str, ast.expr, int]]) -> str:
	if len(listTupleAttributes) == 1:
		return f"Its AST field is {_describeField(*listTupleAttributes[0])}."
	if listTupleAttributes:
		return "Its AST fields are\n- " + '\n- '.join(starmap(_describeField, listTupleAttributes))
	return "It has no AST fields."

def makeDocstringBe(ClassDefIdentifier: str, listTupleAttributes: Sequence[tuple[str, ast.expr, int]]) -> ast.Expr:
	"""I use this function to make the docstring of the method of `Be` for `ast.ClassDefIdentifier`."""
	astClassInfo: astClassData = dictionary_astClasses[ClassDefIdentifier]
	identifierDotClass: str = astClassInfo['identifierDotClass']
	boxOfSubclasses: list[str] = list(map('`ast.{}`'.format, astClassInfo['subclasses']))

	summary: str = f"`{identifierToolClass}.{ClassDefIdentifier}`"
	if (etymology := diminutive2etymology.get(ClassDefIdentifier, '')):
		summary += f", {etymology},"
	summary += f" matches `class` {identifierDotClass}"
	if boxOfSubclasses:
		summary += " and its subclasses"

	boxOfSentences: list[str] = []
	boxOfAssociations: list[str] = []
	if (associatedKeywords := lookupPythonKeywords.get(ClassDefIdentifier, '')):
		boxOfAssociations.append(f"Python keywords {associatedKeywords}")
	if (associatedDelimiters := lookupPythonDelimiters.get(ClassDefIdentifier, '')):
		boxOfAssociations.append(f"Python delimiters '{associatedDelimiters}'")
	if (associatedOperators := lookupPythonOperators.get(ClassDefIdentifier, '')):
		boxOfAssociations.append(f"Python operators '{associatedOperators}'")
	if boxOfAssociations:
		boxOfSentences.append(f"This `class` is associated with {inflectEngine.join(boxOfAssociations)}.")
	if boxOfSubclasses:
		boxOfSentences.append(f"{identifierDotClass} includes {inflectEngine.join(boxOfSubclasses)}.")
	boxOfSentences.append(f"It is a subclass of {astClassInfo['parentClass']}.")

	return Make.Expr(Make.Constant(make1docstring(Docstring(f"{identifierToolClass}.{ClassDefIdentifier}"
		, aDocument(summary + '.', AIgenerated=False)
		, aDocument(' '.join(boxOfSentences) + '\n\n' + _describeFields(listTupleAttributes), AIgenerated=False)
	), settingsManufacturing)))
