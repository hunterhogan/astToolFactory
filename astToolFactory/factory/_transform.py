from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolkit import Be, Grab, IfThis, Make, NodeChanger, Then
from astToolkit.changeDef import extractFunctionDef
from astToolkit.filesystem import parseLogicalPath2astModule, write_astModule
from hunterMakesPy import raiseIfNone
from typeshed_client import ImportedName, NameInfo, OverloadedName, SearchContext
from typing import TYPE_CHECKING
import typeshed_client

if TYPE_CHECKING:
	import ast

def makeToolDump(identifierModule: str = '_tool_dump') -> None:
	"""Transform ast.dump to print full attribute names, all empty items, and not default context."""
	astModule: ast.Module = parseLogicalPath2astModule('ast')
	astFunctionDef: ast.FunctionDef = raiseIfNone(extractFunctionDef(astModule, 'dump'))

	# search_context: SearchContext = typeshed_client.get_search_context(typeshed=settingsManufacturing.pathRoot_typeshed)
	# astFunctionDef_dump: ast.FunctionDef = raiseIfNone(extractFunctionDef(raiseIfNone(typeshed_client.get_stub_ast('ast', search_context=search_context)), 'dump'))
	# NodeChanger(IfThis.isFunctionDefIdentifier('dump'), Grab.andDoAllOf([
	# 	Grab.argsAttribute(Then.replaceWith(astFunctionDef_dump.args))
	# 	, Grab.returnsAttribute(Then.replaceWith(astFunctionDef_dump.returns))
	# ])).visit(astFunctionDef)

	NodeChanger(IfThis.isNameIdentifier('AST'), Then.replaceWith(Make.Attribute(Make.Name('ast'), 'AST'))).visit(astFunctionDef)

	NodeChanger(IfThis.astIs(Make.FormattedValue(Make.Attribute(Make.Name('cls'), '__name__'), -1))
		, Then.insertThisAbove([Make.Constant('ast.')])).visit(astFunctionDef)

	NodeChanger(Be.For.iterIs(IfThis.astIs(Make.Attribute(Make.Name('node'), '_fields')))
		, NodeChanger(Be.If.testIs(Be.BoolOp.opIs(Be.And))
			, NodeChanger(Be.BoolOp, Grab.valuesAttribute([
				Make.UnaryOp(Make.Not(), Make.Name('show_empty'))].__add__)).visit).visit
	).visit(astFunctionDef)

	NodeChanger(Be.If.testIs(IfThis.astIs(Make.Call(Make.Name('isinstance'), [Make.Name('value'), Make.Name('Load')])))
		, Then.removeIt).visit(astFunctionDef)

	astModule.body = [Make.ImportFrom('__future__', [Make.alias('annotations')]), Make.Import('ast'), astFunctionDef]
	write_astModule(astModule, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension))
