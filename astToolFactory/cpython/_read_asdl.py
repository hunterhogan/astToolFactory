"""Extract `__match_args__` and `_attributes` from Python.asdl across multiple Python versions."""

from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory._theTypes import asdlSumProtocol
from astToolFactory.filesystem import getPathFilename_asdlData, getPathFilename_asdlDOTpy
from hunterMakesPy import inclusive
from hunterMakesPy.kitFilesystem import importPathFilename2Identifier
from itertools import chain, repeat
from operator import attrgetter
from typing import TYPE_CHECKING
import polars

if TYPE_CHECKING:
	from astToolFactory._theTypes import asdlFieldProtocol, asdlParsedProtocol, asdlTypeProtocol
	from collections.abc import Callable, Sequence

#======== Configuration ========
rangeVersionMinor: range = range(settingsManufacturing.versionMinor_astMinimumSupported, settingsManufacturing.versionMinorMaximum + inclusive)

def _extractClasses(typeDefinition: asdlTypeProtocol) -> list[tuple[str, list[str], list[str]]]:
	attributes: list[str] = _getIdentifiers(typeDefinition.value.attributes)
	if isinstance(typeDefinition.value, asdlSumProtocol):
		return [(typeDefinition.name, [], attributes)
			, *zip(map(attrgetter('name'), typeDefinition.value.types)
				, map(_getIdentifiers, map(attrgetter('fields'), typeDefinition.value.types))
				, repeat(attributes))]
	return [(typeDefinition.name, _getIdentifiers(typeDefinition.value.fields), attributes)]

def _getIdentifiers(boxOfField: Sequence[asdlFieldProtocol]) -> list[str]:
	return list(map(attrgetter('name'), boxOfField))

def _read_asdlVersion(versionMinor: int) -> polars.DataFrame:
	asdl_parse: Callable[[str], asdlParsedProtocol] = importPathFilename2Identifier(getPathFilename_asdlDOTpy(versionMinor), 'parse')
	return (polars.DataFrame(chain.from_iterable(map(_extractClasses, asdl_parse(str(getPathFilename_asdlData(versionMinor))).dfns))
			, schema={'ClassDefIdentifier': polars.String, 'match_args': polars.List(polars.String), '_attributes': polars.List(polars.String)}
			, orient='row')
		.with_columns(polars.lit(versionMinor, dtype=polars.Int64).alias('versionMinorPythonInterpreter')))

def read_asdl() -> polars.DataFrame:
	"""Read the `match_args` and `_attributes` of each AST class from `Python.asdl` for each supported Python version.

	(AI generated docstring)

	`Python.asdl` defines each AST class as a type, such as `stmt` or `arguments`, or as a constructor of a
	sum type, such as `Pass` in `stmt`. The fields of a class are its `match_args`; a sum type has no fields.
	The attributes of a type, such as `lineno`, are the `_attributes` of the type and of each constructor
	of the type. Each version of `Python.asdl` is parsed by the `asdl.py` that CPython distributes with it.

	Returns
	-------
	dataframe_asdl : polars.DataFrame
		One row for each AST class in each Python version, with the columns `ClassDefIdentifier`,
		`match_args`, `_attributes`, and `versionMinorPythonInterpreter`.

	"""
	return polars.concat(map(_read_asdlVersion, rangeVersionMinor))
