"""Automatically generated file, so changes may be overwritten."""

from __future__ import annotations

from typing_extensions import TypedDict

class ast_attributes[形intOrNone: (int, int | None) = int | None](TypedDict, total=False, closed=True):
	"""Optional source positions for an `ast.AST` node.

	(AI generated docstring)

	You can annotate `**keywordArguments` of a `Make` method with `Unpack[ast_attributes]` so that the
	method accepts the source positions of the node that it makes. Every key is optional. `lineno` and
	`end_lineno` are 1-based line numbers, and `col_offset` and `end_col_offset` are 0-based UTF-8
	byte offsets. Most `ast.expr` and `ast.stmt` subclasses, `ast.alias`, `ast.excepthandler`, and
	`ast.keyword` use `ast_attributes`.

	The type parameter `形intOrNone` is the type of `end_lineno` and `end_col_offset`, and its default
	is `int | None`, so `end_lineno` and `end_col_offset` may be `None`. `ast.pattern`,
	`ast.type_param`, their subclasses, and `ast.TypeAlias` use `ast_attributes[int]`, so their
	`end_lineno` and `end_col_offset` cannot be `None`.
	"""

	lineno: int
	col_offset: int
	end_lineno: 形intOrNone
	end_col_offset: 形intOrNone

class ast_attributes_type_comment[形intOrNone: (int, int | None) = int | None](TypedDict, total=False, closed=True):
	"""Optional source positions and `type_comment` for an `ast.AST` node that accepts a type comment.

	(AI generated docstring)

	You can annotate `**keywordArguments` of a `Make` method with
	`Unpack[ast_attributes_type_comment]` so that the method accepts the source positions and the type
	comment of the node that it makes. Every key is optional. `lineno`, `col_offset`, `end_lineno`,
	`end_col_offset`, and the type parameter `形intOrNone` have the same meaning as in
	`ast_attributes`. `type_comment` is the text after `# type:` in a type comment, or `None`.
	`ast.arg`, `ast.Assign`, `ast.AsyncFor`, `ast.AsyncFunctionDef`, `ast.AsyncWith`, `ast.For`,
	`ast.FunctionDef`, and `ast.With` use `ast_attributes_type_comment`.
	"""

	lineno: int
	col_offset: int
	end_lineno: 形intOrNone
	end_col_offset: 形intOrNone
	type_comment: str | None
