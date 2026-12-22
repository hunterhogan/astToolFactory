"""Store the datacenter dataframe, write generated Python modules, and locate the CPython ASDL files.

(AI generated docstring)

Contents
--------
Functions
    readDataframe
        Read a Parquet file and restore its pickled Python objects.
    writeDataframe
        Store a dataframe with Python objects in Parquet.
    writeModuleToHere
        Write an AST module as formatted Python source to any path.
    writeModule
        Write a generated AST module as formatted Python source.
    getPath_asdl
        The directory of `Python.asdl` and `asdl.py` from one Python version.
    getPathFilename_asdlData
        `Python.asdl` from one Python version.
    getPathFilename_asdlDOTpy
        `asdl.py` from one Python version.
    getPathRelativeRepository
        A path relative to the root of the repository, as GitHub names it.
"""

from __future__ import annotations

#=SIN= `_ast_unparse`: `ast.unparse` has no option to write triple quotes for a docstring that follows an assignment.
# ruff: ignore[import-private-name]
from _ast_unparse import Unparser  # ty: ignore[import-not-found] # pyrefly: ignore[missing-import]
from astToolFactory import settingsManufacturing, settingsPackage
from astToolFactory.documentation import wrapDocstring
from astToolkit import Be, Grab, NodeChanger
from hunterMakesPy.kitFilesystem import writePython, writeStringToHere
from pathlib import PurePosixPath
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

class _UnparserDocstring(Unparser):
	"""Write every `str` that is a statement as `ast.unparse` writes the docstring of a module, class, or function.

	`ruff format` indents only the docstring that is first in its body, so this class indents every other docstring.
	"""

	def visit_Expr(self, node: ast.Expr) -> None:
		if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
			self._write_docstring(ast.Constant(regex.sub(r'\n(?!\n)', '\n' + '\t' * self._indent, node.value.value)))
		else:
			super().visit_Expr(node)

def writeModuleToHere(astModule: ast.Module, pathFilename: Path) -> Path:
	"""Write an AST module as formatted Python source to `pathFilename`.

	(AI generated docstring)

	Parameters
	----------
	astModule : ast.Module
		The AST module to write. The writer fills in any missing source locations on this AST.
	pathFilename : Path
		Path to the Python file to write.

	Returns
	-------
	pathFilename : Path
		Path to the written Python file.
	"""
	ast.fix_missing_locations(astModule)
	astModule: ast.Module = ast.parse(ast.unparse(astModule), type_comments=True)
	NodeChanger(Be.Expr.valueIs(Be.Constant), Grab.valueAttribute(wrapDocstring)).visit(astModule)
	return writePython(_UnparserDocstring().visit(astModule), pathFilename)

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
	pathFilename: Path = writeModuleToHere(astModule, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension))

	if "Be" in identifierModule:
		writeStringToHere("#ruff: file-ignore[deprecated-import]\n"
			"#=SIN= `typing_extensions.TypeIs`: `typing.TypeIs` requires Python 3.13, and a project that type checks against Python 3.12 can use astToolkit.\n"
			+ pathFilename.read_text(encoding='utf-8'), pathFilename)

	if "Make" in identifierModule:
		writeStringToHere("#ruff: file-ignore[bad-staticmethod-parameter, boolean-annotated-positional-parameter, builtin-parameter-shadowing]\n"
			"#=SIN= `cast` in `Make.keyword`: Python forbids a required `value` after the optional first parameter, and both overloads require `value`.\n"
			+ pathFilename.read_text(encoding='utf-8'), pathFilename)

#======== CPython ASDL ========
filename_asdlData: str = 'Python.asdl'
filename_asdlDOTpy: str = 'asdl.py'

def getPath_asdl(versionMinor: int) -> Path:
	"""Create the path of the directory with `Python.asdl` and `asdl.py` from Python 3.`versionMinor`."""
	return settingsPackage.pathPackage.parent / 'data' / f'3.{versionMinor}'

def getPathFilename_asdlData(versionMinor: int) -> Path:
	"""Create the path and filename of `Python.asdl` from Python 3.`versionMinor`."""
	return getPath_asdl(versionMinor) / filename_asdlData

def getPathFilename_asdlDOTpy(versionMinor: int) -> Path:
	"""Create the path and filename of `asdl.py` from Python 3.`versionMinor`."""
	return getPath_asdl(versionMinor) / filename_asdlDOTpy

def getPathRelativeRepository(pathFilename: Path) -> PurePosixPath:
	"""Convert a path in this repository to the path relative to the root of the repository, as GitHub names it."""
	return PurePosixPath(pathFilename.relative_to(settingsPackage.pathPackage.parent))
