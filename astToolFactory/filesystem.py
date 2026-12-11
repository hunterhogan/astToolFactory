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
	#ruff: ignore[suspicious-pickle-usage]  #=SIN= polars formats can't read `object` columns directly.
	return polars.read_parquet(pathFilename).with_columns(selectors.binary().map_elements(pickle.loads, return_dtype=polars.Object))

def writeDataframe(dataframe: polars.DataFrame, pathFilename: Path) -> None:
	dataframe.with_columns(selectors.object().map_elements(pickle.dumps, return_dtype=polars.Binary)).write_parquet(pathFilename)

def writeModule(astModule: ast.Module, identifierModule: str) -> None:
	"""Write an AST module as formatted Python source.

	(AI generated docstring)

	Parameters
	----------
	astModule : ast.Module
		The AST module to write.
	identifierModule : str
		The stem for the module file.

	Type Ignore Comments
	--------------------
	CPython's `ast.unparse` emits a directive from `ast.Module.type_ignores` only when its `lineno`
	matches the `lineno` of a supported statement. See `Make.TypeIgnore` for the supported
	statements. Parsing the unparsed module gives each statement the `lineno` of its line in the
	written source, and indenting docstrings does not change any `lineno`.

	For the generated Make module, the writer converts the resulting comments to Pyright
	directives.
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
