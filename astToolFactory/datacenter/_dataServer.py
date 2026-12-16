"""API for data. The rest of the package should be ignorant of the specifics of the data source.

This module provides a set of functions to interact with the data source, allowing for easy retrieval and manipulation of data.

"""

from __future__ import annotations

from astToolFactory.datacenter._dataStructures import _makeColumn_guardVersion, gatherObjects, getDataframe
from typing import TYPE_CHECKING
import polars

if TYPE_CHECKING:
	from typing import Any
	import ast

"""Generalized flow for getElements* functions:
listColumnsHARDCODED
listColumns
dataframe
...
elementsTarget
return dataframe.select(elementsTarget).rows()
"""

def getElementsBe(_identifierToolClass: str, **keywordArguments: Any) -> list[tuple[str, int, ast.expr, list[tuple[str, ast.expr, int]]]]:
	listColumnsHARDCODED: list[str] = ['ClassDefIdentifier', 'versionMinorMinimumClass', 'classAs_astAttribute', 'listTupleAttributes']
	listColumns: list[str] = listColumnsHARDCODED
	del listColumnsHARDCODED

	dataframe: polars.DataFrame = (getDataframe(**keywordArguments).lazy()
		.select(listColumns)
		.rename({'versionMinorMinimumClass': 'versionMinorMinimum'})
		.unique(subset=['ClassDefIdentifier', 'versionMinorMinimum'], keep='first', maintain_order=True)
		.collect())

	elementsTarget: list[str] = ['ClassDefIdentifier', 'versionMinorMinimum', 'classAs_astAttribute', 'listTupleAttributes']
	return dataframe.select(elementsTarget).rows()

def getElementsDOT(_identifierToolClass: str, **keywordArguments: Any) -> list[tuple[str, bool, str, list[ast.expr], int, int]]:
	listColumnsHARDCODED: list[str] = ['attribute', 'attributeType', 'versionMinorMinimumAttribute', 'TypeAlias_hasDOTIdentifier', 'type_ast_expr', 'TypeAlias_hasDOTSubcategory']
	listColumns: list[str] = listColumnsHARDCODED
	del listColumnsHARDCODED

	dataframe: polars.DataFrame = (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.select(listColumns)
		.rename({'versionMinorMinimumAttribute': 'versionMinorMinimum'})
		.filter(polars.col('versionMinorMinimum') == polars.col('versionMinorMinimum').min().over('attribute', 'attributeType'))
		.unique(subset=['attribute', 'attributeType'])
		#=SIN= sort, `.to_lowercase()`: the frame is stored in class order, and `DOT` lists its methods by attribute, then its overloads by subcategory, case-insensitive.
		.sort('attribute', polars.col('TypeAlias_hasDOTSubcategory').str.to_lowercase())
		.collect())

	definitions: polars.LazyFrame = (dataframe.lazy().with_row_index('次Source')
		.with_columns((polars.len().over('attribute') > 1).alias('overloadDefinition'))
		.with_columns(polars.when('overloadDefinition').then(polars.lit([True, False])).otherwise(polars.lit([False])).alias('overloadDefinition'))
		.explode('overloadDefinition')
		.with_columns(polars.when('overloadDefinition').then('TypeAlias_hasDOTSubcategory').otherwise('TypeAlias_hasDOTIdentifier').alias('identifierTypeOfNode'))
		.unique(subset=['identifierTypeOfNode', 'versionMinorMinimum'], keep='first', maintain_order=True)
		#=SIN= sort: the definition of an attribute's union follows the overloads of the attribute.
		.sort('attribute', ~polars.col('overloadDefinition'), maintain_order=True)
		.with_row_index('次Definition'))

	boxOf次Member: polars.LazyFrame = (definitions.select('次Definition', '次Source', 'attribute', 'overloadDefinition', 'versionMinorMinimum')
		.join(dataframe.lazy().with_row_index('次Member').select('attribute', '次Member', polars.col('versionMinorMinimum').alias('versionMinorCandidate'))
			, on='attribute', how='inner', maintain_order='left_right')
		.filter(polars.when('overloadDefinition')
			.then(polars.col('次Member') == polars.col('次Source'))
			.otherwise(polars.col('versionMinorCandidate') <= polars.col('versionMinorMinimum')))
		.group_by('次Definition', maintain_order=True).agg(polars.col('次Member').alias('boxOf次Member')))

	dataframeDefinitions: polars.DataFrame = (definitions.join(boxOf次Member, on='次Definition', how='left', maintain_order='left')
		.pipe(_makeColumn_guardVersion, 'identifierTypeOfNode')
		.collect())

	elementsTarget: list[str] = ['identifierTypeOfNode', 'overloadDefinition', 'attribute', 'list_ast_expr', 'guardVersion', 'versionMinorMinimum']
	return (dataframeDefinitions
		.with_columns(gatherObjects(dataframe.get_column('type_ast_expr'), dataframeDefinitions.get_column('boxOf次Member')).alias('list_ast_expr'))
		.select(elementsTarget).rows())

def getElementsGrab(_identifierToolClass: str, **keywordArguments: Any) -> list[tuple[str, list[ast.expr], str, int, int]]:
	listColumnsHARDCODED: list[str] = ['attribute', 'type_astSuperClasses', 'versionMinorMinimumAttribute', 'TypeAlias_hasDOTIdentifier', 'type_astSuperClasses_ast_expr']
	listColumns: list[str] = listColumnsHARDCODED
	del listColumnsHARDCODED

	dataframe: polars.DataFrame = (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.select(listColumns)
		.rename({'type_astSuperClasses': 'attributeType', 'versionMinorMinimumAttribute': 'versionMinorMinimum', 'type_astSuperClasses_ast_expr': 'type_ast_expr'})
		.filter(polars.col('versionMinorMinimum') == polars.col('versionMinorMinimum').min().over('attribute', 'attributeType'))
		.unique(subset=['attribute', 'attributeType'])
		#=SIN= sort, `.to_lowercase()`: the frame is stored in class order, and `Grab` lists its methods by attribute, then the types of each union, case-insensitive.
		.sort('attribute', polars.col('attributeType').str.to_lowercase())
		.collect())

	definitions: polars.LazyFrame = (dataframe.lazy()
		.with_columns(polars.col('TypeAlias_hasDOTIdentifier').alias('identifierTypeOfNode'))
		.unique(subset=['identifierTypeOfNode', 'versionMinorMinimum'], keep='last', maintain_order=True)
		.with_row_index('次Definition'))

	boxOf次Member: polars.LazyFrame = (definitions.select('次Definition', 'attribute', 'versionMinorMinimum')
		.join(dataframe.lazy().with_row_index('次Member').select('attribute', '次Member', polars.col('versionMinorMinimum').alias('versionMinorCandidate'))
			, on='attribute', how='inner', maintain_order='left_right')
		.filter(polars.col('versionMinorCandidate') <= polars.col('versionMinorMinimum'))
		.group_by('次Definition', maintain_order=True).agg(polars.col('次Member').alias('boxOf次Member')))

	dataframeDefinitions: polars.DataFrame = (definitions.join(boxOf次Member, on='次Definition', how='left', maintain_order='left')
		.pipe(_makeColumn_guardVersion, 'identifierTypeOfNode')
		.collect())

	elementsTarget: list[str] = ['identifierTypeOfNode', 'list_ast_expr', 'attribute', 'guardVersion', 'versionMinorMinimum']
	return (dataframeDefinitions
		.with_columns(gatherObjects(dataframe.get_column('type_ast_expr'), dataframeDefinitions.get_column('boxOf次Member')).alias('list_ast_expr'))
		.select(elementsTarget).rows())

def getElementsMake(_identifierToolClass: str, **keywordArguments: Any) -> list[tuple[str, list[ast.arg], str, list[ast.expr], ast.expr, bool, list[ast.keyword], int, int]]:
	listColumnsHARDCODED: list[str] = ['ClassDefIdentifier', 'versionMinorMinimumClass', 'versionMinorMinimum_match_args', 'listFunctionDef_args', 'kwarg_annotationIdentifier', 'listDefaults', 'classAs_astAttribute', 'listCall_keyword']
	listColumns: list[str] = listColumnsHARDCODED
	del listColumnsHARDCODED

	dataframe: polars.DataFrame = (getDataframe(**keywordArguments).lazy()
		.select(listColumns)
		.rename({'versionMinorMinimum_match_args': 'versionMinorMinimum'})
		.unique(subset=['ClassDefIdentifier', 'versionMinorMinimumClass', 'versionMinorMinimum'], keep='first', maintain_order=True)
		.pipe(_makeColumn_guardVersion, 'ClassDefIdentifier')
		.with_columns(polars.lit(value=False).alias('overloadDefinition'))
		.collect())

	elementsTarget: list[str] = ['ClassDefIdentifier', 'listFunctionDef_args', 'kwarg_annotationIdentifier', 'listDefaults', 'classAs_astAttribute', 'overloadDefinition', 'listCall_keyword', 'guardVersion', 'versionMinorMinimum']
	return dataframe.select(elementsTarget).rows()
