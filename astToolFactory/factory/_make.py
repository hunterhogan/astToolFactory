"""Manufacture the `ast` types module."""
from __future__ import annotations

from astToolFactory import GuardIfThen, settingsManufacturing
from astToolFactory.datacenter import getElementsTypeAlias
from astToolFactory.documentation import docstringWarning
from astToolFactory.factory._prefabricated import listHandmade_astTypes
from astToolFactory.factory._tools import _makeNestedGuardVersions
from astToolkit import Be, DOT, IfThis, Make, NodeTourist
from astToolkit.filesystem import parsePathFilename2astModule, write_astModule
from hunterMakesPy import raiseIfNone
from typing import TYPE_CHECKING
import typeshed_client

if TYPE_CHECKING:
	from typing import Any
	import ast

def make_astTypes(identifierModule: str, **keywordArguments: Any) -> None:
	"""Generate and write the `ast` types module.

	Parameters
	----------
	identifierModule : str
		The logical identifier of the `ast` types module.
	**keywordArguments : Any
		Override `ManufacturedPackageSettings`.
	"""
	astModuleStub: ast.Module = parsePathFilename2astModule(raiseIfNone(typeshed_client.get_stub_file('ast'
		, search_context=typeshed_client.get_search_context(typeshed=settingsManufacturing.pathRoot_typeshed))))
	ast_expr: ast.expr = raiseIfNone(NodeTourist(
		Be.AnnAssign.targetIs(IfThis.isNameIdentifier('_ConstantValue')), DOT.value
	).captureLastMatch(astModuleStub))
	list4ModuleBody: list[ast.stmt] = []
	dictionaryGuardVersion: dict[int, GuardIfThen] = {}
	list4ModuleImports: list[ast.stmt] = [
		Make.ImportFrom('__future__', [Make.alias('annotations')])
		, Make.ImportFrom("types", [Make.alias("EllipsisType")])
		, Make.ImportFrom("typing", [Make.alias("Any"), Make.alias("TypeAlias", "typing_TypeAlias"), Make.alias("TypeVar", "typing_TypeVar")])
		, Make.ImportFrom("typing_extensions", [Make.alias("TypedDict")])
		, Make.Import("ast")
		, Make.Import("sys")
	]

	for identifierTypeAlias, list4TypeAlias_value, guardVersion, versionMinorMinimum in getElementsTypeAlias(**keywordArguments):
		ast_stmt: ast.stmt = Make.TypeAlias(Make.Name(identifierTypeAlias, Make.Store()), type_params=[], value=Make.BitOr.join(list4TypeAlias_value))

		if guardVersion:
			list4ModuleBody.extend(_makeNestedGuardVersions(ast_stmt, guardVersion, versionMinorMinimum, dictionaryGuardVersion))
		else:
			list4ModuleBody.append(ast_stmt)

	astModule: ast.Module = Make.Module([
		docstringWarning
		, *list4ModuleImports
		, Make.TypeAlias(Make.Name('ast_ConstantValue', Make.Store()), type_params=[], value=ast_expr)
		, *listHandmade_astTypes
		, *filter(Be.ClassDef, parsePathFilename2astModule(settingsManufacturing.pathFilenamePreTransformed).body)
		, *list4ModuleBody])

	write_astModule(astModule, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension), settings=settingsManufacturing)
