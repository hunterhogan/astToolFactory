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
from astToolkit import Be, Grab, NodeChanger
from astToolkit.filesystem import write_astModule
from hunterMakesPy.kitFilesystem import writeStringToHere
from polars import selectors
from typing import TYPE_CHECKING
import ast
import pickle
import polars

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

	Suppression Comments
	--------------------
	`ast.unparse` omits comments, so the writer puts each suppression at the top of the file, where it applies
	to the whole module.
	"""
	comments: str = ''
	ast.fix_missing_locations(astModule)
	astModule: ast.Module = ast.parse(ast.unparse(astModule), type_comments=True)
	NodeChanger(Be.Expr.valueIs(Be.Constant), Grab.valueAttribute(indentDocstring)).visit(astModule)
	pathFilename: Path = write_astModule(astModule, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension))

	if "Grab" in identifierModule:
		comments = "#ruff: file-ignore[getattr-with-constant, setattr-with-constant]\n"
	if "Make" in identifierModule:
		comments = ("#ruff: file-ignore[boolean-type-hint-positional-argument, builtin-parameter-shadowing]\n"
			"# pyright: reportInconsistentOverload=false, reportSelfClsParameterName=false\n")

	writeStringToHere(comments + pathFilename.read_text(encoding='utf-8'), pathFilename)
