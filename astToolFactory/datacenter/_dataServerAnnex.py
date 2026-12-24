from __future__ import annotations

from astToolFactory import noMinimum, settingsManufacturing
from astToolFactory.datacenter._dataStructures import _makeColumn_guardVersion, getDataframe
from typing import TYPE_CHECKING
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

def getFieldTypesDOT(**keywordArguments: Any) -> dict[tuple[str, int], list[tuple[str, list[str]]]]:
	fields: polars.LazyFrame = (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		#=SIN= sort, `.to_lowercase()`: the frame is stored in class order, and the docstrings of `DOT` list the types of a field in the order of its overloads.
		.sort(polars.col('TypeAlias_hasDOTSubcategory').str.to_lowercase(), maintain_order=True)
		.with_columns(polars.when('list2Sequence').then(polars.col('attributeType').str.replace_all('list', 'Sequence', literal=True))
			.otherwise('attributeType')
			# https://github.com/python/cpython/issues/143661
			.str.replace_all(r'\bstr\b', 'builtins.str').alias('attributeType'))
		.unpivot(on=['TypeAlias_hasDOTIdentifier', 'TypeAlias_hasDOTSubcategory']
			, index=['attribute', 'attributeType', 'ClassDefIdentifier', 'versionMinorMinimumAttribute'], value_name='identifierTypeOfNode'))
	versions: polars.LazyFrame = fields.select(
		'attribute', polars.col('versionMinorMinimumAttribute').alias('versionMinorMinimum')).unique()

	return (fields.join(versions, on='attribute', how='inner', maintain_order='left')
		.filter(polars.col('versionMinorMinimumAttribute') <= polars.col('versionMinorMinimum'))
		.group_by('identifierTypeOfNode', 'versionMinorMinimum', 'attributeType', maintain_order=True)
		.agg(polars.col('ClassDefIdentifier').unique(maintain_order=True))
		.collect()
		.rows_by_key(key=['identifierTypeOfNode', 'versionMinorMinimum']))

def getFieldTypesGrab(**keywordArguments: Any) -> dict[tuple[str, int], list[tuple[str, list[str]]]]:
	fields: polars.LazyFrame = (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.select('attribute', 'attributeType', 'ClassDefIdentifier', 'versionMinorMinimumAttribute'))
	versions: polars.LazyFrame = fields.select(
		'attribute', polars.col('versionMinorMinimumAttribute').alias('versionMinorMinimum')).unique()

	return (fields.join(versions, on='attribute', how='inner')
		.filter(polars.col('versionMinorMinimumAttribute') <= polars.col('versionMinorMinimum'))
		.group_by('attribute', 'versionMinorMinimum', 'attributeType')
		#=SIN= sort: `group_by` returns its groups in no fixed order, and the docstrings of `Grab` must not change between runs.
		.agg(polars.col('ClassDefIdentifier').unique().sort())
		#=SIN= sort: `group_by` returns its groups in no fixed order, and the docstrings of `Grab` must not change between runs.
		.sort('attributeType')
		.collect()
		.rows_by_key(key=['attribute', 'versionMinorMinimum']))

def getIdentifiersTypeAlias(**keywordArguments: Any) -> list[str]:
	return (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.with_columns((polars.col('TypeAlias_hasDOTSubcategory').n_unique().over('attribute') > 1).alias('hasSubcategories'))
		.filter(polars.col('versionMinorMinimumAttribute') <= settingsManufacturing.pythonMinimumVersionMinor)
		.select(polars.concat_list('TypeAlias_hasDOTIdentifier'
			, polars.when('hasSubcategories').then('TypeAlias_hasDOTSubcategory').otherwise('TypeAlias_hasDOTIdentifier')).alias('identifierTypeAlias'))
		.explode('identifierTypeAlias')
		.unique(maintain_order=True)
		.collect().get_column('identifierTypeAlias').to_list())

def getSuperclassesDOT(**keywordArguments: Any) -> dict[tuple[str, int], list[str]]:
	fields: polars.LazyFrame = (getDataframe(**keywordArguments).lazy()
		.filter(polars.col('attributeKind') == '_field')
		#=SIN= sort, `.to_lowercase()`: the frame is stored in class order, and the docstrings of `DOT` list the superclasses in the order of the overloads.
		.sort(polars.col('TypeAlias_hasDOTSubcategory').str.to_lowercase(), maintain_order=True)
		.with_columns(polars.when(polars.col('attributeType').n_unique().over('attribute') > 1)
			.then(polars.col('attributeType').str.extract_all(rf"\b(?:{'|'.join(settingsManufacturing.astSuperClasses)})\b"))
			.otherwise(polars.lit([], dtype=polars.List(polars.String))).alias('superclass'))
		.unpivot(on=['TypeAlias_hasDOTIdentifier', 'TypeAlias_hasDOTSubcategory']
			, index=['attribute', 'superclass', 'versionMinorMinimumAttribute'], value_name='identifierTypeOfNode'))
	versions: polars.LazyFrame = fields.select(
		'attribute', polars.col('versionMinorMinimumAttribute').alias('versionMinorMinimum')).unique()

	return {(identifierTypeOfNode, versionMinorMinimum): boxOfSuperclasses
		for identifierTypeOfNode, versionMinorMinimum, boxOfSuperclasses in fields.join(versions, on='attribute', how='inner', maintain_order='left')
			.filter(polars.col('versionMinorMinimumAttribute') <= polars.col('versionMinorMinimum'))
			.group_by('identifierTypeOfNode', 'versionMinorMinimum', maintain_order=True)
			.agg(polars.col('superclass').explode(keep_nulls=False).unique(maintain_order=True))
			.collect().iter_rows()}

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
	dataframe: polars.LazyFrame = (getDataframe(**(keywordArguments | {'modifyVersionMinorMinimum': False})).lazy()
		.filter(polars.col('attributeKind') == '_field')
		.select('attribute', 'TypeAlias_hasDOTSubcategory', 'versionMinorMinimumAttribute'
			, 'TypeAlias_hasDOTIdentifier', 'list4TypeAlias_value', 'list4TypeAliasSubcategories')
		.rename({'versionMinorMinimumAttribute': 'versionMinorMinimum'})
		#=SIN= sort, `.to_lowercase()`: keep the newest definition when versions collapse and choose summary subcategories case-insensitively.
		.sort('versionMinorMinimum', 'attribute', polars.col('TypeAlias_hasDOTSubcategory').str.to_lowercase(), maintain_order=True))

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
		.with_columns(polars.when(
			(polars.col('TypeAlias_hasDOTSubcategory').n_unique().over('attribute') == 1)
			| (polars.col('TypeAlias_hasDOTSubcategory') == 'No')
		).then('TypeAlias_hasDOTIdentifier').otherwise('TypeAlias_hasDOTSubcategory').alias('identifierTypeAlias'))
		#=SIN= sort: emit aliases by identifier and newest version first, with attribute and summary order breaking guard-rank ties.
		.sort('identifierTypeAlias', 'versionMinorMinimum', 'attribute', 'summary'
			, descending=[False, True, False, False], maintain_order=True)
		.pipe(_makeColumn_guardVersion, 'identifierTypeAlias')
		.select('identifierTypeAlias', 'list4TypeAlias_value', 'guardVersion', 'versionMinorMinimum')
		.collect().rows())
