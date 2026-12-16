from __future__ import annotations

from astToolFactory import noMinimum, settingsManufacturing
from astToolFactory.filesystem import readDataframe
from typing import TYPE_CHECKING
import polars

if TYPE_CHECKING:
	from pathlib import Path
	from typing import Any

def gatherObjects(values: polars.Series, indices: polars.Series) -> polars.Series:
	return polars.Series(values.name, map(polars.Series.to_list, map(values.gather, indices)), dtype=polars.Object)

def getDataframe(*indices: str, **keywordArguments: Any) -> polars.DataFrame:
	pathFilename: Path = keywordArguments.get('pathFilename') or settingsManufacturing.pathFilenameDataframeAST
	includeDeprecated: bool = keywordArguments.get('includeDeprecated') or settingsManufacturing.includeDeprecated
	versionMinorMaximum: int | None = keywordArguments.get('versionMinorMaximum') or settingsManufacturing.versionMinorMaximum
	modifyVersionMinorMinimum: bool = keywordArguments.get('modifyVersionMinorMinimum', True)

	dataframe: polars.LazyFrame = readDataframe(pathFilename).lazy()
	if not includeDeprecated:
		dataframe = dataframe.filter(~polars.col('deprecated'))
	if versionMinorMaximum is not None:
		dataframe = dataframe.filter(polars.col('versionMinorPythonInterpreter') <= versionMinorMaximum)
	if modifyVersionMinorMinimum:
		columnsVersion: list[str] = ['versionMinorMinimumAttribute', 'versionMinorMinimumClass', 'versionMinorMinimum_match_args']
		dataframe = dataframe.with_columns(
			polars.when(polars.col(columnsVersion) > settingsManufacturing.pythonMinimumVersionMinor)
			.then(polars.col(columnsVersion)).otherwise(noMinimum)
		)
	if indices:
		dataframe = dataframe.select(*indices, polars.all().exclude(indices))
	return dataframe.collect()

def _makeColumn_guardVersion(dataframe: polars.LazyFrame, byColumn: str) -> polars.LazyFrame:
	"""No summary.

	Column 'guardVersion' = False unless:
	- A `byColumn`-'versionMinorMinimum' group is larger than 1, then 'guardVersion' is a countdown
		from the total number of versions in the group.
	- Or if the only member of a group has a python version greater than `pythonMinimumVersionMinor`.

	"""
	versionsTotal: polars.Expr = polars.col('versionMinorMinimum').n_unique().over(byColumn)
	return dataframe.with_columns(
		polars.when(
			(versionsTotal == 1)
			& (polars.col('versionMinorMinimum').max().over(byColumn) <= settingsManufacturing.pythonMinimumVersionMinor)
		)
		.then(0)
		.otherwise(
			(versionsTotal.cast(polars.Int64)
				- polars.col('versionMinorMinimum').rank('ordinal', descending=True).over(byColumn).cast(polars.Int64)
				+ 1).clip(lower_bound=1)
		)
		.alias('guardVersion')
	)
