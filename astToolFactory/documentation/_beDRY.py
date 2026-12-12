from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolkit import Make
from collections import defaultdict
from inspect import cleandoc
from typing import TYPE_CHECKING
import textwrap

if TYPE_CHECKING:
	from astToolFactory.documentation._dataBaskets import Docstring
	import ast

docstrings: dict[str, dict[str, ast.Expr]] = defaultdict(lambda: defaultdict(lambda: Make.Expr(Make.Constant(''))))

docstringWarning: ast.Expr = Make.Expr(Make.Constant("""Automatically generated file, so changes may be overwritten."""))

def _indentationTabs(line: str) -> str:
	lineText: str = line.lstrip(' ')
	return '\t' * ((len(line) - len(lineText)) // len(settingsManufacturing.docstringIndent)) + lineText

def indentDocstring(astConstant: ast.Constant) -> ast.Constant:
	if isinstance(astConstant.value, str) and '\n' in (docstring := cleandoc(astConstant.value)):
		indentation: str = ' ' * astConstant.col_offset
		astConstant.value = '\n'.join(map(_indentationTabs, (textwrap.indent(docstring, indentation).lstrip() + '\n' + indentation).split('\n')))
	return astConstant

def make1docstring(data: Docstring, ImaIndent: str = settingsManufacturing.docstringIndent, lineWidth: int = settingsManufacturing.docstringWidth) -> str:
	"""Make a docstring from a Docstring dataclass."""
	paragraph = textwrap.TextWrapper(width=lineWidth
		, expand_tabs=True, tabsize=settingsManufacturing.docstringTabSize, break_long_words=False, break_on_hyphens=False)
	paragraphParameter = textwrap.TextWrapper(width=lineWidth, initial_indent=ImaIndent
		, subsequent_indent=ImaIndent, expand_tabs=True, tabsize=settingsManufacturing.docstringTabSize
		, break_long_words=False, break_on_hyphens=False)
	docstring: str = f"{data.summary.description}"
	if data.summary.AIgenerated:
		docstring += '\n\n' + paragraph.fill('(AI generated docstring)')
	if data.uncategorized:
		docstring += '\n\n' + '\n\n'.join(map(paragraph.fill, data.uncategorized.description.split('\n\n')))
# TODO type annotations and default values can usually be read from the signature. But some default values are in the logic,
# not the signature.
	if data.Parameters:
		docstring += '\n\n' + paragraph.fill('Parameters')
		docstring += '\n' + paragraph.fill('----------')
		for parameter, description in data.Parameters.items():
			docstring += '\n' + f"{parameter} : {description.subtitle}"
			docstring += '\n' + paragraphParameter.fill(description.description)
	if data.Returns:
		docstring += '\n\n' + paragraph.fill('Returns')
		docstring += '\n' + paragraph.fill('-------')
		for returnIdentifier, description in data.Returns.items():
			docstring += '\n' + f"{returnIdentifier} : {description.subtitle}"
			docstring += '\n' + paragraphParameter.fill(description.description)
	if data.categories:
		for category, description in data.categories.items():
			docstring += '\n\n' + paragraph.fill(category)
			docstring += '\n' + paragraph.fill(len(category) * '-')
			if category in {'Examples', 'References', 'See Also'}:
				docstring += '\n' + description.description
			else:
				docstring += '\n' + '\n\n'.join(map(paragraph.fill, description.description.split('\n\n')))
	return docstring
