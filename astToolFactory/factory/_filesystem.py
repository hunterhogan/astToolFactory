from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.documentation import docstringWarning
from astToolkit import Make
from astToolkit.filesystem import write_astModule
lazy import ast

def _writeClass(identifierClass: str, list4ClassDefBody: list[ast.stmt], list4ModuleBody: list[ast.stmt], identifierModulePrefix: str | None = '_tool') -> None:
	"""Write a class definition and its module to disk.

	Parameters
	----------
	identifierClass : str
			Name of the class to write.
	list4ClassDefBody : list[ast.stmt]
			Statements for the class body.
	list4ModuleBody : list[ast.stmt]
			Statements for the module body.
	identifierModulePrefix : str | None = '_tool'
			Prefix for the module identifier.
	"""
	identifierModule: str = (identifierModulePrefix or "") + identifierClass
	write_astModule(
		Make.Module([
			docstringWarning,
			Make.ImportFrom('__future__', [Make.alias('annotations')]),
			*list4ModuleBody,
			Make.ClassDef(identifierClass, body=list4ClassDefBody),
		])
		, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension)
		, settings=settingsManufacturing
	)
