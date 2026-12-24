from __future__ import annotations

from hunterMakesPy import identifierDotAttribute, raiseIfNone
from itertools import chain
from typing import TYPE_CHECKING
import ast

if TYPE_CHECKING:
	from astToolFactory.documentation._theTypes import astClassData

dictionary_astClasses: dict[str, astClassData] = {}

for astClass in [
	aClass
	for aClass in [ast.AST, *chain(*(aSubclass.__subclasses__() for aSubclass in [ast.AST, *ast.AST.__subclasses__()]))]
	if issubclass(aClass, ast.AST)
]:
	identifierClass: str = str(astClass.__name__)
	identifierDotClass: identifierDotAttribute = f"`ast.{identifierClass}`"
	boxOfSubclasses: list[str] = sorted(
		[aSubclass.__name__ for aSubclass in astClass.__subclasses__() if issubclass(aSubclass, ast.AST)]
		, key=lambda subclass: subclass.lower()
	)

	matchesClasses: list[identifierDotAttribute] = list(dict[identifierDotAttribute, None].fromkeys([identifierDotClass, *[f"`ast.{name}`" for name in boxOfSubclasses]]))
	parentClass: identifierDotAttribute = f"`ast.{raiseIfNone(raiseIfNone(astClass.__base__).__name__)}`"

	dictionary_astClasses[identifierClass] = {
		'identifierClass': identifierClass,
		'identifierDotClass': identifierDotClass,
		'matchesClasses': matchesClasses,
		'subclasses': boxOfSubclasses,
		'parentClass': parentClass,
	}
