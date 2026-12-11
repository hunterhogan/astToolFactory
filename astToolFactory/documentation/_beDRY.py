from __future__ import annotations

from astToolkit import Make
from collections import defaultdict
from typing import TYPE_CHECKING
import textwrap

if TYPE_CHECKING:
	from astToolFactory.documentation._dataBaskets import Docstring
	import ast

docstrings: dict[str, dict[str, ast.Expr]] = defaultdict(lambda: defaultdict(lambda: Make.Expr(Make.Constant(''))))

docstringWarning: ast.Expr = Make.Expr(Make.Constant("""Automatically generated file, so changes may be overwritten."""))

def make1docstring(data: Docstring, ImaIndent: str = ' ' * 4, firstIndent: int = 0, lineWidth: int = 120) -> str:
	"""Make a docstring from a Docstring dataclass."""
	indentTo: str = ImaIndent * firstIndent
	lineWidth -= len(indentTo)
	paragraph = textwrap.TextWrapper(width=lineWidth
		, expand_tabs=True, tabsize=4, break_long_words=False, break_on_hyphens=False)
	paragraphParameter = textwrap.TextWrapper(width=lineWidth, initial_indent=ImaIndent
		, subsequent_indent=ImaIndent, expand_tabs=True, tabsize=4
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
	if len(docstring.splitlines()) > 1:
		summary, _, description = docstring.partition('\n')
		docstring = summary + '\n' + textwrap.indent(description, indentTo) + '\n' + indentTo
	return docstring
