"""AST dataframe manufacturing assembly line.

(AI generated docstring)

This module is the executor for manufacturing the authoritative AST dataframe used by
`astToolFactory`. The public entry point `updateDataframe` builds a base dataframe from source
material, applies selector-based policy decisions from
`astToolFactory.datacenter._dataframeUpdateAnnex`, computes derived columns required for code
generation, aggregates per-class lists, and persists the final dataframe.

Selector-based updates are expressed as mappings from a `SelectorSpecification` to a `column__value`.
A selector specification is a `NamedTuple` whose field names are dataframe columns and whose values
are the required cell values for a row to match. `getSelectorFromSpecification` turns that
specification into a boolean row selector, and `dictionaryToUpdateDataframe` applies the resulting
assignment.

"""
from __future__ import annotations

#=SIN= ast classes evaluated during runtime.
from ast import (
	alias, arg, arguments, Attribute, boolop, cmpop, comprehension, ExceptHandler, expr, expr_context, Interpolation, keyword, match_case,
	Name, operator, pattern, stmt, Subscript, TemplateStr, type_param, TypeIgnore, unaryop, withitem)
from astToolFactory import column__value, noMinimum, settingsManufacturing, settingsPackage
from astToolFactory.cpython import read_asdl
from astToolFactory.datacenter._dataframeUpdateAnnex import (
	_columns, attributeRename__, attributeType__ClassDefIdentifier_attribute, defaultValue__, move2keywordArguments__, orElse__)
from astToolFactory.datacenter._dataStructures import gatherObjects
from astToolFactory.factory import make_ast_attributes
from astToolFactory.filesystem import writeDataframe
from astToolkit import Be, DOT, IfThis, Make, NodeChanger, NodeTourist, Then
from astToolkit.changeDef import makeDictionaryClassDef
from astToolkit.filesystem import parsePathFilename2astModule
from astToolkit.ohWow import pythonCode2ast_expr, unjoinBinOP
from functools import cache
from hunterMakesPy import raiseIfNone
from itertools import repeat
from typing import TYPE_CHECKING, TypeIs
import ast
import builtins
import polars
import typeshed_client

if TYPE_CHECKING:
	from astToolFactory import SelectorSpecification
	from collections.abc import Mapping
	from pathlib import Path
	from polars.datatypes import DataTypeClass

#======== ast Functions ==========================================

def _amIDeprecated(astClassDef: ast.ClassDef) -> bool:
	return any(map(IfThis.isCallIdentifier('deprecated'), astClassDef.decorator_list))

@cache
def _get_astModule_astStub() -> ast.Module:
	"""Parse the `ast.pyi` stub file from typeshed.

	(AI generated docstring)

	Retrieves and parses the official `ast` module stub from the typeshed
	repository. This parsed AST serves as the Single Source of Truth for
	the structure of AST nodes across Python versions.

	The result is cached to avoid repeated filesystem I/O and parsing.

	Returns
	-------
	module : ast.Module
		The parsed AST of the `ast.pyi` file.

	"""
	ImaSearchContext: typeshed_client.SearchContext = typeshed_client.get_search_context(typeshed=settingsManufacturing.pathRoot_typeshed)
	return parsePathFilename2astModule(raiseIfNone(typeshed_client.get_stub_file('ast', search_context=ImaSearchContext)))

def _getAnnotations(astClassDef: ast.ClassDef) -> list[dict[str, str]]:
	boxOfAnnAssign: list[ast.AnnAssign] = []
	NodeTourist[ast.AnnAssign, ast.AnnAssign](Be.AnnAssign.targetIs(Be.Name), Then.appendTo(boxOfAnnAssign)).visit(astClassDef)
	return list(map(_makeAnnotation, boxOfAnnAssign))

def _get_kwarg_annotationStub(astClassDef: ast.ClassDef) -> str | None:
	match NodeTourist[ast.Subscript, ast.expr](IfThis.isSubscriptIdentifier('Unpack'), DOT.slice).captureLastMatch(astClassDef):
		case ast.expr() as kwarg_annotationStub:
			return ast.unparse(kwarg_annotationStub)
		case _:
			return None

def _getTypeEndPosition(astClassDef: ast.ClassDef, typeEndPositionDefault: str) -> str | None:
	match NodeTourist[ast.Subscript, ast.expr](IfThis.isSubscriptIdentifier('Unpack'), DOT.slice).captureLastMatch(astClassDef):
		case ast.Subscript(slice=typeEndPosition):
			return ast.unparse(typeEndPosition)
		case ast.Name():
			return typeEndPositionDefault
		case _:
			return None

def _getUnionMembers(type_ast_expr: ast.expr) -> list[ast.expr]:
	if Be.BinOp(type_ast_expr):
		return unjoinBinOP(type_ast_expr, ast.BitOr)
	return [type_ast_expr]

def _isName_astClass(node: ast.AST) -> TypeIs[ast.Name]:
	return Be.Name(node) and (node.id in vars(ast) and isinstance(getattr(ast, node.id), type) and issubclass(getattr(ast, node.id), ast.AST))

def _make_astAttribute(ClassDefIdentifier: str) -> ast.expr:
	"""Construct an `ast.Attribute` expression for a class name.

	(AI generated docstring)

	Creates an AST node representing `ast.ClassName` (e.g., `ast.FunctionDef`).
	This is used when generating code that needs to reference AST classes.

	Parameters
	----------
	ClassDefIdentifier : str
		The name of the AST class (e.g., `'FunctionDef'`).

	Returns
	-------
	node : ast.expr
		An expression node representing `ast.ClassDefIdentifier`.

	"""
	return Make.Attribute(Make.Name('ast'), ClassDefIdentifier)

def _makeAnnotation(astAnnAssign: ast.AnnAssign) -> dict[str, str]:
	return {
		'attribute': ast.unparse(astAnnAssign.target),
		'attributeType': ast.unparse(
			NodeChanger[ast.Name, ast.expr](IfThis.isNameIdentifier('_ConstantValue'), Then.replaceWith(Make.Name('ast_ConstantValue'))).visit(
				NodeChanger[ast.Name, ast.expr](_isName_astClass, _qualify_astName).visit(astAnnAssign.annotation))),
	}

def _qualify_astName(astName: ast.Name) -> ast.expr:
	return _make_astAttribute(astName.id)

#======== Dataframe functions =========================================

def _getDataFromInterpreter() -> polars.DataFrame:
	pathFilename: Path = settingsPackage.pathPackage / 'datacenter' / 'probeInterpreter.csv'
	dictionaryColumnTypeInterpreter: dict[str, DataTypeClass] = {
		'ClassDefIdentifier': polars.String,
		'versionMajorPythonInterpreter': polars.Int64,
		'versionMinorPythonInterpreter': polars.Int64,
		'versionMicroPythonInterpreter': polars.Int64,
		'base': polars.String,
	}
	return (polars.scan_csv(pathFilename, has_header=False, schema=dictionaryColumnTypeInterpreter)
		.unique(subset=['ClassDefIdentifier', 'versionMinorPythonInterpreter'], keep='last', maintain_order=True)
		.collect())

def _getDataFromPythonFiles(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""I use this to expand the dataframe to one row for each field and each attribute of each AST class.

	(AI generated docstring)

	`Python.asdl` from each Python version defines the fields of each AST class, which are its
	`match_args`, and the attributes of each AST class, such as `lineno`, which are its `_attributes`.
	See `astToolFactory.cpython.read_asdl`. The typeshed stub `ast.pyi` supplies the type annotation
	of each field and each attribute, and the deprecation status of each class that `Python.asdl`
	does not define.

	The stub annotates each attribute in the `TypedDict` `_Attributes`, which is generic in the type
	of the end positions, `end_lineno` and `end_col_offset`. The constructor of each class states
	that type, as in `Unpack[_Attributes[int]]`, or uses the default of the type variable, as in
	`Unpack[_Attributes]`. A class without its own constructor in the stub, such as `Pass`, uses the
	constructor of its `base`. The annotation of each attribute therefore matches the constructor that
	the class gets in `ast.pyi`. The column `kwarg_annotationStub` keeps the annotation inside `Unpack`
	as the constructor writes it, such as `_Attributes[int]` or `_Attributes`.

	The dataframe gets three kinds of rows for each class and version, identified by `attributeKind`.
	1. `No` is one row for the class itself.
	2. `_field` is one row for each field in `match_args`.
	3. `_attribute` is one row for each attribute in `_attributes`.

	Parameters
	----------
	dataframe : polars.DataFrame
		One row for each AST class in each Python version, with `ClassDefIdentifier`, `base`, and the
		version columns from `_getDataFromInterpreter`.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe expanded with the columns `deprecated`, `match_args`, `kwarg_annotationStub`,
		`attributeKind`, `attribute`, and `attributeType`.

	"""
	astModule_astStub: ast.Module = _get_astModule_astStub()
	dictionaryClassDef: dict[str, ast.ClassDef] = makeDictionaryClassDef(astModule_astStub)
	identifierTypeVar: str = ast.unparse(raiseIfNone(NodeTourist[ast.Subscript, ast.expr](
		IfThis.isSubscriptIdentifier('Generic'), DOT.slice).captureLastMatch(dictionaryClassDef['_Attributes'])))
	typeEndPositionDefault: str = ast.unparse(raiseIfNone(NodeTourist[ast.Assign, ast.expr | None](
		IfThis.isAssignAndTargets0Is(IfThis.isNameIdentifier(identifierTypeVar))
		, NodeTourist[ast.keyword, ast.expr](IfThis.is_keywordIdentifier('default'), DOT.value).captureLastMatch
	).captureLastMatch(astModule_astStub)))

	dataframeStub: polars.LazyFrame = polars.LazyFrame([
		polars.Series('ClassDefIdentifier', list(dictionaryClassDef), dtype=polars.String)
		, polars.Series('deprecated', map(_amIDeprecated, dictionaryClassDef.values()), dtype=polars.Boolean)
		, polars.Series('typeEndPosition', map(_getTypeEndPosition, dictionaryClassDef.values(), repeat(typeEndPositionDefault))
			, dtype=polars.String)
		, polars.Series('kwarg_annotationStub', map(_get_kwarg_annotationStub, dictionaryClassDef.values()), dtype=polars.String)
		, polars.Series('annotations', map(_getAnnotations, dictionaryClassDef.values())
			, dtype=polars.List(polars.Struct({'attribute': polars.String, 'attributeType': polars.String})))
	])
	dataframeAnnotations: polars.LazyFrame = (dataframeStub.select('ClassDefIdentifier', 'annotations')
		.explode('annotations', empty_as_null=False, keep_nulls=False).unnest('annotations')
		.unique(subset=['ClassDefIdentifier', 'attribute'], keep='last', maintain_order=True)
		# https://github.com/python/cpython/issues/143661
		.with_columns(polars.col('attributeType').str.replace_all('builtins.str', 'str', literal=True)))

	return (dataframe.lazy()
		.join(dataframeStub.select('ClassDefIdentifier', 'deprecated', 'typeEndPosition', 'kwarg_annotationStub'), on='ClassDefIdentifier', how='left'
			, maintain_order='left')
		.join(dataframeStub.select('ClassDefIdentifier', 'typeEndPosition', 'kwarg_annotationStub'), left_on='base', right_on='ClassDefIdentifier'
			, how='left', suffix='Base', maintain_order='left')
		.join(read_asdl().lazy(), on=['ClassDefIdentifier', 'versionMinorPythonInterpreter'], how='left', maintain_order='left')
		.with_columns(polars.col('deprecated') & polars.col('match_args').is_null()
			, polars.col('match_args').fill_null(polars.lit([], dtype=polars.List(polars.String)))
			, polars.coalesce('typeEndPosition', 'typeEndPositionBase').alias('typeEndPosition')
			, polars.coalesce('kwarg_annotationStub', 'kwarg_annotationStubBase').alias('kwarg_annotationStub')
			, polars.lit(['No']).alias('No')
			, polars.col('match_args').alias('_field')
			, polars.col('_attributes').alias('_attribute'))
		.unpivot(on=['No', '_field', '_attribute'], index=[*dataframe.columns, 'deprecated', 'match_args', 'typeEndPosition', 'kwarg_annotationStub']
			, variable_name='attributeKind', value_name='attribute')
		.explode('attribute', empty_as_null=False, keep_nulls=False)
		.join(dataframeAnnotations, on=['ClassDefIdentifier', 'attribute'], how='left', maintain_order='left')
		.join(dataframeAnnotations.filter(polars.col('ClassDefIdentifier') == '_Attributes').drop('ClassDefIdentifier')
			, on='attribute', how='left', suffix='_Attributes', maintain_order='left')
		.with_columns(polars.when(polars.col('attributeKind') == '_field').then(polars.col('attributeType'))
			.when(polars.col('attributeKind') == '_attribute')
				.then(polars.col('attributeType_Attributes').str.replace(identifierTypeVar, polars.col('typeEndPosition'), literal=True))
			.otherwise(polars.lit('No')).alias('attributeType'))
		.drop('typeEndPosition', 'attributeType_Attributes')
		.collect())

def _makeColumn_ast_arg(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Generate `ast.arg` nodes for function signatures using prepared types.

	(AI generated docstring)

	This function is the **Usage Step** in the type processing assembly line.
	It constructs the actual AST nodes representing function arguments (`ast.arg`)
	that will be used to generate code (e.g., `_toolGrab.py`).

	It relies on `attributeRename` for the argument name and `type_ast_expr`
	(created by `_makeColumn_type_ast_expr`) for the type annotation. This separation
	ensures that complex type logic (like covariance and special string handling)
	is resolved before this function simply assembles the components.

	If an attribute has an `orElse` expression, its default value is `None`, so the
	annotation also accepts `None`, as in `Sequence[ast.stmt] | None`.

	If an attribute is marked `move2keywordArguments` (e.g., it belongs in a
	`TypedDict` or is `Unpack`ed), no individual `ast.arg` is created.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing attribute names and their corresponding
		AST-based type expressions.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with a new column `ast_arg`, containing `ast.arg` nodes
		or null if the attribute is handled via keyword arguments.

	See Also
	--------
	`_makeColumn_type_ast_expr` : The **Type Construction Step** that builds
		the `type_ast_expr` used here.

	"""
	def make_ast_arg(attributeRename: str, type_ast_expr: ast.expr, orElse: ast.expr | None) -> ast.arg:
		if orElse:
			type_ast_expr = Make.BitOr.join([type_ast_expr, Make.Constant(None)])
		return Make.arg(attributeRename, type_ast_expr)

	dataframeArguments: polars.DataFrame = (dataframe.lazy().with_row_index('rowIndex')
		.filter(polars.col('move2keywordArguments') == 'False')
		.select('rowIndex', 'attributeRename', 'type_ast_expr', 'orElse').collect())
	dataframeArguments = dataframeArguments.lazy().with_columns(polars.Series('ast_arg',
		map(make_ast_arg, dataframeArguments['attributeRename'], dataframeArguments['type_ast_expr'], dataframeArguments['orElse']
			, strict=True), dtype=polars.Object)).collect()
	return (dataframe.lazy().with_row_index('rowIndex').join(dataframeArguments.lazy().select('rowIndex', 'ast_arg'),
		on='rowIndex', how='left', maintain_order='left').drop('rowIndex').collect())

def _makeColumn_kwarg_annotation(dataframe: polars.DataFrame) -> polars.DataFrame:
	list_byColumns: list[str] = ['kwarg_annotationIdentifier', 'kwarg_annotationStub']
	dataframeAnnotations: polars.DataFrame = (dataframe.lazy().filter(polars.col('kwarg_annotationIdentifier') != 'No')
		.select(*list_byColumns, polars.col('kwarg_annotationStub')
			.str.replace('_Attributes', polars.col('kwarg_annotationIdentifier'), literal=True).alias('kwarg_annotation'))
		.unique(maintain_order=True).collect())
	dataframeAnnotations = dataframeAnnotations.lazy().with_columns(polars.Series('kwarg_annotation',
		map(pythonCode2ast_expr, dataframeAnnotations['kwarg_annotation']), dtype=polars.Object)).collect()
	return dataframe.lazy().join(dataframeAnnotations.lazy(), on=list_byColumns, how='left', maintain_order='left').collect()

def _makeColumn_kwarg_annotationIdentifier(dataframe: polars.DataFrame) -> polars.DataFrame:
	list_byColumns: list[str] = ['ClassDefIdentifier', 'versionMinorPythonInterpreter']
	return dataframe.lazy().with_columns(
		polars.when((polars.col('move2keywordArguments') == 'Unpack').any().over(list_byColumns))
			.then(polars.lit(settingsManufacturing.identifiers['ast_attributes_type_comment']))
		.when((polars.col('attributeKind') == '_attribute').any().over(list_byColumns))
			.then(polars.lit(settingsManufacturing.identifiers['ast_attributes']))
		.otherwise(polars.lit('No')).alias('kwarg_annotationIdentifier')).collect()

def _makeColumn_list2Sequence(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Identify attributes that require `list` to `Sequence` covariance transformation.

	(AI generated docstring)

	This function is the **Decision Step** in the type processing assembly line.
	It tags attributes whose types are lists of AST nodes so that `astToolkit`
	can later treat them as covariant Sequences.

	In Python, `list` is mutable and therefore invariant. If `astToolkit`
	strictly used `list[ast.stmt]`, users could not pass a `list[ast.Assign]`
	(a subtype of `ast.stmt`) without upsetting type checkers. By identifying
	these attributes here, we enable downstream functions like
	`_makeColumn_type_ast_expr` to generate type signatures using `Sequence`,
	allowing covariance (safe read-only access) where appropriate.

	The function uses a vectorized regular expression scan to identify
	attributes whose types involve `list` containing any of the superclasses
	defined in `settingsManufacturing.astSuperClasses`.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing attribute type definitions to analyze.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with a new boolean column `list2Sequence`, set to `True`
		for attributes that match the covariant transformation criteria.

	See Also
	--------
	`_makeColumn_type_ast_expr` : The **Type Construction Step** that uses this
		decision to modify type expressions.
	`_makeColumn_ast_arg` : The **Usage Step** that uses those expressions to
		build function arguments.

	"""
	return dataframe.lazy().with_columns((polars.col('attributeType').str.contains('list', literal=True)
		& polars.col('attributeType').str.contains('|'.join(settingsManufacturing.astSuperClasses)))
		.alias('list2Sequence')).collect()

def _makeColumn_type_ast_expr(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Convert type strings into AST expressions, applying covariance logic.

	(AI generated docstring)

	This function is the **Type Construction Step** in the type processing
	assembly line. It transforms the raw string representation of a type (from
	the stub file) into a manipulatable AST expression (`ast.expr`).

	It acts on the decision made by `_makeColumn_list2Sequence`:
	- If `list2Sequence` is `True`, it replaces `list` with `Sequence` in the
		type string before parsing.
	- Otherwise, it parses the type string as-is.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing raw type strings (`attributeType`) and the
		covariance flags (`list2Sequence`).

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with a new column `type_ast_expr`, containing the `ast.expr`
		representation of the attribute's type.

	See Also
	--------
	`_makeColumn_list2Sequence` : The **Decision Step** that flags which rows
		need the `list` -> `Sequence` replacement used here.
	`_makeColumn_ast_arg` : The **Usage Step** that consumes these AST expressions.

	"""
	dataframeTypes: polars.DataFrame = dataframe.lazy().select(polars.when(polars.col('list2Sequence'))
		.then(polars.col('attributeType').str.replace_all('list', 'Sequence', literal=True))
		.otherwise(polars.col('attributeType')).alias('attributeType')).collect()
	return dataframe.lazy().with_columns(polars.Series('type_ast_expr',
		map(pythonCode2ast_expr, dataframeTypes['attributeType']), dtype=polars.Object)).collect()

def _makeColumns_list4Union(dataframe: polars.DataFrame) -> polars.DataFrame:
	list4Union: list[list[ast.expr]] = list(map(_getUnionMembers, dataframe['type_ast_expr']))
	return dataframe.lazy().with_columns(
		polars.Series('list4Union', list4Union, dtype=polars.Object)
		, polars.Series('hashable_list4Union', map(list, map(map, repeat(ast.unparse), list4Union)), dtype=polars.List(polars.String))).collect()

def _makeColumnCall_keyword(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Generate `ast.keyword` nodes for constructor calls; these are used in the call to `ast` not in `Make`.

	(AI generated docstring)

	This function constructs the keyword arguments used when instantiating
	AST nodes. It handles normal fields and special cases like lists (which
	may need to be explicitly cast to `list` if the input is a generic
	Sequence). If an attribute has an `orElse` expression, the keyword value
	replaces `None` with that expression.

	Attributes marked with `move2keywordArguments` that are not 'Unpack'
	are treated as keyword-only arguments using their default values.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe with `attributeRename`, `list2Sequence`, `orElse`, and `defaultValue`.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with a new column `Call_keyword`.

	"""
	def make_ast_keywordWith_defaultValue(attribute: str, defaultValue: ast.expr) -> ast.keyword:
		return Make.keyword(attribute, defaultValue)

	def make_ast_keywordFrom_attributeRename(parameters: tuple[str, str, bool, ast.expr | None]) -> ast.keyword:
		attribute, attributeRename, list2Sequence, orElse = parameters
		keywordValue: ast.expr = Make.Name(attributeRename)
		if list2Sequence:
			keywordValue = Make.Call(Make.Name('list'), [keywordValue])
			if orElse:
				keywordValue = Make.IfExp(Make.Compare(Make.Name(attributeRename), [Make.IsNot()], [Make.Constant(None)]), keywordValue, orElse)
		elif orElse:
			keywordValue = Make.Or.join([keywordValue, orElse])
		return Make.keyword(attribute, keywordValue)

	dataframeKeywords: polars.DataFrame = (dataframe.lazy().with_row_index('rowIndex')
		.filter(polars.col('attributeKind') == '_field', ~polars.col('move2keywordArguments').is_in(['No', 'Unpack']))
		.select('rowIndex', 'attribute', 'attributeRename', 'list2Sequence', 'orElse', 'defaultValue', 'move2keywordArguments').collect())
	dataframeDefaults: polars.DataFrame = dataframeKeywords.lazy().filter(polars.col('move2keywordArguments') == 'True').collect()
	dataframeNames: polars.DataFrame = dataframeKeywords.lazy().filter(polars.col('move2keywordArguments') != 'True').collect()
	dataframeDefaults = dataframeDefaults.lazy().with_columns(polars.Series('Call_keyword_default',
		map(make_ast_keywordWith_defaultValue, dataframeDefaults['attribute'], dataframeDefaults['defaultValue'], strict=True), dtype=polars.Object)).collect()
	dataframeNames = dataframeNames.lazy().with_columns(polars.Series('Call_keyword_name',
		map(make_ast_keywordFrom_attributeRename, zip(dataframeNames['attribute'], dataframeNames['attributeRename'],
			dataframeNames['list2Sequence'], dataframeNames['orElse'], strict=True)), dtype=polars.Object)).collect()
	return (dataframe.lazy().with_row_index('rowIndex')
		.join(dataframeDefaults.lazy().select('rowIndex', 'Call_keyword_default'), on='rowIndex', how='left', maintain_order='left')
		.join(dataframeNames.lazy().select('rowIndex', 'Call_keyword_name'), on='rowIndex', how='left', maintain_order='left')
		.with_columns(polars.when(polars.col('move2keywordArguments') == 'True').then(polars.col('Call_keyword_default'))
			.otherwise(polars.col('Call_keyword_name')).alias('Call_keyword'))
		.drop('rowIndex', 'Call_keyword_default', 'Call_keyword_name').collect())

def _makeColumn_list4TypeAlias(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Pre-compute the constituent AST elements for every TypeAlias variant.

	(AI generated docstring)

	This function is a **Pre-computation Step**. Because `_dataServer` cannot
	perform heavy computation at runtime, this function calculates the precise
	list of AST nodes (as `ast.expr` objects) that define each TypeAlias for
	every possible version state recorded in the dataframe.

	It iterates through the dataframe and, for each row, snapshots the
	cumulative union of types available to that TypeAlias up to that row's
	version. This allows `_dataServer` to simply select the correct
	pre-computed list rather than reconstructing it.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing `TypeAlias_hasDOTSubcategory` and version
		information.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe populated with `list4TypeAlias_value` (the list of AST
		expressions) and `hashable_list4TypeAlias_value` (for efficient
		groupings).

	"""
	dataframe = _makeColumnsVersionMinimum(dataframe, ['ClassDefIdentifier', 'attribute'], 'versionMinorMinimumAttribute')
	list_byColumns: list[str] = ['TypeAlias_hasDOTSubcategory', 'versionMinorMinimumAttribute']
	dataframeVariants: polars.LazyFrame = (dataframe.lazy().filter(polars.col('attributeKind') == '_field')
		.select(list_byColumns).unique(maintain_order=True))
	dataframeMembers: polars.LazyFrame = (dataframe.lazy().with_row_index('rowIndex')
		.filter(polars.col('attributeKind') == '_field', ~polars.col('deprecated'))
		.select('TypeAlias_hasDOTSubcategory', 'ClassDefIdentifier', 'rowIndex',
			polars.col('versionMinorMinimumAttribute').alias('versionAvailable')))
	dataframeLists: polars.DataFrame = (dataframeVariants
		.join(dataframeMembers, on='TypeAlias_hasDOTSubcategory', how='left')
		.filter(polars.col('versionAvailable') <= polars.col('versionMinorMinimumAttribute'))
		.unique(subset=[*list_byColumns, 'ClassDefIdentifier'], keep='first', maintain_order=True)
		.sort(polars.col('ClassDefIdentifier').str.to_lowercase(), maintain_order=True)
		.group_by(list_byColumns).agg(polars.col('rowIndex').alias('indices'),
			polars.format('[{}]', polars.format("'{}'", polars.col('ClassDefIdentifier')).str.join(', '))
				.alias('hashable_list4TypeAlias_value'))
		.join(dataframeVariants, on=list_byColumns, how='right')
		.with_columns(polars.col('indices').fill_null(polars.lit([], dtype=polars.List(polars.UInt32))),
			polars.col('hashable_list4TypeAlias_value').fill_null('[]'))
		.collect())
	dataframeLists = dataframeLists.lazy().with_columns(gatherObjects(dataframe['classAs_astAttribute'], dataframeLists['indices'])
		.rename('list4TypeAlias_value')).collect()
	return (dataframe.lazy().join(dataframeLists.lazy().drop('indices'), on=list_byColumns, how='left', maintain_order='left').collect())

def _makeColumn_list4TypeAliasSubcategories(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Aggregate all possible subcategory identifiers for each TypeAlias.

	(AI generated docstring)

	This function is a **Pre-computation Step**. While
	`_makeColumn_list4TypeAlias` computes the *content* of each alias, this
	function computes the *set of variants* available for a given attribute.

	It generates a list of `ast.Name` nodes representing every subcategory
	(e.g., `['Context_3_8', 'Context_3_12']`) associated with an attribute.
	This list is attached to the dataframe, enabling `_dataServer` to see the
	full menu of available versions for guarding logic.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing `TypeAlias_hasDOTSubcategory`.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with a new column `list4TypeAliasSubcategories`
		containing lists of possible variant names.

	"""
	dataframeNames: polars.DataFrame = (dataframe.lazy()
		.filter(polars.col('attributeKind') == '_field', ~polars.col('deprecated'), polars.col('TypeAlias_hasDOTSubcategory') != 'No')
		.select('attribute', 'TypeAlias_hasDOTSubcategory').unique(maintain_order=True)
		.sort(polars.col('TypeAlias_hasDOTSubcategory').str.to_lowercase(), maintain_order=True).collect())
	dataframeNames = dataframeNames.lazy().with_columns(polars.Series('type_ast_expr',
		map(Make.Name, dataframeNames['TypeAlias_hasDOTSubcategory']), dtype=polars.Object)).collect()
	dataframeLists: polars.DataFrame = (dataframeNames.lazy().with_row_index('rowIndex')
		.group_by('attribute').agg(polars.col('rowIndex').alias('indices')).collect())
	dataframeLists = dataframeLists.lazy().with_columns(gatherObjects(dataframeNames['type_ast_expr'], dataframeLists['indices'])
		.rename('list4TypeAliasSubcategories')).collect()
	return (dataframe.lazy().join(dataframeLists.lazy().drop('indices'), on='attribute', how='left', maintain_order='left').collect())

def _makeColumnsFourLists(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Aggregate attributes into lists for class definitions and calls.

	(AI generated docstring)

	This function is an **Aggregation Step**. It groups rows by `ClassDefIdentifier`
	and version, then compiles lists of attributes, arguments, defaults, and
	keywords for each group. These lists are essentially "pre-baked" structures
	ready for code generation templates (like `Call` nodes or `FunctionDef`
	args).

	It creates four columns:
	- `listTupleAttributes`: List of (name, type, minimum minor version) tuples for all fields.
	- `listFunctionDef_args`: List of `ast.arg` nodes for function signatures.
	- `listDefaults`: List of default values for those arguments.
	- `listCall_keyword`: List of `ast.keyword` nodes for constructor calls.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing individual attribute rows.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe updated with columns containing aggregated lists.

	"""
	list_byColumns: list[str] = ['ClassDefIdentifier', 'versionMinorMinimum_match_args']
	dataframeOrder: polars.LazyFrame = (dataframe.lazy().select(*list_byColumns, 'match_args')
		.unique(subset=list_byColumns, maintain_order=True)
		.select(*list_byColumns, polars.col('match_args').alias('attribute'),
			polars.int_ranges(0, polars.col('match_args').list.len()).alias('attributeIndex'))
		.explode('attribute', 'attributeIndex', empty_as_null=False))
	dataframeFields: polars.LazyFrame = (dataframe.lazy().with_row_index('rowIndex')
		.filter(polars.col('attributeKind') == '_field')
		.join(dataframeOrder, on=[*list_byColumns, 'attribute'], how='left', maintain_order='left')
		.sort('attributeIndex', 'versionMinorMinimum_match_args', descending=[False, True], maintain_order=True)
		.unique(subset=[*list_byColumns, 'attribute'], keep='first', maintain_order=True))
	dataframeGroups: polars.DataFrame = (dataframeFields.group_by(list_byColumns).agg(
		polars.col('rowIndex').alias('indicesAttributes'),
		polars.col('rowIndex').filter(polars.col('move2keywordArguments') == 'False').alias('indices_ast_arg'),
		polars.col('rowIndex').filter(polars.col('defaultValue').is_not_null(),
			polars.col('move2keywordArguments') == 'False').alias('indicesDefaults'),
		polars.col('rowIndex').filter(~polars.col('move2keywordArguments').is_in(['No', 'Unpack'])).alias('indices_keyword'),
	).join(dataframe.lazy().select(list_byColumns).unique(maintain_order=True), on=list_byColumns, how='right')
		.with_columns(polars.col('indicesAttributes', 'indices_ast_arg', 'indicesDefaults', 'indices_keyword')
			.fill_null(polars.lit([], dtype=polars.List(polars.UInt32))))
		.collect())
	dataframeGroups = dataframeGroups.lazy().with_columns(
		gatherObjects(polars.Series(dataframe.lazy().select('attribute', 'type_ast_expr', 'versionMinorMinimumAttribute').collect().rows(), dtype=polars.Object),
			dataframeGroups['indicesAttributes']).rename('listTupleAttributes'),
		gatherObjects(dataframe['ast_arg'], dataframeGroups['indices_ast_arg']).rename('listFunctionDef_args'),
		gatherObjects(dataframe['defaultValue'], dataframeGroups['indicesDefaults']).rename('listDefaults'),
		gatherObjects(dataframe['Call_keyword'], dataframeGroups['indices_keyword']).rename('listCall_keyword'),
	).collect()
	return (dataframe.lazy().join(dataframeGroups.lazy().drop('indicesAttributes', 'indices_ast_arg', 'indicesDefaults', 'indices_keyword'),
		on=list_byColumns, how='left', maintain_order='left').collect())

def _makeColumnTypeAlias_hasDOTSubcategory(dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Construct unique identifiers for TypeAlias sub-variants based on type signatures.

	(AI generated docstring)

	This function is a **Pre-computation Step**. When a TypeAlias definition
	evolves across Python versions (e.g., gaining or losing members), simple
	names are insufficient. This function generates a deterministic,
	descriptive string (the 'subcategory') derived from the raw type signature
	(e.g., `A | B` becomes `A_Or_B`).

	These subcategory identifiers allow downstream functions to group and
	process specific versions of a TypeAlias isolated from others.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe containing `TypeAlias_hasDOTIdentifier` and raw
		`attributeType` strings.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with a new column `TypeAlias_hasDOTSubcategory`
		containing the generated identifiers.

	"""
	return dataframe.lazy().with_columns(polars.when(polars.col('TypeAlias_hasDOTIdentifier') != 'No')
		.then(polars.col('TypeAlias_hasDOTIdentifier') + '_' + polars.col('attributeType')
			.str.replace_all('|', 'Or', literal=True).str.replace_all('[', '_', literal=True)
			.str.replace_all('[\\] ]', '').str.replace_all('ast.', '', literal=True))
		.otherwise(polars.lit('No')).alias('TypeAlias_hasDOTSubcategory')).collect()

def _makeColumnsVersionMinimum(dataframe: polars.DataFrame, list_byColumns: list[str], columnNameTarget: str) -> polars.DataFrame:
	"""Calculate the minimum Python version required for a feature.

	(AI generated docstring)

	This function determines the lowest supported Python version for a specific
	set of columns (e.g., a class or an attribute) and records it in a new column.

	If the calculated minimum version matches `settingsManufacturing.versionMinor_astMinimumSupported`
	(the baseline supported version), the result is set to `noMinimum`.
	This optimization avoids generating unnecessary version guards for features
	that are available in all supported versions.

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe to process.
	list_byColumns : list[str]
		List of column names to group by (identifying the feature).
	columnNameTarget : str
		Name of the new column to be created with the minimum version.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with the new minimum version column.

	"""
	versionMinimum: polars.Expr = polars.col('versionMinorPythonInterpreter').min().over(list_byColumns)
	return dataframe.lazy().with_columns(polars.when(versionMinimum == settingsManufacturing.versionMinor_astMinimumSupported)
		.then(noMinimum).otherwise(versionMinimum).alias(columnNameTarget)).collect()

def dictionaryToUpdateDataframe(dictionary: Mapping[SelectorSpecification, column__value], dataframe: polars.DataFrame) -> polars.DataFrame:
	"""Apply a selector-to-assignment dictionary to update dataframe cells.

	(AI generated docstring)

	This function is the executor of the selector-based dataframe update system. It
	iterates over each key-value pair in the dictionary, converts the key (a selector
	specification) to a boolean row selector, and assigns the value from `column__value`
	to the appropriate column for those rows.

	The function modifies existing cells but does not create new rows or columns.

	Parameters
	----------
	dictionary : Mapping[SelectorSpecification, column__value]
		Mapping from selector specifications to assignment tuples. Each selector
		specification selects rows by matching column values. Each `column__value` specifies the target
		column and the value to assign.
	dataframe : polars.DataFrame
		Dataframe to update.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with all assignments applied. Later matching assignments take precedence.

	See Also
	--------
	`getSelectorFromSpecification` : Converts a selector specification to a boolean `polars.Expr`.
	`astToolFactory.datacenter._dataframeUpdateAnnex` : Module docstring explains
		the complete selector-based dataframe update system.

	"""
	assignments: dict[str, polars.Expr] = {}
	for specifiedColumnsAndValues, assign in dictionary.items():
		assignments[assign.column] = (polars.when(getSelectorFromSpecification(specifiedColumnsAndValues))
			.then(polars.lit(assign.value, allow_object=True))
			.otherwise(assignments.get(assign.column, polars.col(assign.column))).alias(assign.column))
	return dataframe.lazy().with_columns(*assignments.values()).collect()

def getSelectorFromSpecification(specifiedColumnsAndValues: SelectorSpecification) -> polars.Expr:
	"""Convert a selector specification to a boolean row selector for a dataframe.

	(AI generated docstring)

	This function translates the declarative selector specification into an executable boolean
	`polars.Expr`. Each field in the tuple becomes an equality test against the
	corresponding dataframe column. All tests are combined with logical AND, so a
	row is selected only if *all* field values match.

	Parameters
	----------
	specifiedColumnsAndValues : SelectorSpecification
		A `NamedTuple` whose field names are column names and whose field values
		are the values to match.

	Returns
	-------
	selector : polars.Expr
		Boolean expression selecting rows matching all conditions.

	See Also
	--------
	`dictionaryToUpdateDataframe` : Applies the selector to perform assignments.
	`astToolFactory.datacenter._dataframeUpdateAnnex` : Module docstring explains
		the complete selector-based dataframe update system.

	"""
	return polars.all_horizontal(polars.col(column) == value for column, value in specifiedColumnsAndValues._asdict().items())

def updateDataframe() -> None:
	"""Orchestrate the creation and population of the AST dataframe.

	(AI generated docstring)

	This is the main entry point for the "Data Center". It executes the full
	assembly line to manufacture the primary dataframe used by `astToolFactory`.

	The process involves these stages.
	1. **Instantiation** creates the base dataframe from allowed versions.
	2. **Extraction** collects authoritative data about class definitions and attributes.
	3. **Refinement** applies selector-based overrides (renames, defaults, and type fixes).
	4. **Computation** calculates derived columns (types, `ast.arg`, and `ast.keyword`).
	5. **Aggregation** groups per-class values into lists for template use.
	6. **Persistence** writes the `ast_attributes` classes with `make_ast_attributes`, from the rows that
		decide `kwarg_annotationIdentifier`, then saves the dataframe to a Parquet file.

	The function prepares a new dataframe using this module's stages and
	`_dataframeUpdateAnnex` configuration dictionaries.

	"""
	dataframe: polars.DataFrame = _getDataFromPythonFiles(_getDataFromInterpreter())
	dataframe = dataframe.lazy().with_columns(polars.col('attribute').alias('attributeRename'),
		polars.lit('False').alias('move2keywordArguments'), polars.lit(None, dtype=polars.Object).alias('defaultValue'),
		polars.lit(None, dtype=polars.Object).alias('orElse')).collect()
	dataframe = dictionaryToUpdateDataframe(attributeRename__, dataframe)
	dataframe = dictionaryToUpdateDataframe(move2keywordArguments__, dataframe)
	dataframe = dictionaryToUpdateDataframe(attributeType__ClassDefIdentifier_attribute, dataframe)
	dataframe = dictionaryToUpdateDataframe(defaultValue__, dataframe)
	dataframe = dictionaryToUpdateDataframe(orElse__, dataframe)
	dataframe = _makeColumn_kwarg_annotationIdentifier(dataframe)
	dataframe = _makeColumn_kwarg_annotation(dataframe)
	dataframe = dataframe.lazy().with_columns(polars.Series('classAs_astAttribute',
		map(_make_astAttribute, dataframe['ClassDefIdentifier']), dtype=polars.Object)).collect()
	dataframe = dataframe.lazy().with_columns(polars.Series('attributeType_ast_expr',
		map(pythonCode2ast_expr, dataframe['attributeType']), dtype=polars.Object)).collect()
	dataframe = _makeColumn_list2Sequence(dataframe)
	dataframe = _makeColumn_type_ast_expr(dataframe)
	dataframe = _makeColumns_list4Union(dataframe)
	dataframe = _makeColumn_ast_arg(dataframe)
	dataframe = dataframe.lazy().with_columns(polars.when(polars.col('attributeKind') == '_field')
		.then(polars.lit('hasDOT') + polars.col('attribute')).otherwise(polars.lit('No')).alias('TypeAlias_hasDOTIdentifier')).collect()
	dataframe = _makeColumnTypeAlias_hasDOTSubcategory(dataframe)
	dataframe = _makeColumn_list4TypeAlias(dataframe)
	dataframe = _makeColumn_list4TypeAliasSubcategories(dataframe)
	dataframe = _makeColumnsVersionMinimum(dataframe, ['ClassDefIdentifier', 'match_args'], 'versionMinorMinimum_match_args')
	dataframe = _makeColumnsVersionMinimum(dataframe, ['ClassDefIdentifier'], 'versionMinorMinimumClass')
	dataframe = _makeColumnCall_keyword(dataframe)
	dataframe = dataframe.lazy().sort(polars.col('ClassDefIdentifier').str.to_lowercase(), 'versionMinorPythonInterpreter',
		polars.col('attribute').str.to_lowercase(), descending=[False, True, False], maintain_order=True).collect()
	# TODO Figure out overload for `Make`
	dataframe = _makeColumnsFourLists(dataframe)
	dataframeUnpack: polars.DataFrame = (dataframe.lazy().filter(polars.col('move2keywordArguments') == 'Unpack')
		.select('attribute', 'attributeType_ast_expr').unique(subset='attribute', keep='first', maintain_order=True).collect())
	make_ast_attributes(_get_astModule_astStub()
		, dict(zip(dataframeUnpack['attribute'], dataframeUnpack['attributeType_ast_expr'], strict=True)))
	writeDataframe(dataframe.lazy().select(_columns).collect(), settingsManufacturing.pathFilenameDataframeAST)

if __name__ == '__main__':
	updateDataframe()
