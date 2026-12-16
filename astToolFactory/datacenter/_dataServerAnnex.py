from __future__ import annotations

from astToolFactory import noMinimum, settingsManufacturing
from astToolFactory.datacenter._dataStructures import _makeColumn_guardVersion, getDataframe
from typing import cast, TYPE_CHECKING
import polars

if TYPE_CHECKING:
	from typing import Any
	import ast

def getAttributesBe(**keywordArguments: Any) -> dict[tuple[str, int], list[str]]:
	return {(ClassDefIdentifier, versionMinorMinimum): boxOfAttributes
		for ClassDefIdentifier, versionMinorMinimum, boxOfAttributes in getDataframe(**keywordArguments).lazy()
			.select('ClassDefIdentifier', 'versionMinorMinimumClass', 'match_args')
			.unique(subset=['ClassDefIdentifier', 'versionMinorMinimumClass'], keep='first', maintain_order=True)
			.collect().iter_rows()}

def getFieldTypesGrab(**keywordArguments: Any) -> dict[tuple[str, int], list[tuple[str, str, list[str]]]]:
	fields: polars.LazyFrame = (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.select('attribute', 'attributeType', 'type_astSuperClasses', 'ClassDefIdentifier', 'versionMinorMinimumAttribute'))
	versions: polars.LazyFrame = fields.select(
		'attribute', polars.col('versionMinorMinimumAttribute').alias('versionMinorMinimum')).unique()

	return (fields.join(versions, on='attribute', how='inner')
		.filter(polars.col('versionMinorMinimumAttribute') <= polars.col('versionMinorMinimum'))
		.group_by('attribute', 'versionMinorMinimum', 'attributeType', 'type_astSuperClasses')
		#=SIN= sort: `group_by` returns its groups in no fixed order, and the docstrings of `Grab` must not change between runs.
		.agg(polars.col('ClassDefIdentifier').unique().sort())
		#=SIN= sort: `group_by` returns its groups in no fixed order, and the docstrings of `Grab` must not change between runs.
		.sort('attributeType', 'type_astSuperClasses')
		.collect()
		.rows_by_key(key=['attribute', 'versionMinorMinimum']))

def _getTableTypeAlias(**keywordArguments: Any) -> polars.DataFrame:
	listColumnsHARDCODED: list[str] = ['attribute', 'TypeAlias_hasDOTSubcategory', 'ClassDefIdentifier', 'versionMinorMinimumAttribute', 'classAs_astAttribute', 'TypeAlias_hasDOTIdentifier', 'list4TypeAlias_value', 'hashable_list4TypeAlias_value', 'list4TypeAliasSubcategories']
	listColumns: list[str] = listColumnsHARDCODED
	del listColumnsHARDCODED
	dataframe: polars.LazyFrame = (getDataframe(**(keywordArguments | {'modifyVersionMinorMinimum': False})).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.select(listColumns)
		.sort(listColumns[3], descending=True, maintain_order=True)
		.sort(polars.col(listColumns[:3]).str.to_lowercase(), maintain_order=True)
		.unique(subset=listColumns[:4], keep='last', maintain_order=True)
		.rename({listColumns[3]: 'versionMinorMinimum'})
		.sort('versionMinorMinimum', maintain_order=True))
	if keywordArguments.get('modifyVersionMinorMinimum', True):
		dataframe = dataframe.with_columns(
			polars.when(polars.col('versionMinorMinimum') > settingsManufacturing.pythonMinimumVersionMinor)
			.then('versionMinorMinimum').otherwise(noMinimum).alias('versionMinorMinimum')
		)
	dataframe = dataframe.unique(subset=['attribute', 'TypeAlias_hasDOTSubcategory', 'versionMinorMinimum'], keep='last', maintain_order=True)
	summaries: polars.LazyFrame = (dataframe
		.filter(polars.col('TypeAlias_hasDOTSubcategory').n_unique().over('attribute') > 1)
		.unique(subset=['attribute', 'TypeAlias_hasDOTSubcategory'], keep='last', maintain_order=True)
		.unique(subset=['attribute', 'versionMinorMinimum'], keep='first', maintain_order=True)
		.select('attribute', 'TypeAlias_hasDOTSubcategory', 'versionMinorMinimum', polars.lit(value=True).alias('summary')))
	return (dataframe.join(summaries, on=['attribute', 'TypeAlias_hasDOTSubcategory', 'versionMinorMinimum'], how='left', maintain_order='left')
		.with_columns(polars.when(polars.col('summary').fill_null(value=False))
			.then(polars.lit([False, True])).otherwise(polars.lit([False])).alias('summary'))
		.explode('summary')
		.with_columns(
			polars.when('summary').then(polars.lit('No')).otherwise('TypeAlias_hasDOTSubcategory').alias('TypeAlias_hasDOTSubcategory'),
			polars.when('summary').then('list4TypeAliasSubcategories').otherwise('list4TypeAlias_value').alias('list4TypeAlias_value')
		)
		.sort('attribute', 'summary', maintain_order=True)
		.with_columns(polars.when(
			(polars.col('TypeAlias_hasDOTSubcategory').n_unique().over('attribute') == 1)
			| (polars.col('TypeAlias_hasDOTSubcategory') == 'No')
		).then('TypeAlias_hasDOTIdentifier').otherwise('TypeAlias_hasDOTSubcategory').alias('identifierTypeAlias'))
		.pipe(_makeColumn_guardVersion, 'identifierTypeAlias')
		.sort('identifierTypeAlias', 'versionMinorMinimum', descending=[False, True], maintain_order=True)
		.select('identifierTypeAlias', 'list4TypeAlias_value', 'guardVersion', 'versionMinorMinimum')
		.collect())

def getElementsTypeAlias(**keywordArguments: Any) -> list[tuple[str, list[ast.expr], int, int]]:
	"""Retrieve and refine TypeAlias definitions for code generation.

	(AI generated docstring)

	This function is the **Runtime Assembly Step**. It queries the
	pre-computed dataframe for TypeAlias information matching the user's
	requested Python version range.

	Because the user's constraints (e.g., 'minimum Python 3.10') may differ
	from the dataframe's full history, pre-computed values alone are not
	enough. This function:
	1. Filters the data to the matching versions.
	2. Identifies whether a TypeAlias needs multiple version-guarded
		definitions or if it can collapse into a single definition.
	3. Applies version guards (`_makeColumn_guardVersion`) to the final set.

	It serves as the bridge between the comprehensive, pre-calculated history
	and the specific requirements of the current generation task.

	Parameters
	----------
	keywordArguments : Any
		Filtering arguments passed to `getDataframe` (e.g.,
		`versionMinorMinimum`, `includeDeprecated`).

	Returns
	-------
	elements : list[tuple[str, list[ast.expr], int, int]]
		A list of tuples, each representing a TypeAlias definition:
		(Identifier, List of Types, Guard Version, Minimum Minor Version).

	"""
	return cast('list[tuple[str, list[ast.expr], int, int]]', _getTableTypeAlias(**keywordArguments).rows())
