from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolkit import Be, Grab, IfThis, Make, NodeChanger, NodeTourist, Then
from astToolkit.changeDef import extractFunctionDef
from astToolkit.filesystem import parseLogicalPath2astModule, write_astModule
from hunterMakesPy import raiseIfNone
from typeshed_client import SearchContext
from typing import TYPE_CHECKING
import typeshed_client

if TYPE_CHECKING:
	import ast

def makeToolDump(identifierModule: str = '_tool_dump') -> None:
	"""Transform ast.dump to print full attribute names, all empty items, and not default context."""
	astModule: ast.Module = parseLogicalPath2astModule('ast')
	astFunctionDef: ast.FunctionDef = raiseIfNone(extractFunctionDef(astModule, 'dump'))

	search_context: SearchContext = typeshed_client.get_search_context(typeshed=settingsManufacturing.pathRoot_typeshed)
	astModuleTypeshed: ast.Module = raiseIfNone(typeshed_client.get_stub_ast('ast', search_context=search_context))

	nodeTouristFunctionDef: NodeTourist[ast.FunctionDef, ast.FunctionDef] = NodeTourist(Be.FunctionDef, Then.extractIt)
	NodeChanger(Be.If.bodyIs(Be.at(0, IfThis.isFunctionDefIdentifier('dump')))
			, NodeChanger(Be.If.testIs(Be.Compare.comparatorsIs(Be.at(0, Be.Tuple.eltsIs(Be.at(1, IfThis.isConstant_value(15))))))
				, Grab.bodyAttribute(Grab.index(0, nodeTouristFunctionDef.captureLastMatch))).visit
		).visit(astModuleTypeshed)
	astFunctionDef_dump: ast.FunctionDef = raiseIfNone(nodeTouristFunctionDef.nodeCaptured)

	NodeChanger(IfThis.isFunctionDefIdentifier('dump'), Grab.andDoAllOf([
			Grab.argsAttribute(Then.replaceWith(astFunctionDef_dump.args))
			, Grab.returnsAttribute(Then.replaceWith(astFunctionDef_dump.returns))
		])).visit(astFunctionDef)

	NodeChanger(IfThis.isNameIdentifier('AST'), Then.replaceWith(Make.Attribute(Make.Name('ast'), 'AST'))).visit(astFunctionDef)

	NodeChanger(Be.FormattedValue.valueIs(IfThis.isAttributeNamespaceIdentifier('cls', '__name__'))
		, Then.insertThisAbove([Make.Constant('ast.')])).visit(astFunctionDef)

	NodeChanger(Be.For.iterIs(IfThis.isAttributeNamespaceIdentifier('node', '_fields'))
			, NodeChanger(Be.If.testIs(Be.BoolOp.opIs(Be.And))
				, NodeChanger(Be.BoolOp, Grab.valuesAttribute([Make.UnaryOp(Make.Not(), Make.Name('show_empty'))].__add__)).visit).visit
		).visit(astFunctionDef)

	NodeChanger(Be.If.testIs(IfThis.isAllOf(
			IfThis.isCallIdentifier('isinstance'), Be.Call.argsIs(Be.at(1, IfThis.isNameIdentifier('Load')))))
		, Then.removeIt).visit(astFunctionDef)

	astAssign: ast.Assign = raiseIfNone(NodeTourist(
		Be.Assign.valueIs(Be.Attribute.valueIs(IfThis.isCallIdentifier('get_theme')))
		, Then.extractIt).captureLastMatch(astFunctionDef))
	NodeChanger(Be.Assign.valueIs(Be.Attribute.valueIs(IfThis.isCallIdentifier('get_theme')))
		, Then.replaceWith(Make.If(
			Make.Compare(Make.Attribute(Make.Name('sys'), 'version_info'), [Make.GtE()]
				, [Make.Tuple([Make.Constant(3), Make.Constant(15)])])
			, body=[astAssign]
			, orElse=[Make.Assign(astAssign.targets, Make.Call(Make.Call(Make.Name('type'), [
				Make.Constant('ThemeNoColor'), Make.Tuple()
				, Make.Dict([Make.Constant('__getattribute__')], [
					#=SIN= lambda.
					Make.Lambda(Make.arguments(list_arg=[Make.arg('self'), Make.arg('name')]), Make.Constant(''))])
			])))]
		))).visit(astFunctionDef)

	astModule.body = [Make.ImportFrom('__future__', [Make.alias('annotations')]), Make.Import('ast'), Make.Import('sys'), astFunctionDef]
	write_astModule(astModule, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension))
