"""Large blocks of 'pre-fabricated' static code added to manufactured AST tools."""
from __future__ import annotations

from astToolFactory import (
	astASTastAttribute, astName_classmethod, astName_overload, astName_staticmethod, astSubscriptUnpack_ast_attributes, dataTypeVariables,
	keywordKeywordArguments4Call, settingsManufacturing)
from astToolFactory.documentation import docstrings
from astToolkit import Make
import ast

#======== `Be` =======================================================================
FunctionDefBe_at: ast.stmt = Make.FunctionDef('at'
	, Make.arguments(list_arg=[Make.arg('index', annotation=Make.Name('int')), Make.arg('predicate', annotation=Make.Subscript(Make.Name('Callable')
				, Make.Tuple([Make.List([astASTastAttribute]), Make.Name('bool')])))])
	, body=[Make.FunctionDef('workhorse'
			, Make.arguments(list_arg=[Make.arg('node', annotation=Make.Subscript(Make.Name('Sequence'), astASTastAttribute))])
			, body=[Make.Return(Make.Call(Make.Name('predicate'), listParameters=[Make.Subscript(Make.Name('node'), Make.Name('index'))]))]
			, returns=Make.Name('bool'))
		, Make.Return(Make.Name('workhorse'))]
	, decorator_list=[astName_staticmethod]
	, returns=Make.Subscript(Make.Name('Callable')
		, Make.Tuple([Make.List([Make.Subscript(Make.Name('Sequence'), astASTastAttribute)]), Make.Name('bool')])))

#======== `Grab` =====================================================================
FunctionDefGrab_andDoAllOf: ast.stmt = Make.FunctionDef('andDoAllOf'
	, Make.arguments(list_arg=[Make.arg('listOfActions', Make.Subscript(Make.Name('Sequence'), Make.Subscript(Make.Name('Callable'), Make.Tuple([Make.List([Make.Name('Any')]), Make.Name('Any')]))))])
	, body=[Make.FunctionDef('workhorse'
			, Make.arguments(list_arg=[Make.arg('node', Make.Name('个'))])
			, body=[Make.For(Make.Name('action', Make.Store()), iter=Make.Name('listOfActions')
					, body=[Make.Assign([Make.Name('node', Make.Store())], value=Make.Call(Make.Name('action'), listParameters=[Make.Name('node')]))]), Make.Return(Make.Name('node'))]
			, returns=Make.Name('个')), Make.Return(Make.Name('workhorse'))]
	, decorator_list=[astName_staticmethod]
	, returns=Make.Subscript(Make.Name('Callable'), Make.Tuple([Make.List([Make.Name('个')]), Make.Name('个')])))

FunctionDefGrab_index: ast.stmt = Make.FunctionDef('index'
	, Make.arguments(posonlyargs=[Make.arg('at', Make.Name('int'))]
			, list_arg=[Make.arg('action', Make.Subscript(Make.Name('Callable'), Make.Tuple([Make.List([Make.Name('Any')]), Make.Name('Any')])))])
	, body=[Make.FunctionDef('workhorse'
			, Make.arguments(list_arg=[Make.arg('node', Make.Subscript(Make.Name('Sequence'), Make.Name('个')))])
			, body=[
				Make.Assign([Make.Name('node', context=Make.Store())], Make.Call(Make.Name('list'), [Make.Name('node')]))
				, Make.Assign([Make.Name('consequences', context=Make.Store())], Make.Call(Make.Name('action'), [Make.Subscript(Make.Name('node'), Make.Name('at'))]))
				, Make.If(Make.Compare(Make.Name('consequences'), [Make.Is()], [Make.Constant(None)])
					, body=[Make.Expr(Make.Call(Make.Attribute(Make.Name('node'), 'pop'), listParameters=[Make.Name('at')]))]
					, orElse=[Make.If(Make.Call(Make.Name('isinstance'), [Make.Name('consequences'), Make.Name('list')])
						, body=[Make.Assign([Make.Subscript(Make.Name('node')
									, Make.Slice(Make.Name('at'), Make.Or.join([Make.Add.join([Make.Name('at'), Make.Constant(1)]), Make.Constant(None)]))
									, context=Make.Store())]
								, value=Make.Name('consequences'))]
						, orElse=[Make.Assign([Make.Subscript(Make.Name('node'), Make.Name('at'), context=Make.Store())], Make.Name('consequences'))])])
				, Make.Return(Make.Name('node'))]
			, returns=Make.Subscript(Make.Name('list'), Make.Name('个'))), Make.Return(Make.Name('workhorse'))]
		, decorator_list=[astName_staticmethod]
		, returns=Make.Subscript(Make.Name('Callable')
			, Make.Tuple([Make.List([Make.Subscript(Make.Name('Sequence'), Make.Name('个'))]), Make.Subscript(Make.Name('list'), Make.Name('个'))])))

#======== `Make` =====================================================================
def makeFunctionDef_join(identifierContainer: str, identifierCallee: str, docstring: ast.Expr) -> ast.stmt:
	"""Make the `ast.FunctionDef` `.join` `@classmethod` for the `Make` classes that correspond to the `ast.boolop` and `ast.operator` subclasses.

	Parameters
	----------
	identifierContainer : str
		The type of container that will hold the `ast.expr` to be joined by the `@classmethod` (*i.e.*, 'Sequence', 'Iterable').
	identifierCallee : str
		The name of the `Make` method that joins the expressions.
	docstring : ast.Expr
		The docstring for the `.join` `@classmethod`.

	Returns
	-------
	astFunctionDef : ast.stmt
		The `ast.FunctionDef` `.join` `@classmethod`.

	"""
	return Make.FunctionDef('join'
		, Make.arguments(list_arg=[Make.arg('cls'), Make.arg('expressions', annotation=Make.Subscript(Make.Name(identifierContainer), slice=Make.Attribute(Make.Name('ast'), 'expr')))]
						, kwarg=Make.arg(settingsManufacturing.keywordArgumentsIdentifier, annotation=Make.Subscript(Make.Name('Unpack'), slice=Make.Name('ast_attributes'))))
		, body=[docstring
			, Make.Return(Make.Call(callee=Make.Attribute(Make.Name('Make'), identifierCallee)
				, listParameters=[Make.Attribute(Make.Name('cls'), '__call__'), Make.Name('expressions')]
				, list_keyword=[keywordKeywordArguments4Call]))]
		, decorator_list=[astName_classmethod]
		, returns=Make.Attribute(Make.Name('ast'), 'expr'))

FunctionDef_boolopJoinMethod: ast.stmt = Make.FunctionDef(settingsManufacturing.identifiers['boolopJoinMethod']
	, Make.arguments(list_arg=[Make.arg('ast_operator', annotation=Make.Subscript(Make.Name('type'), slice=Make.Attribute(Make.Name('ast'), 'boolop')))
			, Make.arg('expressions', annotation=Make.Subscript(Make.Name('Sequence'), slice=Make.Attribute(Make.Name('ast'), 'expr')))
			]
		, kwarg=Make.arg(settingsManufacturing.keywordArgumentsIdentifier, annotation=Make.Subscript(Make.Name('Unpack'), slice=Make.Name('ast_attributes')))
	)
	, body=[docstrings[settingsManufacturing.identifiers['Make']][settingsManufacturing.identifiers['boolopJoinMethod']]
		, Make.AnnAssign(Make.Name('listExpressions', Make.Store())
						, annotation=Make.Subscript(Make.Name('list'), slice=Make.Attribute(Make.Name('ast'), 'expr'))
						, value=Make.Call(Make.Name('list'), listParameters=[Make.Name('expressions')])
					)
		, Make.Match(subject=Make.Call(Make.Name('len'), listParameters=[Make.Name('listExpressions')])
					, cases=[Make.match_case(pattern=Make.MatchValue(Make.Constant(0))
								, body=[Make.Assign([Make.Name('expressionsJoined', Make.Store())], value=Make.Call(Make.Attribute(Make.Name('Make'), 'Constant'), listParameters=[Make.Constant('')], list_keyword=[keywordKeywordArguments4Call]))])
							, Make.match_case(pattern=Make.MatchValue(value=Make.Constant(1))
								, body=[Make.Assign([Make.Name('expressionsJoined', Make.Store())], value=Make.Subscript(Make.Name('listExpressions'), slice=Make.Constant(0)))])
							, Make.match_case(pattern=Make.MatchAs()
								, body=[Make.Assign([Make.Name('expressionsJoined', Make.Store())]
													, value=Make.Call(Make.Attribute(Make.Name('Make'), 'BoolOp')
															, listParameters=[Make.Call(Make.Name('ast_operator')), Make.Name('listExpressions')]
															, list_keyword=[keywordKeywordArguments4Call]))])])
		, Make.Return(Make.Name('expressionsJoined'))]
	, decorator_list=[astName_staticmethod]
	, returns=Make.BitOr.join([Make.Attribute(Make.Name('ast'), 'expr'), Make.Attribute(Make.Name('ast'), 'BoolOp')]))

FunctionDef_join_boolop: ast.stmt = makeFunctionDef_join('Sequence', settingsManufacturing.identifiers['boolopJoinMethod'], docstrings[settingsManufacturing.identifiers['Make']]['join_boolop'])
FunctionDef_join_operator: ast.stmt = makeFunctionDef_join('Iterable', settingsManufacturing.identifiers['operatorJoinMethod'], docstrings[settingsManufacturing.identifiers['Make']]['join_operator'])

FunctionDef_operatorJoinMethod: ast.stmt = Make.FunctionDef(settingsManufacturing.identifiers['operatorJoinMethod']
	, Make.arguments(list_arg=[Make.arg('ast_operator', annotation=Make.Subscript(Make.Name('type'), slice=Make.Attribute(Make.Name('ast'), 'operator')))
						, Make.arg('expressions', annotation=Make.Subscript(Make.Name('Iterable'), slice=Make.Attribute(Make.Name('ast'), 'expr')))]
					, kwarg=Make.arg(settingsManufacturing.keywordArgumentsIdentifier, annotation=Make.Subscript(Make.Name('Unpack'), slice=Make.Name('ast_attributes'))))
	, body=[docstrings[settingsManufacturing.identifiers['Make']][settingsManufacturing.identifiers['operatorJoinMethod']]
		, Make.AnnAssign(Make.Name('listExpressions', Make.Store()), annotation=Make.Subscript(Make.Name('list'), slice=Make.Attribute(Make.Name('ast'), 'expr'))
						, value=Make.Call(Make.Name('list'), listParameters=[Make.Name('expressions')]))
		, Make.If(Make.UnaryOp(Make.Not(), Make.Name('listExpressions'))
			, body=[Make.Expr(Make.Call(Make.Attribute(Make.Name('listExpressions'), 'append')
								, listParameters=[Make.Call(Make.Attribute(Make.Name('Make'), 'Constant')
										, listParameters=[Make.Constant('')], list_keyword=[keywordKeywordArguments4Call])]))])
		, Make.AnnAssign(Make.Name('expressionsJoined', Make.Store()), annotation=Make.Attribute(Make.Name('ast'), 'expr'), value=Make.Subscript(Make.Name('listExpressions'), slice=Make.Constant(0)))
		, Make.For(Make.Name('expression', Make.Store()), iter=Make.Subscript(Make.Name('listExpressions'), slice=Make.Slice(lower=Make.Constant(1)))
			, body=[Make.Assign([Make.Name('expressionsJoined', Make.Store())]
						, value=Make.Call(Make.Attribute(Make.Name('ast'), 'BinOp')
								, list_keyword=[Make.keyword('left', Make.Name('expressionsJoined'))
											, Make.keyword('op', Make.Call(Make.Name('ast_operator')))
											, Make.keyword('right', Make.Name('expression'))
											, keywordKeywordArguments4Call]))])
		, Make.Return(Make.Name('expressionsJoined'))]
	, decorator_list=[astName_staticmethod]
	, returns=Make.Attribute(Make.Name('ast'), 'expr'))

# `Make.Import` replaces the manufactured `names` parameter with `dotModule` and `asName`; "_tools.py" appends the other manufactured parameters, such as `is_lazy`.
list_argMake_Import: list[ast.arg] = [Make.arg('dotModule', annotation=Make.Name('identifierDotAttribute'))
		, Make.arg('asName', annotation=Make.BitOr.join([Make.Name('str'), Make.Constant(None)]))]
keywordMake_Import_names: ast.keyword = Make.keyword('names', Make.List([Make.Call(Make.Attribute(Make.Name('Make'), 'alias')
	, listParameters=[Make.Name('dotModule'), Make.Name('asName')])]))

ClassDefIdentifier: str = 'keyword'  # `ClassDefIdentifier` and not `FunctionDefIdentifier` to be consistent with `makeToolMake` in "_tools.py".
listOverloads_keyword: list[ast.stmt] = [
	Make.FunctionDef(ClassDefIdentifier
		, Make.arguments(list_arg=[Make.arg('Buffalo_buffalo_Buffalo_buffalo_buffalo_buffalo_Buffalo_buffalo'
					, annotation=Make.BitOr.join([Make.Name('str'), Make.Constant(None)]))
				, Make.arg('value', annotation=Make.Attribute(Make.Name('ast'), 'expr'))]
			, kwarg=Make.arg(settingsManufacturing.keywordArgumentsIdentifier, annotation=astSubscriptUnpack_ast_attributes))
		, body=[Make.Expr(value=Make.Constant(...))]
		, decorator_list=[astName_staticmethod, astName_overload]
		, returns=Make.Attribute(Make.Name('ast'), ClassDefIdentifier))
	, Make.FunctionDef(ClassDefIdentifier
		, Make.arguments(list_arg=[Make.arg('Buffalo_buffalo_Buffalo_buffalo_buffalo_buffalo_Buffalo_buffalo'
				, annotation=Make.BitOr.join([Make.Name('str'), Make.Constant(None)]))]
			, kwonlyargs=[Make.arg('value', annotation=Make.Attribute(Make.Name('ast'), 'expr'))]
			, kw_defaults=[None]
			, kwarg=Make.arg(settingsManufacturing.keywordArgumentsIdentifier, annotation=Make.Subscript(Make.Name('Unpack'), slice=Make.Name('ast_attributes')))
			, defaults=[Make.Constant(None)])
		, body=[Make.Expr(value=Make.Constant(...))]
		, decorator_list=[astName_staticmethod, astName_overload]
		, returns=Make.Attribute(Make.Name('ast'), ClassDefIdentifier))]
del ClassDefIdentifier

# The implementation of `Make.keyword` accepts both overloads: Python forbids a required `value` after the optional first parameter, so `value` gets a default, and `cast` restores the type that both overloads require.
list_argMake_keyword: list[ast.arg] = [Make.arg('Buffalo_buffalo_Buffalo_buffalo_buffalo_buffalo_Buffalo_buffalo'
		, annotation=Make.BitOr.join([Make.Name('str'), Make.Constant(None)]))
	, Make.arg('value', annotation=Make.BitOr.join([Make.Attribute(Make.Name('ast'), 'expr'), Make.Constant(None)]))]
keywordMake_keyword_value: ast.keyword = Make.keyword('value', Make.Call(Make.Name('cast'), listParameters=[Make.Constant('ast.expr'), Make.Name('value')]))

ignoreAbstractClassWarning: ast.Expr = Make.Expr(Make.Call(Make.Attribute(Make.Name('warnings'), attribute='filterwarnings'), listParameters=[Make.Constant('ignore')], list_keyword=[Make.keyword('category', value=Make.Name('DeprecationWarning')), Make.keyword('message', value=Make.Constant('Instantiating abstract AST node class*'))]))

#======== `theSSOT` =====================================================================
astModule_theSSOT: ast.Module = Make.Module([
	Make.ImportFrom('__future__', list_alias=[Make.alias('annotations')])
	, Make.ImportFrom('hunterMakesPy', list_alias=[Make.alias('PackageSettings')])
	, Make.Assign([Make.Name('identifierPackage', Make.Store())], value=Make.Constant('astToolkit'))
	, Make.Assign([Make.Name('packageSettings', Make.Store())]
		, value=Make.Call(Make.Name('PackageSettings')
			, list_keyword=[ast.keyword('identifierPackageFALLBACK', Make.Name('identifierPackage'))]))])

#======== `TypeAlias` =====================================================================
listHandmade_astTypes: list[ast.stmt] = [
	Make.TypeAlias(Make.Name('astASTattributes', Make.Store()), type_params=[]
		, value=Make.BitOr.join([astASTastAttribute, Make.Name('ast_ConstantValue'), Make.Subscript(Make.Name('list'), astASTastAttribute), Make.Subscript(Make.Name('list'), Make.BitOr.join([astASTastAttribute, Make.Constant(None)])), Make.Subscript(Make.Name('list'), Make.Name('str'))]))
]

typeVariables: dict[str, dataTypeVariables] = {
	'个': {'tuple_keyword': [('covariant', True)]},
	'归个': {'tuple_keyword': [('covariant', True)]},
	'文件': {'tuple_keyword': [('covariant', True)]},
	'文义': {'tuple_keyword': [('covariant', True)]}
}
for astSuperClass, identifierTypeVariable in settingsManufacturing.astSuperClasses.items():
	typeVariables[identifierTypeVariable] = {
		'bound': Make.Attribute(Make.Name('ast'), astSuperClass),
		'tuple_keyword': [('covariant', True)],
	}

for identifierTypeVariable, data in typeVariables.items():
	listParameters: list[ast.expr] = [Make.Constant(identifierTypeVariable)]
	if 'constraints' in data:
		listParameters.extend(data['constraints'])

	list_keyword: list[ast.keyword] = []
	if 'bound' in data:
		list_keyword.append(Make.keyword('bound', value=data['bound']))
	if 'tuple_keyword' in data:
		for Buffalo_buffalo_Buffalo_buffalo_buffalo_buffalo_Buffalo_buffalo, value in data['tuple_keyword']:
			list_keyword.append(Make.keyword(Buffalo_buffalo_Buffalo_buffalo_buffalo_buffalo_Buffalo_buffalo, value=Make.Constant(value)))
	if 'default_value' in data:
		list_keyword.append(Make.keyword('default_value', value=data['default_value']))

	# Create the TypeVar assignment
	listHandmade_astTypes.extend((Make.Assign([Make.Name(identifierTypeVariable, Make.Store())], value=Make.Call(Make.Name('typing_TypeVar'), listParameters=listParameters, list_keyword=list_keyword)), docstrings[settingsManufacturing.identifiers['types']][identifierTypeVariable]))

listHandmade_astTypes.extend([
	# TODO, a non-trivial automatic transformation from ast.pyi `TypedDict._Attributes` and `TypeVar._EndPositionT` to the following
	Make.ClassDef('_attributes', bases=[Make.Name('TypedDict')], list_keyword=[Make.keyword('total', value=Make.Constant(value=False))]
		, body=[Make.AnnAssign(Make.Name('lineno', Make.Store()), annotation=Make.Name('int'))
			, Make.AnnAssign(Make.Name('col_offset', Make.Store()), annotation=Make.Name('int'))
		]
	),
	Make.ClassDef('ast_attributes', bases=[Make.Name('_attributes')], list_keyword=[Make.keyword('total', value=Make.Constant(value=False)), Make.keyword('closed', value=Make.Constant(value=True))]
		, body=[docstrings[settingsManufacturing.identifiers['types']]['ast_attributes']
			, Make.AnnAssign(Make.Name('end_lineno', Make.Store()), annotation=Make.BitOr.join([Make.Name('int'), Make.Constant(None)]))
			, Make.AnnAssign(Make.Name('end_col_offset', Make.Store()), annotation=Make.BitOr.join([Make.Name('int'), Make.Constant(None)]))
		]
	),
	Make.ClassDef('ast_attributes_int', bases=[Make.Name('_attributes')], list_keyword=[Make.keyword('total', value=Make.Constant(value=False)), Make.keyword('closed', value=Make.Constant(value=True))]
		, body=[docstrings[settingsManufacturing.identifiers['types']]['ast_attributes_int']
			, Make.AnnAssign(Make.Name('end_lineno', Make.Store()), annotation=Make.Name('int'))
			, Make.AnnAssign(Make.Name('end_col_offset', Make.Store()), annotation=Make.Name('int'))
		]
	),
	Make.ClassDef('ast_attributes_type_comment', bases=[Make.Name('_attributes')], list_keyword=[Make.keyword('total', value=Make.Constant(value=False)), Make.keyword('closed', value=Make.Constant(value=True))]
		, body=[docstrings[settingsManufacturing.identifiers['types']]['ast_attributes_type_comment']
			, Make.AnnAssign(Make.Name('end_lineno', Make.Store()), annotation=Make.BitOr.join([Make.Name('int'), Make.Constant(None)]))
			, Make.AnnAssign(Make.Name('end_col_offset', Make.Store()), annotation=Make.BitOr.join([Make.Name('int'), Make.Constant(None)]))
			, Make.AnnAssign(Make.Name('type_comment', Make.Store()), annotation=Make.BitOr.join([Make.Name('str'), Make.Constant(None)]))
		]
	),
])
