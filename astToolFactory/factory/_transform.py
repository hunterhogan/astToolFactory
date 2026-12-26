from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstrings, docstringWarning
from astToolkit import Be, DOT, Grab, IfThis, Make, NodeChanger, NodeTourist, Then
from astToolkit.changeDef import extractClassDef, extractFunctionDef
from astToolkit.filesystem import parseLogicalPath2astModule, write_astModule
from collections.abc import Sequence
from hunterMakesPy import raiseIfNone
from typeshed_client import SearchContext
from typing import TYPE_CHECKING, TypeIs
import ast
import typeshed_client

if TYPE_CHECKING:
	from collections.abc import Callable, Mapping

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
	write_astModule(astModule, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension), settings=settingsManufacturing)

def make_ast_attributes(astModuleStub: ast.Module, annotationsUnpack: Mapping[str, ast.expr]) -> None:
	"""Transform typeshed's `_Attributes` into the `ast_attributes` classes and write them to `pathFilenamePreTransformed`.

	The function changes `astModuleStub`: the module that it writes holds the transformed `_Attributes` class.

	Parameters
	----------
	astModuleStub : ast.Module
		The parsed typeshed stub of `ast`, with `class _Attributes(TypedDict, Generic[_EndPositionT], total=False)` and the
		assignment of the `TypeVar` `_EndPositionT`.
	annotationsUnpack : Mapping[str, ast.expr]
		The annotation of each key that `ast_attributes_type_comment` adds to the keys of `ast_attributes`.
	"""
	identifierClassDefStub: str = '_Attributes'
	astClassDef: ast.ClassDef = raiseIfNone(extractClassDef(astModuleStub, identifierClassDefStub))

	ast_exprTypeVar: ast.expr = raiseIfNone(NodeTourist[ast.Subscript, ast.expr](IfThis.isSubscriptIdentifier('Generic'), DOT.slice
		).captureLastMatch(astClassDef))
	identifierTypeVar: str = raiseIfNone(NodeTourist[ast.Name, str](Be.Name, DOT.id).captureLastMatch(ast_exprTypeVar))

	findTypeVar: Callable[[ast.AST], TypeIs[ast.Assign]] = IfThis.isAssignAndTargets0Is(IfThis.isNameIdentifier(identifierTypeVar))
	listConstraints: list[ast.expr] = [*raiseIfNone(NodeTourist[ast.Assign, Sequence[ast.expr] | None](findTypeVar
		, NodeTourist[ast.Call, Sequence[ast.expr]](Be.Call.argsIs(Be.at(0, IfThis.isConstant_value(identifierTypeVar))), DOT.args).captureLastMatch
	).captureLastMatch(astModuleStub))[1:None]]
	ast_exprDefault: ast.expr | None = NodeTourist[ast.Assign, ast.expr | None](findTypeVar
		, NodeTourist[ast.keyword, ast.expr](IfThis.is_keywordIdentifier('default'), DOT.value).captureLastMatch
	).captureLastMatch(astModuleStub)

	Grab.andDoAllOf([
		NodeChanger(IfThis.isNameIdentifier('type_check_only'), Then.removeIt).visit
		, NodeChanger(IfThis.isSubscriptIdentifier('Generic'), Then.removeIt).visit
		, NodeChanger(Be.Name.idIs(IfThis.isIdentifier(identifierTypeVar))
			, Grab.idAttribute(Then.replaceWith(settingsManufacturing.identifiers['typeEndPosition']))).visit
		, Grab.nameAttribute(Then.replaceWith(settingsManufacturing.identifiers['ast_attributes']))
		, Grab.keywordsAttribute(Grab.index(0, Then.insertThisBelow([Make.keyword('closed', Make.Constant(value=True))])))
		, Grab.type_paramsAttribute(Then.replaceWith([Make.TypeVar(settingsManufacturing.identifiers['typeEndPosition']
			, bound=Make.Tuple(listConstraints), default_value=ast_exprDefault)]))
	])(astClassDef)

	astClassDef_type_comment: ast.ClassDef = Make.ClassDef(settingsManufacturing.identifiers['ast_attributes_type_comment']
		, bases=astClassDef.bases, list_keyword=astClassDef.keywords
		, body=[docstrings[settingsManufacturing.identifiers['types']][settingsManufacturing.identifiers['ast_attributes_type_comment']]
			, *astClassDef.body
			, *(Make.AnnAssign(Make.Name(identifier, Make.Store()), annotation) for identifier, annotation in annotationsUnpack.items())]
		, type_params=astClassDef.type_params)

	Grab.bodyAttribute([docstrings[settingsManufacturing.identifiers['types']][settingsManufacturing.identifiers['ast_attributes']]].__add__)(astClassDef)

	write_astModule(Make.Module([docstringWarning
			, Make.ImportFrom('__future__', [Make.alias('annotations')])
			, Make.ImportFrom('typing_extensions', [Make.alias('TypedDict')])
			, astClassDef
			, astClassDef_type_comment])
		, settingsManufacturing.pathFilenamePreTransformed, settings=settingsManufacturing)
