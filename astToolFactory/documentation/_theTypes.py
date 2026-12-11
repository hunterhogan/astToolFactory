from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

if TYPE_CHECKING:
	from hunterMakesPy import identifierDotAttribute

class astClassData(TypedDict):
	"""Data about an AST class and its relationships."""

	identifierClass: str
	"""The class name, *e.g.*, 'FunctionDef'."""
	identifierDotClass: identifierDotAttribute
	"""The fully qualified class identifier with backticks, *e.g.*, '`ast.FunctionDef`'."""
	matchesClasses: list[identifierDotAttribute]
	"""List of class identifiers this class matches, including itself and subclasses with backticks."""
	subclasses: list[str]
	"""List of direct subclass names without backticks or module prefix."""
	parentClass: identifierDotAttribute
	"""The parent class identifier with backticks, *e.g.*, '`ast.stmt`'."""
