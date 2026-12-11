"""Store the datacenter dataframe and write generated Python modules.

(AI generated docstring)

Contents
--------
Functions
    readDataframe
        Read a Parquet file and restore its pickled Python objects.
    writeDataframe
        Store a dataframe with Python objects in Parquet.
    writeModule
        Write a generated AST module as formatted Python source.
"""

from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import indentDocstring
from astToolkit import Be, Grab, IfThis, Make, NodeChanger, NodeTourist, Then
from hunterMakesPy import raiseIfNone
from hunterMakesPy.kitFilesystem import settings_isortDEFAULT, writePython
from polars import selectors
from typing import TYPE_CHECKING
import ast
import pickle
import polars
import re as regex

if TYPE_CHECKING:
	from pathlib import Path

def readDataframe(pathFilename: Path) -> polars.DataFrame:
	"""Read a datacenter dataframe from Parquet.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Path to a trusted Parquet file written by `writeDataframe`.

	Returns
	-------
	dataframe : polars.DataFrame
		The dataframe with every `Binary` column unpickled into an `Object` column.
	"""
	#ruff: ignore[suspicious-pickle-usage]  #=SIN= polars formats can't read `object` columns directly.
	return polars.read_parquet(pathFilename).with_columns(selectors.binary().map_elements(pickle.loads, return_dtype=polars.Object))

def writeDataframe(dataframe: polars.DataFrame, pathFilename: Path) -> None:
	"""Write a dataframe to Parquet with its Python objects serialized.

	(AI generated docstring)

	Parameters
	----------
	dataframe : polars.DataFrame
		The dataframe to store. The file holds `Object` columns as pickled values in `Binary`
		columns. Any existing `Binary` columns must already contain pickled values for
		`readDataframe` to read them.
	pathFilename : Path
		Path to the Parquet file to write.
	"""
	dataframe.with_columns(selectors.object().map_elements(pickle.dumps, return_dtype=polars.Binary)).write_parquet(pathFilename)

def writeModule(astModule: ast.Module, identifierModule: str) -> None:
	"""Write an AST module as formatted Python source.

	(AI generated docstring)

	Parameters
	----------
	astModule : ast.Module
		The AST module to write. The writer fills in any missing source locations on this AST.
	identifierModule : str
		The filename stem. The writer appends `settingsManufacturing.fileExtension` and writes
		the file in `settingsManufacturing.pathPackage`.

	Type Ignore Comments
	--------------------
	CPython's `ast.unparse` emits a directive from `ast.Module.type_ignores` only when its `lineno`
	matches the `lineno` of a supported statement. See `Make.TypeIgnore` for the supported
	statements. Reparsing assigns each statement the `lineno` of its line in the intermediate
	source. Indenting docstrings preserves those AST line numbers.

	When `identifierModule` contains `Make`, the writer converts `# type: ignore[...]` comments
	on indented function definitions to `# pyright: ignore[...]` comments.
	"""
	ast.fix_missing_locations(astModule)
	astModule: ast.Module = ast.parse(ast.unparse(astModule), type_comments=True)
	NodeChanger(Be.Expr.valueIs(Be.Constant), Grab.valueAttribute(indentDocstring)).visit(astModule)
	if "Make" in identifierModule:
		astModule.type_ignores.extend([
			Make.TypeIgnore(raiseIfNone(NodeTourist(IfThis.isFunctionDefIdentifier('keyword'), Then.extractIt).captureLastMatch(astModule)).lineno
				, '[reportInconsistentOverload]')
			, Make.TypeIgnore(raiseIfNone(NodeTourist(IfThis.isFunctionDefIdentifier('MatchClass'), Then.extractIt).captureLastMatch(astModule)).lineno
				, '[reportSelfClsParameterName]')
		])
	pythonSource: str = ast.unparse(astModule)

	if "Grab" in identifierModule:
		pythonSource = "#ruff: file-ignore[getattr-with-constant, setattr-with-constant]\n" + pythonSource
	if "Make" in identifierModule:
		pythonSource = regex.sub(r"(?m)^( +def .*) # type: ignore(?=\[)", r"\1 # pyright: ignore", pythonSource)
		pythonSource = regex.sub(r"(?m)^( +)(def MatchSingleton\()", r"\1# ruff: ignore[boolean-type-hint-positional-argument]\n\1\2", pythonSource)
		pythonSource = "#ruff: file-ignore[builtin-parameter-shadowing]\n" + pythonSource

	writePython(pythonSource, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension)
		, settings={'isort': {**settings_isortDEFAULT, 'indent': '    '}})
