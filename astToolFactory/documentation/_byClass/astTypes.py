"""A warehouse for docstrings added to manufactured ast tools."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstrings
from astToolFactory.documentation._beDRY import inflectEngine
from astToolFactory.documentation._lookups import dictionary_astClasses, diminutive2etymology
from astToolkit import Make
from Z0Z_tools.documentation import aDocument, Docstring, make1docstring

"""NOTE docstring contents
bound
covariant
if bound, list of subclasses.
pinyin
meaning of the character
if part of a semiotic group, compare and contrast, e.g., 一符, 二符, 布尔符, and 比符
unicode value
"""

identifierToolClass: str = settingsManufacturing.identifiers['types']
identifiers: dict[str, str] = settingsManufacturing.identifiers

def describeIdeograph(identifier: str, pinyin: str, meaning: str) -> str:
	"""I use this function to describe the ideographs of a `TypeVar` identifier: their sound, their meaning, and their code points."""
	return (f"The ideograph '{identifier}' ({pinyin}) means {meaning}. "
		f"Its decimal unicode is {inflectEngine.join(list(map(str, map(ord, identifier))))}.")

def describeBound(bound: str, role: str) -> str:
	"""I use this function to describe the `ast` class that bounds a `TypeVar`, and its subclasses."""
	return (f"This `covariant` `TypeVar` is bound to `ast.{bound}`, {role}, and its subclasses, "
		f"{inflectEngine.join(list(map('`ast.{}`'.format, dictionary_astClasses[bound]['subclasses'])))}.")

lookupOperatorGroup: dict[str, str] = {'一符': "'一符' (unary)", '二符': "'二符' (binary)", '比符': "'比符' (comparison)"
	, '布尔符': "'布尔符' (boolean)"}

def describeOperatorGroup(identifier: str) -> str:
	"""I use this function to compare a `TypeVar` of an operator with the other `TypeVar` of operators."""
	return (f"Together with {inflectEngine.join(list(map(lookupOperatorGroup.__getitem__, filter(identifier.__ne__, lookupOperatorGroup))))}, "
		"these form a semiotic system for operator types.")

def makeDocstringTypeVar(identifier: str, summary: str, *sentences: str) -> Docstring:
	"""I use this function to make the data of the docstring of the `TypeVar` `identifier`."""
	return Docstring(identifier
		, aDocument(f"{summary} `TypeVar` ({diminutive2etymology['TypeVar']}).")
		, aDocument(' '.join(sentences)))

def makeDocstringTypeVarBound(identifier: str, bound: str, *sentences: str) -> Docstring:
	"""I use this function to make the data of the docstring of the `TypeVar` `identifier`, which `ast.bound` bounds."""
	return Docstring(identifier
		, aDocument(f"`{bound}` `TypeVar` ({diminutive2etymology['TypeVar']}) bound to `ast.{bound}`.")
		, aDocument(' '.join(sentences)))

listDocstring: list[Docstring] = [
	makeDocstringTypeVar('个', 'Generic', describeIdeograph('个', 'gè', "'item', the generic measure word"))
	, makeDocstringTypeVar('归个', 'Generic `return`', describeIdeograph('归个', 'guīgè', "'return item'")
		, "`归个` is often paired with `个` when the `return` type may differ from the parameter type.")
	, makeDocstringTypeVar('文件', 'Dictionary key', describeIdeograph('文件', 'wénjiàn', "'dictionary key'"))
	, makeDocstringTypeVar('文义', 'Dictionary value', describeIdeograph('文义', 'wényì', "'dictionary value'")
		, "`文义` is often paired with `文件` for dictionary type parameters.")
	, makeDocstringTypeVarBound('木', 'AST', describeIdeograph('木', 'mù', "'tree', short for abstract syntax tree")
		, describeBound('AST', 'the base class for all AST nodes'))
	, makeDocstringTypeVarBound('本', 'mod', describeIdeograph('本', 'běn', "'module'")
		, describeBound('mod', 'the base class for module-level AST nodes'))
	, makeDocstringTypeVarBound('口', 'stmt', describeIdeograph('口', 'kǒu', "'statement'")
		, describeBound('stmt', 'the base class for all statement nodes'))
	, makeDocstringTypeVarBound('工', 'expr', describeIdeograph('工', 'gōng', "'expression'")
		, describeBound('expr', 'the base class for all expression nodes'))
	, makeDocstringTypeVarBound('工位', 'expr_context', describeIdeograph('工位', 'gōngwèi', "'expression context'")
		, describeBound('expr_context', 'representing whether an expression appears in loading, storing, or deleting context'))
	, makeDocstringTypeVarBound('一符', 'unaryop', describeIdeograph('一符', 'yīfú', "'unary operator'")
		, describeBound('unaryop', 'representing unary operators like negation and bitwise NOT'), describeOperatorGroup('一符'))
	, makeDocstringTypeVarBound('二符', 'operator', describeIdeograph('二符', 'èrfú', "'binary operator'")
		, describeBound('operator', 'representing binary operators like addition and multiplication'), describeOperatorGroup('二符'))
	, makeDocstringTypeVarBound('比符', 'cmpop', describeIdeograph('比符', 'bǐfú', "'comparison operator'")
		, describeBound('cmpop', 'representing comparison operators like less than and equality'), describeOperatorGroup('比符'))
	, makeDocstringTypeVarBound('布尔符', 'boolop', describeIdeograph('布尔符', 'bùěrfú', "'boolean operator'")
		, describeBound('boolop', 'representing boolean operators `and` and `or`'), describeOperatorGroup('布尔符'))
	, makeDocstringTypeVarBound('常', 'Constant', describeIdeograph('常', 'cháng', "'constant'")
		, describeBound('Constant', 'representing literal constant values in Python code'))
	, makeDocstringTypeVarBound('拦', 'excepthandler', describeIdeograph('拦', 'lán', "'exception handler'")
		, describeBound('excepthandler', 'representing `except` clauses in try statements'))
	, makeDocstringTypeVarBound('俪', 'pattern', describeIdeograph('俪', 'lì', "'pattern'")
		, describeBound('pattern', 'representing patterns used in structural pattern matching'))
	, makeDocstringTypeVarBound('忽', 'type_ignore', describeIdeograph('忽', 'hū', "'ignore'")
		, describeBound('type_ignore', 'representing type checker ignore comments'))
	, makeDocstringTypeVarBound('形', 'type_param', describeIdeograph('形', 'xíng', "'type parameter'")
		, describeBound('type_param', 'representing type parameters in generic classes and functions'))
	, Docstring(identifiers['ast_attributes']
		, aDocument("Optional source positions for an `ast.AST` node.")
		, aDocument(f"You can annotate `**keywordArguments` of a `Make` method with `Unpack[{identifiers['ast_attributes']}]` so "
			"that the method accepts the source positions of the node that it makes. Every key is optional. `lineno` and "
			"`end_lineno` are 1-based line numbers, and `col_offset` and `end_col_offset` are 0-based UTF-8 byte offsets. Most "
			f"`ast.expr` and `ast.stmt` subclasses, `ast.alias`, `ast.excepthandler`, and `ast.keyword` use `{identifiers['ast_attributes']}`."
			"\n\n"
			f"The type parameter `{identifiers['typeEndPosition']}` is the type of `end_lineno` and `end_col_offset`, and its "
			"default is `int | None`, so `end_lineno` and `end_col_offset` may be `None`. `ast.pattern`, `ast.type_param`, their "
			f"subclasses, and `ast.TypeAlias` use `{identifiers['ast_attributes']}[int]`, so their `end_lineno` and "
			"`end_col_offset` cannot be `None`."))
	, Docstring(identifiers['ast_attributes_type_comment']
		, aDocument("Optional source positions and `type_comment` for an `ast.AST` node that accepts a type comment.")
		, aDocument(f"You can annotate `**keywordArguments` of a `Make` method with `Unpack[{identifiers['ast_attributes_type_comment']}]` "
			"so that the method accepts the source positions and the type comment of the node that it makes. Every key is "
			f"optional. `lineno`, `col_offset`, `end_lineno`, `end_col_offset`, and the type parameter `{identifiers['typeEndPosition']}` "
			f"have the same meaning as in `{identifiers['ast_attributes']}`. `type_comment` is the text after `# type:` in a type "
			"comment, or `None`. `ast.arg`, `ast.Assign`, `ast.AsyncFor`, `ast.AsyncFunctionDef`, `ast.AsyncWith`, `ast.For`, "
			f"`ast.FunctionDef`, and `ast.With` use `{identifiers['ast_attributes_type_comment']}`."))
]

for data in listDocstring:
	docstrings[identifierToolClass][data.identifier] = Make.Expr(Make.Constant(make1docstring(data, settingsManufacturing)))
