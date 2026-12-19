from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolkit import Make
from collections import defaultdict
from inspect import cleandoc
from itertools import accumulate, starmap
from operator import attrgetter
from sys import maxsize
from typing import TYPE_CHECKING
import inflect
import textwrap

if TYPE_CHECKING:
	from astToolFactory.documentation._dataBaskets import aDocument, Docstring
	import ast

docstrings: dict[str, dict[str, ast.Expr]] = defaultdict(lambda: defaultdict(lambda: Make.Expr(Make.Constant(''))))

docstringWarning: ast.Expr = Make.Expr(Make.Constant("""Automatically generated file, so changes may be overwritten."""))

inflectEngine: inflect.engine = inflect.engine()
"""I use `inflectEngine.join` to join a list of words in an English series, such as 'a, b, and c'."""

def _indentationTabs(line: str) -> str:
	lineText: str = line.lstrip(' ')
	return '\t' * ((len(line) - len(lineText)) // len(settingsManufacturing.docstringIndent)) + lineText

def _isFence(line: str) -> bool:
	return line.lstrip(' ').startswith('```')

def _wrapLine(line: str, width: int) -> str:
	return textwrap.fill(line, width, subsequent_indent=line[0:len(line) - len(line.lstrip(' '))]
		, break_long_words=False, break_on_hyphens=False)

def wrapDocstring(astConstant: ast.Constant) -> ast.Constant:
	"""I use this function to wrap a docstring to the width that is left at its column, and to indent it with tabs.

	A manufactured docstring has one line for each paragraph and entry, and `docstringIndent` for each level of indentation. After
	`writeModuleToHere` parses the unparsed module, `astConstant` has the column of the docstring, so this function can wrap each
	line after the summary to the width that is left: `docstringWidth` less the columns of the tabs that indent the docstring.
	A wrapped line keeps the indentation of its first line. Code between fences of three backticks has no limit of width, so it
	keeps its lines. Then each `docstringIndent` becomes a tab, and `ruff format` indents the whole docstring to its column.

	Parameters
	----------
	astConstant : ast.Constant
		The value of an `ast.Expr` statement. This function changes only a `str` that has more than one line.

	Returns
	-------
	astConstant : ast.Constant
		The same `ast.Constant`.
	"""
	if isinstance(astConstant.value, str) and '\n' in (docstring := cleandoc(astConstant.value)):
		summary, _newline, body = docstring.partition('\n')
		width: int = settingsManufacturing.docstringWidth - (
			astConstant.col_offset // len(settingsManufacturing.docstringIndent) * settingsManufacturing.docstringTabSize)
		lines: list[str] = body.split('\n')
		isFence: list[bool] = list(map(_isFence, lines))
		astConstant.value = '\n'.join(map(_indentationTabs, [summary, *'\n'.join(map(_wrapLine, lines
			, map({False: width, True: maxsize}.__getitem__, map(max, accumulate(isFence, bool.__xor__), isFence, strict=True)), strict=True)).split('\n')])) + '\n'
	return astConstant

def _makeSection(heading: str, text: str) -> str:
	return f"{heading}\n{'-' * len(heading)}\n{text}"

def _makeEntry(identifier: str, document: aDocument) -> str:
	return f"{identifier} : {document.subtitle}\n{textwrap.indent(document.description, settingsManufacturing.docstringIndent)}"

def make1docstring(data: Docstring) -> str:
	"""I use this function to make the text of a docstring from `data`, one line for each paragraph and entry.

	The text is not wrapped, because the width of a line depends on the column of the docstring. `wrapDocstring` wraps the text
	after the docstring has its column.

	Parameters
	----------
	data : Docstring
		The parts of the docstring.

	Returns
	-------
	docstring : str
		The parts in order, separated by blank lines. The authorship marker follows the summary if AI wrote any part.
	"""
	boxOfParts: list[str] = [data.summary.description]
	if data.AIgenerated:
		boxOfParts.append(settingsManufacturing.docstringAIgenerated)
	if data.introduction:
		boxOfParts.append(data.introduction.description)
	if data.Parameters:
		boxOfParts.append(_makeSection('Parameters', '\n'.join(starmap(_makeEntry, data.Parameters.items()))))
	if data.Returns:
		boxOfParts.append(_makeSection('Returns', '\n'.join(starmap(_makeEntry, data.Returns.items()))))
	boxOfParts.extend(map(_makeSection, data.sections.keys(), map(attrgetter('description'), data.sections.values()), strict=True))
	return '\n\n'.join(boxOfParts)
