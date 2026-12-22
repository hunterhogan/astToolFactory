"""Manufacture the `ast` tool classes `Be`, `DOT`, `Grab`, and `Make`."""
from __future__ import annotations

from astToolFactory import (
	astASTastAttribute, astAttribute_builtins_str, astName_overload, astName_staticmethod, GuardIfThen, keywordKeywordArguments4Call,
	settingsManufacturing)
from astToolFactory.datacenter import (
	getElementsBe, getElementsDOT, getElementsGrab, getElementsMake, getElementsTypeAlias, getFieldTypesGrab)
from astToolFactory.documentation import docstrings, makeDocstringBe, makeDocstringDOT, makeDocstringGrab
from astToolFactory.factory._filesystem import _writeClass
from astToolFactory.factory._prefabricated import (
	FunctionDef_boolopJoinMethod, FunctionDef_join_boolop, FunctionDef_join_operator, FunctionDef_operatorJoinMethod, FunctionDefBe_at,
	FunctionDefGrab_andDoAllOf, FunctionDefGrab_index, ignoreAbstractClassWarning, keywordMake_Import_names, keywordMake_keyword_value,
	list_argMake_Import, list_argMake_keyword, listOverloads_keyword, typeVariables)
from astToolkit import Be, DOT, IfThis, Make, NodeChanger, Then
from astToolkit.ohWow import unjoinBinOP
from humpy_cytoolz import compose
from operator import itemgetter
from typing import TYPE_CHECKING
import ast

if TYPE_CHECKING:
	from collections.abc import Sequence
	from typing import Any

"""makeTool*
list4ClassDefBody
for customTuple in getElements*
	ast_stmt
	dictionaryGuardVersion
list4ModuleBody
writeClass

What if getElements* always returned the same dataclass with the same attributes, but not all
attributes were populated? Then, I could pass the dataclass around more easily.

ClassDefIdentifier, listFunctionDef_args, kwarg_annotationIdentifier, kwarg_annotation, defaults, classAs_astAttribute, overloadDefinition, listCall_keyword, guardVersion, versionMinorMinimum in getElementsMake
identifierTypeOfNode, list_ast_expr, attribute, guardVersion, versionMinorMinimum in getElementsGrab
identifierTypeOfNode, list_ast_expr, attribute, guardVersion, versionMinorMinimum, overloadDefinition in getElementsDOT
ClassDefIdentifier, classAs_astAttribute, listTupleAttributes, versionMinorMinimum in getElementsBe
"""

def _makeImportTypes(**keywordArguments: Any) -> ast.ImportFrom:
	"""Import each identifier that the types module defines in every supported Python version.

	(AI generated docstring)

	The writer removes the imports that the generated module does not use.
	"""
	boxOfIdentifiers: dict[str, None] = dict.fromkeys(('ast_ConstantValue', *typeVariables, *map(itemgetter(0)
		, filter(compose(settingsManufacturing.pythonMinimumVersionMinor.__ge__, itemgetter(3)), getElementsTypeAlias(**keywordArguments)))))
	return Make.ImportFrom(f"{settingsManufacturing.identifierPackage}.{settingsManufacturing.identifiers['types']}", list(map(Make.alias, boxOfIdentifiers)))

def _makeNestedGuardVersions(ast_stmt: ast.stmt, guardVersion: int, versionMinorMinimum: int, dictionaryGuardVersion: dict[int, GuardIfThen]) -> list[ast.stmt]:
	"""Construct version guard."""
	orElse: list[ast.stmt] = []
	if settingsManufacturing.pythonMinimumVersionMinor <= versionMinorMinimum:
		dictionaryGuardVersion[versionMinorMinimum] = GuardIfThen(
			test=Make.Compare(Make.Attribute(Make.Name("sys"), "version_info"), ops=[Make.GtE()]
				, comparators=[Make.Tuple([Make.Constant(3), Make.Constant(versionMinorMinimum)])])
			, body=[ast_stmt])
	else:
		orElse = [ast_stmt]

	if 1 < guardVersion:
		return []
	for guardIfThen in reversed(dictionaryGuardVersion.values()):
		orElse = [Make.If(guardIfThen['test'], guardIfThen['body'], orElse=orElse)]
	dictionaryGuardVersion.clear()
	return orElse

def _makeSimpleGuardVersion(list_ast_stmt: Sequence[ast.stmt], versionMinorMinimum: int) -> ast.stmt:
	return Make.If(Make.Compare(Make.Attribute(Make.Name("sys"), "version_info"), ops=[Make.GtE()]
			, comparators=[Make.Tuple([Make.Constant(3), Make.Constant(int(versionMinorMinimum))])])
		, body=list_ast_stmt)

def _makeInstance(ClassDefIdentifier: str, body: list[ast.stmt]) -> list[ast.stmt]:
	"""Construct a private class and its only instance, `ClassDefIdentifier`.

	Pyrefly ignores the return type of a class decorator from an installed package, such as `operator.call`, but pyrefly, ty, and
	Pylance all infer the type of an assigned instance. The docstring, which must be first in `body`, also follows the assignment,
	because an editor shows that docstring for the instance.
	"""
	return [Make.ClassDef(f'_{ClassDefIdentifier}', body=body)
		, Make.Assign([Make.Name(ClassDefIdentifier, Make.Store())], Make.Call(Make.Name(f'_{ClassDefIdentifier}')))
		, body[0]]

def makeToolBe(identifierToolClass: str, **keywordArguments: Any) -> None:
	"""Generate and write `class` `Be`."""
	list4ClassDefBody: list[ast.stmt] = [docstrings[settingsManufacturing.identifiers[identifierToolClass]][settingsManufacturing.identifiers[identifierToolClass]]
		, FunctionDefBe_at]

	for ClassDefIdentifier, versionMinorMinimum, classAs_astAttribute, listTupleAttributes in getElementsBe(identifierToolClass, **keywordArguments):
		astExprDocstring: ast.Expr = makeDocstringBe(ClassDefIdentifier, listTupleAttributes)
		if not listTupleAttributes:
			ast_stmt: ast.stmt = Make.FunctionDef(
				ClassDefIdentifier
				, Make.arguments(list_arg=[Make.arg("node", annotation=astASTastAttribute)])
				, body=[astExprDocstring
					, Make.Return(Make.Call(Make.Name("isinstance"), listParameters=[Make.Name("node"), classAs_astAttribute]))]
				, decorator_list=[astName_staticmethod]
				, returns=Make.Subscript(Make.Name("TypeIs"), slice=classAs_astAttribute))

			if versionMinorMinimum > settingsManufacturing.pythonMinimumVersionMinor:
				ast_stmt = _makeSimpleGuardVersion([ast_stmt], versionMinorMinimum)

			list4ClassDefBody.append(ast_stmt)
		else:
			list4subClassDefBody: list[ast.stmt] = [astExprDocstring
				, Make.FunctionDef("__call__"
				, Make.arguments(list_arg=[Make.arg("self"), Make.arg("node", annotation=astASTastAttribute)])
				, body=[Make.Return(Make.Call(Make.Name("isinstance"), listParameters=[Make.Name("node"), classAs_astAttribute]))]
				, returns=Make.Subscript(Make.Name("TypeIs"), slice=classAs_astAttribute))]

			for attribute, _type_ast_expr, versionMinorMinimumAttribute in listTupleAttributes:
				ast_stmt = Make.FunctionDef(attribute + "Is"
					, Make.arguments(list_arg=[Make.arg("attributeCondition", annotation=Make.Subscript(Make.Name("Callable"), slice=Make.Tuple([Make.List([Make.Name('Any')]), Make.Name("bool")])))])
					, body=[Make.FunctionDef("workhorse"
							, Make.arguments(list_arg=[Make.arg("node", annotation=astASTastAttribute)])
							, body=[Make.Return(Make.BoolOp(Make.And(), values=[Make.Call(Make.Name("isinstance"), listParameters=[Make.Name("node"), classAs_astAttribute]), Make.Call(Make.Name("attributeCondition"), listParameters=[Make.Attribute(Make.Name("node"), attribute)])]))]
							, returns=Make.Subscript(Make.Name("TypeIs"), slice=classAs_astAttribute))
						, Make.Return(Make.Name("workhorse"))]
					, decorator_list=[astName_staticmethod]
					, returns=Make.Subscript(Make.Name("Callable"), slice=Make.Tuple([Make.List([astASTastAttribute]), Make.Subscript(Make.Name("TypeIs"), slice=classAs_astAttribute)])))
				if versionMinorMinimumAttribute > settingsManufacturing.pythonMinimumVersionMinor:
					ast_stmt = _makeSimpleGuardVersion([ast_stmt], versionMinorMinimumAttribute)
				list4subClassDefBody.append(ast_stmt)

			list_ast_stmt: list[ast.stmt] = _makeInstance(ClassDefIdentifier, list4subClassDefBody)

			if versionMinorMinimum > settingsManufacturing.pythonMinimumVersionMinor:
				list_ast_stmt = [_makeSimpleGuardVersion(list_ast_stmt, versionMinorMinimum)]

			list4ClassDefBody.extend(list_ast_stmt)

	list4ModuleBody: list[ast.stmt] = [
		Make.ImportFrom('typing', [Make.alias('TYPE_CHECKING')]),
		Make.Import("ast"),
		Make.Import("sys"),
		Make.If(Make.Name('TYPE_CHECKING'), body=[
			Make.ImportFrom('collections.abc', [Make.alias('Callable'), Make.alias('Sequence')]),
			Make.ImportFrom('typing', [Make.alias('Any')]),
			Make.ImportFrom('typing_extensions', [Make.alias('TypeIs')]),
		]),
	]

	_writeClass(identifierToolClass, list4ClassDefBody, list4ModuleBody)

def makeToolDOT(identifierToolClass: str, **keywordArguments: Any) -> None:
	"""Generate and write the `DOT` tool class.

	Parameters
	----------
	identifierToolClass : str
		Name of the tool class to generate.
	**keywordArguments : Any
		Override `ManufacturedPackageSettings`.
	"""
	list4ClassDefBody: list[ast.stmt] = [docstrings[settingsManufacturing.identifiers[identifierToolClass]][settingsManufacturing.identifiers[identifierToolClass]]]
	dictionaryGuardVersion: dict[int, GuardIfThen] = {}
	list4TypeCheckingBody: list[ast.stmt] = [
		_makeImportTypes(**keywordArguments),
		Make.ImportFrom('collections.abc', [Make.alias('Sequence')]),
		Make.Import('ast'),
		Make.Import('builtins'),  # https://github.com/python/cpython/issues/143661
	]
	elementsTypeAlias: list[tuple[str, list[ast.expr], int, int]] = getElementsTypeAlias(**keywordArguments)
	lookupTypeAlias: dict[tuple[str, int], list[ast.expr]] = dict(zip(map(itemgetter(0, 3), elementsTypeAlias), map(itemgetter(1), elementsTypeAlias), strict=True))
	lookupReturnsOverload: dict[str, tuple[ast.expr, list[ast.expr]]] = {}

	for identifierTypeOfNode, overloadDefinition, attribute, list_ast_expr, guardVersion, versionMinorMinimum in getElementsDOT(identifierToolClass, **keywordArguments):
		boxOf_ast_exprMember: list[ast.expr] = lookupTypeAlias[identifierTypeOfNode, versionMinorMinimum]
		if versionMinorMinimum > settingsManufacturing.pythonMinimumVersionMinor:
			list4TypeCheckingBody.append(_makeSimpleGuardVersion([
				Make.ImportFrom(f"{settingsManufacturing.identifierPackage}.{settingsManufacturing.identifiers['types']}", [Make.alias(identifierTypeOfNode)])
			], versionMinorMinimum))
		decorator_list: list[ast.expr] = [astName_staticmethod]

# python/cpython#143661
		listOfNonIssues: list[ast.expr] = list_ast_expr.copy()
		list_ast_expr.clear()
		for shadowingIsNotAnIssue in listOfNonIssues:
			NodeChanger(
				IfThis.isNameIdentifier('str')
				, doThat=Then.replaceWith(astAttribute_builtins_str)
			).visit(shadowingIsNotAnIssue)
# TODO Investigate if `NodeChanger` will NOT replace a node if the "match" is the _entire_ node.
			if ast.unparse(shadowingIsNotAnIssue) == 'str':
				shadowingIsNotAnIssue: ast.expr = astAttribute_builtins_str

			list_ast_expr.append(shadowingIsNotAnIssue)
		del listOfNonIssues

		if overloadDefinition:
			decorator_list.append(astName_overload)
			lookupReturnsOverload[identifierTypeOfNode] = (list_ast_expr[0], boxOf_ast_exprMember)
			body: list[ast.stmt] = [makeDocstringDOT(attribute, [lookupReturnsOverload[identifierTypeOfNode]], overloaded=True)]
		else:
			boxOfReturnsOverload: list[tuple[ast.expr, list[ast.expr]]] = list(map(lookupReturnsOverload.__getitem__
				, map(DOT.id, filter(Be.Name, boxOf_ast_exprMember))))
			body = [makeDocstringDOT(attribute, boxOfReturnsOverload or [(Make.BitOr.join(list_ast_expr), boxOf_ast_exprMember)]
				, overloaded=bool(boxOfReturnsOverload))
				, Make.Return(Make.Attribute(Make.Name("node"), attribute))]
			workbench: list[ast.expr] = list_ast_expr.copy()
			list_ast_expr.clear()
			caseInsensitiveSort: list[str] = []
			while workbench:
				ast_expr: ast.expr = workbench.pop()
				if isinstance(ast_expr, ast.BinOp):
					workbench.extend(unjoinBinOP(ast_expr, ast.BitOr))
				else:
					checkMe: str = str(ast.unparse(ast_expr)).lower()
					if checkMe not in caseInsensitiveSort:
						index: int = len([item for item in caseInsensitiveSort if item <= checkMe])
						caseInsensitiveSort.insert(index, checkMe)
						list_ast_expr.insert(index, ast_expr)

		ast_stmt: ast.stmt = Make.FunctionDef(attribute
				, Make.arguments(list_arg=[Make.arg("node", annotation=Make.Name(identifierTypeOfNode))])
				, body=body
				, decorator_list=decorator_list
				, returns=Make.BitOr.join(list_ast_expr)
		)

		if guardVersion:
			list4ClassDefBody.extend(_makeNestedGuardVersions(ast_stmt, guardVersion, versionMinorMinimum, dictionaryGuardVersion))
		else:
			list4ClassDefBody.append(ast_stmt)

	list4ModuleBody: list[ast.stmt] = [
		Make.ImportFrom('typing', [Make.alias('overload'), Make.alias('TYPE_CHECKING')]),
		Make.Import('sys'),
		Make.If(Make.Name('TYPE_CHECKING'), body=list4TypeCheckingBody),
	]

	_writeClass(identifierToolClass, list4ClassDefBody, list4ModuleBody)

def makeToolGrab(identifierToolClass: str, **keywordArguments: Any) -> None:
	"""Generate and write `class` `Grab`.

	Parameters
	----------
	identifierToolClass : str
		Name of the tool class to generate.
	**keywordArguments : Any
		Override `ManufacturedPackageSettings`.
	"""
	list4ClassDefBody: list[ast.stmt] = [
		docstrings[settingsManufacturing.identifiers[identifierToolClass]][settingsManufacturing.identifiers[identifierToolClass]]
		, FunctionDefGrab_andDoAllOf
		, FunctionDefGrab_index
		]
	dictionaryGuardVersion: dict[int, GuardIfThen] = {}
	list4TypeCheckingBody: list[ast.stmt] = [
		_makeImportTypes(**keywordArguments),
		Make.ImportFrom('collections.abc', [Make.alias('Callable'), Make.alias('Sequence')]),
		Make.ImportFrom('typing', [Make.alias('Any')]),
		Make.Import('ast'),
	]
	lookupFieldTypes = getFieldTypesGrab(**keywordArguments)

	for identifierTypeOfNode, list_ast_expr, attribute, guardVersion, versionMinorMinimum in getElementsGrab(
		identifierToolClass, **keywordArguments
	):
		if versionMinorMinimum > settingsManufacturing.pythonMinimumVersionMinor:
			list4TypeCheckingBody.append(_makeSimpleGuardVersion([
				Make.ImportFrom(f"{settingsManufacturing.identifierPackage}.{settingsManufacturing.identifiers['types']}", [Make.alias(identifierTypeOfNode)])
			], versionMinorMinimum))
		astNameTypeOfNode: ast.Name = Make.Name(identifierTypeOfNode)
		ast_exprReturns: ast.expr = Make.Subscript(Make.Name("Callable"), Make.Tuple([Make.List([astNameTypeOfNode]), astNameTypeOfNode]))

		type_params: list[ast.type_param] | None = None

		ast_stmt: ast.stmt = Make.FunctionDef(attribute + "Attribute"
			, Make.arguments(list_arg=[Make.arg("action", annotation=Make.BitOr.join([Make.Subscript(Make.Name("Callable"), Make.Tuple([Make.List([ast_expr]), ast_expr])) for ast_expr in list_ast_expr]))])
			, body=[makeDocstringGrab(attribute, ast_exprReturns, lookupFieldTypes[attribute, versionMinorMinimum])
				, Make.FunctionDef("workhorse"
				, Make.arguments(list_arg=[Make.arg("node", annotation=astNameTypeOfNode)])
				, body=[Make.Assign([Make.Attribute(Make.Name("node"), attribute, Make.Store())]
						, Make.Call(Make.Name("action"), listParameters=[Make.Attribute(Make.Name("node"), attribute)]))
					, Make.Return(Make.Name("node"))]
				, returns=astNameTypeOfNode)
				, Make.Return(Make.Name("workhorse"))]
			, decorator_list=[astName_staticmethod]
			, returns=ast_exprReturns
			, type_params=type_params)

		if guardVersion:
			list4ClassDefBody.extend(_makeNestedGuardVersions(ast_stmt, guardVersion, versionMinorMinimum, dictionaryGuardVersion))
		else:
			list4ClassDefBody.append(ast_stmt)

	list4ModuleBody: list[ast.stmt] = [
		Make.ImportFrom('typing', [Make.alias('TYPE_CHECKING')]),
		Make.Import('sys'),
		Make.If(Make.Name('TYPE_CHECKING'), body=list4TypeCheckingBody),
	]

	_writeClass(identifierToolClass, list4ClassDefBody, list4ModuleBody)

def makeToolMake(identifierToolClass: str, **keywordArguments: Any) -> None:
	"""Generate and write `class` `Make`.

	Parameters
	----------
	identifierToolClass : str
		Name of the tool class to generate.
	**keywordArguments : Any
		Override `ManufacturedPackageSettings`.
	"""
	list4ModuleBody: list[ast.stmt] = [
		Make.ImportFrom('typing', [Make.alias('TYPE_CHECKING')])
		, Make.Import("ast")
		, Make.Import("warnings")
	]
	dictionaryGuardVersion: dict[int, GuardIfThen] = {}
	list4TypeCheckingBody: list[ast.stmt] = [
		Make.ImportFrom('collections.abc', [Make.alias('Iterable'), Make.alias('Sequence')])
		, Make.ImportFrom('hunterMakesPy', [Make.alias('identifierDotAttribute')])
		, Make.ImportFrom('typing', [Make.alias('Any'), Make.alias('Unpack')])
		, Make.Import("builtins")  # https://github.com/python/cpython/issues/143661
		, Make.ImportFrom(f"{settingsManufacturing.identifierPackage}.{settingsManufacturing.identifiers['types']}", [Make.alias('ast_ConstantValue'), Make.alias('ast_attributes')])
	]

	list4ClassDefBody: list[ast.stmt] = [
		docstrings[identifierToolClass][identifierToolClass]
		, FunctionDef_boolopJoinMethod
		, FunctionDef_operatorJoinMethod]

	for (ClassDefIdentifier, listFunctionDef_args, kwarg_annotationIdentifier, kwarg_annotation, defaults, classAs_astAttribute, overloadDefinition,
		listCall_keyword, guardVersion, versionMinorMinimum) in getElementsMake(identifierToolClass, **keywordArguments):
		# Bypass the manufacture of the tool by using a prefabricated tool from the annex.
		if ClassDefIdentifier in [subclass.__name__ for subclass in ast.boolop.__subclasses__()]:
			FunctionDef_join: ast.stmt | None = FunctionDef_join_boolop
		elif ClassDefIdentifier in [subclass.__name__ for subclass in ast.operator.__subclasses__()]:
			FunctionDef_join = FunctionDef_join_operator
		else:
			FunctionDef_join = None

		if FunctionDef_join is not None:
			list4ClassDefBody.extend(_makeInstance(ClassDefIdentifier
				, [docstrings[identifierToolClass][ClassDefIdentifier]
					, Make.Assign([Make.Name('__call__', Make.Store())], classAs_astAttribute)
					, FunctionDef_join]))
			continue
		if ClassDefIdentifier == "keyword":
			list4ClassDefBody.extend(listOverloads_keyword)
			list4ModuleBody.append(Make.ImportFrom("typing", [Make.alias("cast"), Make.alias("overload")]))

		if kwarg_annotation is not None:
			listCall_keyword.append(keywordKeywordArguments4Call)
			list4TypeCheckingBody.append(Make.ImportFrom(f"{settingsManufacturing.identifierPackage}.{settingsManufacturing.identifiers['types']}", [Make.alias(kwarg_annotationIdentifier)]))
			kwarg: ast.arg | None = Make.arg(settingsManufacturing.keywordArgumentsIdentifier
				, annotation=Make.Subscript(Make.Name("Unpack"), slice=kwarg_annotation))
		else:
			kwarg = None
		decorator_list: list[ast.expr] = [astName_staticmethod]

		# For now, all `overloadDefinition` are `False` because overload is handled above.
		if overloadDefinition:
			decorator_list.append(astName_overload)
			body: list[ast.stmt] = [Make.Expr(Make.Constant(value=...))]
		else:
			if ClassDefIdentifier == "Import":
				# Replace the manufactured `names` parameter with the prefabricated `dotModule` and `asName`; keep the other manufactured parameters.
				listFunctionDef_args = [*list_argMake_Import, *listFunctionDef_args[1:None]]
				defaults = [Make.Constant(None), *defaults[1:None]]
				listCall_keyword = [keywordMake_Import_names, *listCall_keyword[1:None]]
			if ClassDefIdentifier == "keyword":
				listFunctionDef_args = list_argMake_keyword
				defaults = [Make.Constant(None), Make.Constant(None)]
				listCall_keyword = [listCall_keyword[0], keywordMake_keyword_value, *listCall_keyword[2:None]]
			body = [docstrings[settingsManufacturing.identifiers[identifierToolClass]][ClassDefIdentifier]
				, Make.Return(Make.Call(classAs_astAttribute, list_keyword=listCall_keyword))]

		ast_stmt: ast.stmt = Make.FunctionDef(ClassDefIdentifier
			, Make.arguments(list_arg=listFunctionDef_args, kwarg=kwarg, defaults=defaults)
			, body=body
			, decorator_list=decorator_list
			, returns=classAs_astAttribute)

		if guardVersion:
			list4ClassDefBody.extend(_makeNestedGuardVersions(ast_stmt, guardVersion, versionMinorMinimum, dictionaryGuardVersion))
			list4ModuleBody.append(Make.Import("sys"))
		else:
			list4ClassDefBody.append(ast_stmt)

	_writeClass(identifierToolClass, list4ClassDefBody, [
		*list4ModuleBody,
		Make.If(Make.Name('TYPE_CHECKING'), body=list4TypeCheckingBody),
		ignoreAbstractClassWarning,
	])
